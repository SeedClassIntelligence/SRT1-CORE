import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from srt1_code_indexer.authority_client import AuthorityClient
from srt1_code_indexer import engine as engine_module
from srt1_platform.change_proposal import ChangeProposalStore
from srt1_platform.workcell import WorkCellRegistry


class _Response:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def read(self):
        return json.dumps(self.payload).encode("utf-8")


class AuthorityClientTests(unittest.TestCase):
    def test_status_masks_authority_api_key(self):
        client = AuthorityClient(endpoint="https://signature.example", api_key="sk-test-secret")

        status = client.status()

        self.assertEqual(status["status"], "configured")
        self.assertTrue(status["available"])
        self.assertTrue(status["api_key_present"])
        self.assertNotIn("sk-test-secret", json.dumps(status))
        self.assertEqual(status["api_key_preview"], "sk-t...cret")

    def test_env_file_seed_signature_aliases_configure_authority(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                "SEED_SIGNATURE_API_URL=https://signature.example\n"
                "SEED_SIGNATURE_API_KEY=alias-session-key\n",
                encoding="utf-8",
            )
            env_patch = {
                "SRT1_ENV_FILE": str(env_file),
                "SRT1_AUTHORITY_ENDPOINT": "",
                "SRT1_AUTHORITY_API_KEY": "",
                "SEED_SIGNATURE_API_URL": "",
                "SEED_SIGNATURE_API_KEY": "",
            }
            with patch.dict("os.environ", env_patch, clear=False):
                for key in list(env_patch.keys())[1:]:
                    del __import__("os").environ[key]
                client = AuthorityClient()

        status = client.status()

        self.assertTrue(status["available"])
        self.assertEqual(status["endpoint"], "https://signature.example")
        self.assertTrue(status["api_key_present"])
        self.assertTrue(status["bridge_configured"])
        self.assertFalse(status["direct_signing_available"])
        self.assertNotIn("alias-session-key", json.dumps(status))

    def test_required_authority_fails_without_fake_signature(self):
        client = AuthorityClient(endpoint="", api_key="")

        record = client.sign({"artifact": "change"}, phase="source_mutation", require_authority=True)

        self.assertEqual(record.status, "failed")
        self.assertFalse(record.authority_issued)
        self.assertEqual(record.signature_id, "")
        self.assertEqual(client.get_chain(), [])

    def test_optional_integrity_record_is_explicitly_unsigned(self):
        client = AuthorityClient(endpoint="", api_key="")

        record = client.sign({"artifact": "manifest"}, phase="manifest")

        self.assertEqual(record.status, "unsigned")
        self.assertFalse(record.authority_issued)
        self.assertTrue(record.signature_id.startswith("LOCAL-"))

    def test_remote_authority_response_is_marked_signed(self):
        client = AuthorityClient(endpoint="https://signature.example", api_key="session-key")
        response = _Response({
            "seed_signature": {
                "signature_id": "sig_authority_1",
                "authority": "Seed Signature Authority",
            },
            "verification_digest": "digest_1",
        })

        with patch("urllib.request.urlopen", return_value=response) as urlopen:
            record = client.sign({"artifact": "proposal"}, phase="change_proposal_apply", require_authority=True)

        self.assertEqual(record.status, "signed")
        self.assertTrue(record.authority_issued)
        self.assertEqual(record.signature_id, "sig_authority_1")
        self.assertEqual(record.operation_type, "change_proposal_apply")
        self.assertEqual(record.authority_id, "Seed Signature Authority")
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "https://signature.example/sign")
        self.assertEqual(req.headers.get("Authorization"), "Bearer session-key")
        payload = json.loads(req.data.decode("utf-8"))
        self.assertIn("artifact", payload)
        self.assertEqual(payload["signature_type"], "change_proposal_apply")
        self.assertEqual(payload["phase"], "change_proposal_apply")
        self.assertIn("content_hash", payload["artifact"])
        self.assertEqual(payload["artifact"]["operation_type"], "change_proposal_apply")

    def test_seed_signature_bridge_alias_does_not_call_direct_signing(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                "SEED_SIGNATURE_API_URL=https://signature.example\n"
                "SEED_SIGNATURE_API_KEY=platform-key\n",
                encoding="utf-8",
            )
            env_patch = {
                "SRT1_ENV_FILE": str(env_file),
                "SRT1_AUTHORITY_ENDPOINT": "",
                "SRT1_AUTHORITY_API_KEY": "",
                "SEED_SIGNATURE_API_URL": "",
                "SEED_SIGNATURE_API_KEY": "",
            }
            with patch.dict("os.environ", env_patch, clear=False):
                for key in list(env_patch.keys())[1:]:
                    del __import__("os").environ[key]
                client = AuthorityClient()

        with patch("urllib.request.urlopen") as urlopen:
            record = client.sign({"artifact": "manifest"}, phase="manifest")

        self.assertEqual(record.status, "unsigned")
        self.assertFalse(record.authority_issued)
        urlopen.assert_not_called()

    def test_required_direct_signing_fails_closed_for_bridge_only_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            env_file = Path(tmp) / ".env"
            env_file.write_text(
                "SEED_SIGNATURE_API_URL=https://signature.example\n"
                "SEED_SIGNATURE_API_KEY=platform-key\n",
                encoding="utf-8",
            )
            env_patch = {
                "SRT1_ENV_FILE": str(env_file),
                "SRT1_AUTHORITY_ENDPOINT": "",
                "SRT1_AUTHORITY_API_KEY": "",
                "SEED_SIGNATURE_API_URL": "",
                "SEED_SIGNATURE_API_KEY": "",
            }
            with patch.dict("os.environ", env_patch, clear=False):
                for key in list(env_patch.keys())[1:]:
                    del __import__("os").environ[key]
                client = AuthorityClient()

        with patch("urllib.request.urlopen") as urlopen:
            record = client.sign(
                {"artifact": "proposal"},
                phase="source_mutation",
                require_authority=True,
            )

        self.assertEqual(record.status, "failed")
        self.assertFalse(record.authority_issued)
        self.assertIn("direct authority signing", record.degradation_reason)
        urlopen.assert_not_called()

    def test_widget_session_calls_external_authority_without_exposing_key(self):
        client = AuthorityClient(endpoint="https://signature.example", api_key="session-key")
        response = _Response({
            "sessionToken": "widget_session_1",
            "widgetUrl": "/embed/sign?session_token=widget_session_1",
            "expiresIn": 900,
        })

        with patch("urllib.request.urlopen", return_value=response) as urlopen:
            result = client.create_widget_session({
                "repo": "demo",
                "queue_seed_id": "seed_1",
                "objective": "Sign release artifact",
            })

        self.assertEqual(result["status"], "ready")
        self.assertEqual(result["session_token"], "widget_session_1")
        self.assertEqual(result["expires_in"], 900)
        self.assertEqual(
            result["widget_url"],
            "https://signature.example/embed/sign?session_token=widget_session_1",
        )
        req = urlopen.call_args.args[0]
        self.assertEqual(req.full_url, "https://signature.example/api/v1/embed/sessions")
        self.assertEqual(req.headers.get("X-platform-api-key"), "session-key")
        self.assertIsNone(req.headers.get("Authorization"))
        request_payload = json.loads(req.data.decode("utf-8"))
        self.assertEqual(request_payload["external_user_id"], "seed_1")
        self.assertEqual(request_payload["content_type"], "text")
        self.assertEqual(request_payload["title"], "Sign release artifact")
        self.assertNotIn("session-key", json.dumps(result))

    def test_remote_failure_remains_failed_when_authority_is_required(self):
        client = AuthorityClient(endpoint="https://signature.example", api_key="session-key")

        with patch("urllib.request.urlopen", side_effect=OSError("offline")):
            record = client.sign({"artifact": "proposal"}, require_authority=True)

        self.assertEqual(record.status, "failed")
        self.assertEqual(record.signature_id, "")
        self.assertFalse(record.authority_issued)

    def test_unsigned_change_proposal_cannot_mutate_source(self):
        with tempfile.TemporaryDirectory() as repo:
            target = Path(repo) / "app.py"
            target.write_text("value = 1\n", encoding="utf-8")
            engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
            engine.repo_path = repo
            engine.workcell_registry = WorkCellRegistry(repo_path=repo)
            engine.workcell_registry.activate_execution(
                queue_seed_id="seed_unsigned",
                objective="Update app.py",
                manifest={"file_manifest": [{"file_path": "app.py"}]},
            )
            store = ChangeProposalStore(repo)
            proposal = store.create_from_provider_result(
                queue_seed_id="seed_unsigned",
                objective="Change app",
                provider_result={
                    "proposed_changes": [{
                        "file_path": "app.py",
                        "action": "MODIFY",
                        "new_content": "value = 2\n",
                    }],
                },
                allowed_paths=["app.py"],
            )
            proposal_id = proposal["proposal"]["proposal_id"]
            store.review_proposal(proposal_id, action="approve", actor="test")
            engine.change_proposal_store = store
            engine._sign_artifact = Mock(return_value={
                "status": "failed",
                "authority_issued": False,
                "signature_id": "",
            })

            result = engine._apply_change_proposal(proposal_id, actor="test")

            self.assertEqual(result["status"], "blocked")
            self.assertEqual(target.read_text(encoding="utf-8"), "value = 1\n")

    def test_engine_seed_signature_status_reports_fail_closed_when_unconfigured(self):
        engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
        engine.authority = AuthorityClient(endpoint="", api_key="")
        engine.signing_client = None
        engine._trust_integrity = False
        engine._trust_chain = []

        status = engine._get_seed_signature_status()

        self.assertFalse(status["connected"])
        self.assertFalse(status["core_contains_private_signing"])
        self.assertTrue(status["signing_required_for_source_mutation"])
        self.assertEqual(status["source_mutation_policy"], "blocked_until_direct_authority_signing_is_configured")
        self.assertEqual(status["creator_signup_policy"], "embedded_seed_signature_platform_identity")
        self.assertIn("registered SRT1 platform", status["platform_identity_flow"])

    def test_engine_seed_signature_status_does_not_call_configured_connected(self):
        engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
        engine.authority = AuthorityClient(endpoint="https://signature.example", api_key="session-key")
        engine.signing_client = engine.authority
        engine._trust_integrity = False
        engine._trust_chain = []

        status = engine._get_seed_signature_status()

        self.assertTrue(status["configured"])
        self.assertFalse(status["connected"])
        self.assertTrue(status["direct_signing_available"])
        self.assertEqual(status["trust_state"]["verification"], "unverified")

    def test_engine_seed_signature_probe_requires_external_authority(self):
        engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
        engine.repo_path = "repo"
        engine.manifest = {"integrity": {"manifest_hash": "manifest_1"}}
        engine.authority = AuthorityClient(endpoint="", api_key="")
        engine.signing_client = None
        engine._trust_integrity = False
        engine._trust_chain = []

        result = engine._probe_seed_signature_authority()

        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["probe"], "not_run")

    def test_engine_seed_signature_session_fails_closed_when_unconfigured(self):
        engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
        engine.repo_path = "repo"
        engine.manifest = {"integrity": {"manifest_hash": "manifest_1"}}
        engine.authority = AuthorityClient(endpoint="", api_key="")

        result = engine._create_seed_signature_session({
            "artifact_type": "creator_identity",
            "title": "Create or link Seed Signature identity from SRT-1",
        })

        self.assertEqual(result["status"], "unavailable")
        self.assertIn("not configured", result["error"])
        self.assertFalse(result["core_contains_private_signing"])
        self.assertEqual(result["signature_authority"], "seed_signature_external")


if __name__ == "__main__":
    unittest.main()
