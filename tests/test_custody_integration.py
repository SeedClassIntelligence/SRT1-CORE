import os
import json
import unittest
import base64
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from unittest.mock import patch
from urllib.error import URLError

from srt1_platform.custody import CustodyAuthorizationContract, CustodyClient, custody_system_signer_from_environment
from srt1_code_indexer.engine import SRT1Engine


class CustodyIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.project, self.repo, self.owner, self.session = [str(uuid4()) for _ in range(4)]
        self.expiry = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
        self.signature = base64.urlsafe_b64encode(bytes(64)).rstrip(b"=").decode()
        environment = patch.dict(os.environ, {
            "SRT1_CUSTODY_PRINCIPAL_ID": str(uuid4()), "SRT1_CUSTODY_KEY_ID": str(uuid4()),
            "SRT1_CUSTODY_ALGORITHM": "EdDSA", "SRT1_CUSTODY_PROJECT_ID": self.project,
            "SRT1_CUSTODY_REPOSITORY_ID": self.repo, "SRT1_CUSTODY_SPONSOR_ID": self.owner,
        })
        environment.start()
        self.addCleanup(environment.stop)

    def pending(self):
        return {"session_id": self.session, "status": "requested", "requires_approval": True,
                "sponsor_id": self.owner, "branch_prefix": f"session/{self.session}/",
                "expires_at": self.expiry, "event_hash": "e" * 64}

    def test_production_signer_requires_safe_endpoint_and_api_key(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertIsNone(custody_system_signer_from_environment())
        with patch.dict(os.environ, {
            "SRT1_CUSTODY_SIGNER_ENDPOINT": "http://untrusted.example/sign",
            "SRT1_CUSTODY_SIGNER_API_KEY": "secret",
        }, clear=True):
            self.assertIsNone(custody_system_signer_from_environment())
        with patch.dict(os.environ, {
            "SRT1_CUSTODY_SIGNER_ENDPOINT": "https://signer.example/sign",
            "SRT1_CUSTODY_SIGNER_API_KEY": "secret",
        }, clear=True):
            self.assertTrue(callable(custody_system_signer_from_environment()))

    def test_signer_failure_is_fail_closed_and_does_not_submit(self):
        contract = CustodyAuthorizationContract(
            project_id=self.project, queue_seed_id="seed", workcell_id="workcell", repository="owner/repo",
            base_commit="c" * 40, allowed_paths=["src/"], prohibited_paths=[], branch_prefix="door/request",
            executor_identity="developer@example.com", access="read", expires_at=self.expiry,
            forge_specification_hash="a" * 64, acceptance_criteria_hash="b" * 64,
            creator_authorization_checkpoint="creator-required", repository_id=self.repo, sponsor_id=self.owner, objective="Review one file",
        )
        submitted = []
        client = CustodyClient(
            "https://custody.example",
            system_signer=lambda message: (_ for _ in ()).throw(URLError("offline")),
            post_transport=lambda *args: submitted.append(args),
        )
        result = client.request_authorization(contract)
        self.assertEqual(result["status"], "signing_failed")
        self.assertFalse(result["submitted"])
        self.assertEqual(submitted, [])

    def test_engine_derives_scope_commit_and_forge_proof_instead_of_trusting_browser(self):
        captured = {}

        class Registry:
            def get_execution_for_seed(self, seed):
                return {"queue_seed_id": seed, "workcell_id": "workcell-auth", "owned_paths": ["src/auth.py"], "objective": "Review one file"}

            def record_custody_authorization(self, seed, authorization):
                captured["recorded"] = (seed, authorization)
                return {"status": "pending_creator_approval"}

        engine = SRT1Engine.__new__(SRT1Engine)
        engine.repo_path = "C:/repo"
        engine._get_workcell_registry = lambda: Registry()
        engine._get_workcell_allowed_paths = lambda execution: ["src/auth.py"]
        engine._get_workcell_restricted_paths = lambda execution: ["scia_security/"]
        engine._get_forge_governance_status = lambda: {
            "allowed": True, "current": True, "state_sha": "a" * 64,
            "acceptance_criteria_sha": "b" * 64,
        }
        engine._resolve_git_executable = lambda: "git"
        engine._git_repository_identity = lambda git, repo: {"commit_sha": "c" * 40}
        engine._custody_system_signer = lambda message: self.signature

        def post(url, body, headers, timeout):
            captured["contract"] = json.loads(body)
            return self.pending()

        engine._custody_post_transport = post
        request = {
            "project_id": self.project,
            "repository": "owner/repo",
            "executor_identity": "agent:outside",
            "expires_at": self.expiry,
            "access": "write",
            "allowed_paths": ["everything/"],
            "base_commit": "browser-lie",
            "forge_specification_hash": "c" * 64,
        }
        with patch.dict(os.environ, {"SRT1_CUSTODY_URL": "https://custody.example"}):
            result = engine._request_custody_authorization("seed-1", request)
        self.assertEqual(result["status"], "pending_creator_approval")
        self.assertTrue(result["recorded"])
        self.assertEqual(captured["contract"]["access"]["allowed_write_paths"], ["src/auth.py"])
        self.assertEqual(captured["contract"]["access"]["prohibited_paths"], ["scia_security/**"])
        self.assertEqual(captured["contract"]["base_commit"], "c" * 40)
        self.assertNotIn("branch_prefix", captured["contract"])
        self.assertEqual(result["authorization_id"], self.session)
        self.assertEqual(captured["contract"]["external_context"]["context"]["forge_specification_hash"], "a" * 64)
        self.assertEqual(captured["contract"]["external_context"]["context"]["acceptance_criteria_hash"], "b" * 64)
        self.assertEqual(captured["contract"]["sponsor"], {"type": "creator", "id": self.owner})

    def test_engine_refuses_custody_request_without_current_forge_gate(self):
        engine = SRT1Engine.__new__(SRT1Engine)
        engine._get_workcell_registry = lambda: type("Registry", (), {
            "get_execution_for_seed": lambda self, seed: {"workcell_id": "workcell-auth"}
        })()
        engine._get_forge_governance_status = lambda: {"allowed": False, "current": False, "reason": "gate_stale"}
        result = engine._request_custody_authorization("seed-1", {
            "project_id": self.project, "repository": "owner/repo",
            "executor_identity": "agent", "expires_at": self.expiry,
        })
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["forge_gate"]["reason"], "gate_stale")

    def test_not_configured_is_honest_and_not_operational(self):
        with patch.dict(os.environ, {}, clear=True):
            status = CustodyClient.from_environment().status()
        self.assertEqual(status["status"], "not_configured")
        self.assertFalse(status["connected"])
        self.assertFalse(status["operational_integration"])

    def test_health_check_recognizes_custody_without_claiming_door_integration(self):
        client = CustodyClient(
            "https://custody.example",
            transport=lambda url, timeout: {
                "status": "ok",
                "service": "Custody Core Server",
                "database": {"status": "connected"},
                "gateway": {"github_app_configured": True, "secret_scanner": "installed"},
            },
        )
        status = client.status()
        self.assertEqual(status["status"], "reachable")
        self.assertTrue(status["connected"])
        self.assertFalse(status["operational_integration"])
        self.assertTrue(status["github_app_configured"])

    def test_signed_request_is_canonical_and_remains_pending_creator_approval(self):
        captured = {}
        contract = CustodyAuthorizationContract(
            project_id=self.project,
            queue_seed_id="seed-1",
            workcell_id="workcell-1",
            repository="owner/repo",
            base_commit="c" * 40,
            allowed_paths=["src/auth.py"],
            prohibited_paths=[".github/"],
            branch_prefix="door/workcell-1",
            executor_identity="agent:test",
            access="write",
            expires_at=self.expiry,
            forge_specification_hash="a" * 64,
            acceptance_criteria_hash="b" * 64,
            creator_authorization_checkpoint="creator-must-approve", repository_id=self.repo, sponsor_id=self.owner, objective="Review one file",
        )

        def signer(message):
            captured["message"] = message
            return self.signature

        def post(url, body, headers, timeout):
            captured.update(url=url, body=body, headers=headers, timeout=timeout)
            return self.pending()

        result = CustodyClient(
            "https://custody.example", post_transport=post, system_signer=signer
        ).request_authorization(
            contract,
            request_id="223e4567-e89b-42d3-a456-426614174000",
            issued_at="2026-11-09T05:00:00.000Z",
        )
        self.assertEqual(captured["url"], "https://custody.example/api/v2/work-sessions")
        body = json.loads(captured["body"])
        self.assertEqual(body["repository_id"], self.repo)
        self.assertEqual(body["access"]["allowed_write_paths"], ["src/auth.py"])
        token = captured["headers"]["Authorization"].removeprefix("Bearer ")
        self.assertEqual(token.rsplit(".", 1)[0].encode(), captured["message"])
        self.assertEqual(token.rsplit(".", 1)[1], self.signature)
        self.assertEqual(result["status"], "pending_creator_approval")
        self.assertTrue(result["creator_approval_required"])

    def test_literal_scope_rejects_broadening_and_traversal(self):
        for path in ["**", "../private", "/root", "src/[a].py", "src/./a", "src//a"]:
            with self.subTest(path=path), self.assertRaises(ValueError):
                CustodyClient._scope([path])
        self.assertEqual(CustodyClient._scope(["src/file.py", "private/"]), ["src/file.py", "private/**"])

    def test_transport_accepts_tls_or_loopback_only(self):
        for url in ["http://public.example", "https://user:secret@example.com", "https://example.com/?key=secret"]:
            self.assertFalse(CustodyClient._safe_url(url))
        self.assertTrue(CustodyClient._safe_url("http://127.0.0.1:3000"))
        self.assertTrue(CustodyClient._safe_url("https://custody.example"))

    def test_authorization_fails_closed_without_system_signer(self):
        contract = CustodyAuthorizationContract(
            project_id="project-1", queue_seed_id="seed-1", workcell_id="workcell-1",
            repository="owner/repo", base_commit="abc", allowed_paths=["src/"],
            prohibited_paths=[], branch_prefix="door/workcell-1", executor_identity="agent:test",
            access="read", expires_at=self.expiry,
            forge_specification_hash="a" * 64, acceptance_criteria_hash="b" * 64,
            creator_authorization_checkpoint="creator-must-approve", repository_id=self.repo, sponsor_id=self.owner, objective="Review one file",
        )
        result = CustodyClient("https://custody.example").request_authorization(contract)
        self.assertEqual(result["status"], "signer_not_configured")
        self.assertFalse(result["submitted"])

    def test_unavailable_service_fails_closed_without_leaking_details(self):
        client = CustodyClient(
            "https://custody.example",
            transport=lambda url, timeout: (_ for _ in ()).throw(URLError("secret internal reason")),
        )
        status = client.status()
        self.assertEqual(status["status"], "unavailable")
        self.assertFalse(status["connected"])
        self.assertNotIn("secret internal reason", status["detail"])

    def test_authorization_contract_binds_workcell_proof_and_access_scope(self):
        contract = CustodyAuthorizationContract(
            project_id="project-1",
            queue_seed_id="seed-1",
            workcell_id="workcell-1",
            repository="owner/repo",
            base_commit="c" * 40,
            allowed_paths=["src/auth.py"],
            prohibited_paths=[".github/"],
            branch_prefix="door/door-1",
            executor_identity="developer@example.com",
            access="write",
            expires_at="2026-12-01T00:00:00Z",
            forge_specification_hash="forge-sha",
            acceptance_criteria_hash="acceptance-sha",
            creator_authorization_checkpoint="signature-checkpoint",
        ).to_dict()
        for field in (
            "project_id", "queue_seed_id", "workcell_id", "repository", "base_commit",
            "allowed_paths", "prohibited_paths", "branch_prefix", "executor_identity",
            "access", "expires_at", "forge_specification_hash", "acceptance_criteria_hash",
            "creator_authorization_checkpoint",
        ):
            self.assertIn(field, contract)


if __name__ == "__main__":
    unittest.main()
