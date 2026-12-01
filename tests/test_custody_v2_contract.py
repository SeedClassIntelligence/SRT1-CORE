"""C16 transport contract. Uses only disposable identities; never requests real access."""
import base64
import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch
from uuid import uuid4

from srt1_code_indexer.engine import SRT1Engine
from srt1_platform.custody import CustodyClient


class CustodyV2Contract(unittest.TestCase):
    def setUp(self):
        self.project, self.repo, self.owner, self.session, self.principal, self.kid = (
            str(uuid4()) for _ in range(6)
        )
        self.expiry = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
        self.env = patch.dict("os.environ", {
            "SRT1_CUSTODY_URL": "https://custody.invalid",
            "SRT1_CUSTODY_PRINCIPAL_ID": self.principal,
            "SRT1_CUSTODY_KEY_ID": self.kid,
            "SRT1_CUSTODY_ALGORITHM": "EdDSA",
            "SRT1_CUSTODY_PROJECT_ID": self.project,
            "SRT1_CUSTODY_REPOSITORY_ID": self.repo,
            "SRT1_CUSTODY_SPONSOR_ID": self.owner,
        }, clear=True)
        self.env.start()
        self.addCleanup(self.env.stop)
        e = self.engine = SRT1Engine.__new__(SRT1Engine)
        e.repo_path = "."
        self.registry = Mock()
        self.registry.get_execution_for_seed.return_value = {
            "workcell_id": "fixture-cell", "objective": "Review one file", "queue_seed_id": "fixture-seed"
        }
        self.registry.record_custody_authorization.return_value = {"status": "pending_creator_approval"}
        e._get_workcell_registry = lambda: self.registry
        e._get_workcell_allowed_paths = lambda _: ["src/example.py"]
        e._get_workcell_restricted_paths = lambda _: ["private/"]
        e._get_forge_governance_status = lambda: {
            "allowed": True, "current": True, "state_sha": "a"*64, "acceptance_criteria_sha": "b"*64
        }
        e._resolve_git_executable = lambda: "git"
        e._git_repository_identity = lambda *_: {"commit_sha": "c"*40}
        self.signed = []
        def sign(data):
            self.signed.append(data)
            return base64.urlsafe_b64encode(bytes(64)).rstrip(b"=").decode()
        e._custody_system_signer = sign
        self.response = {
            "session_id": self.session, "status": "requested", "requires_approval": True,
            "sponsor_id": self.owner, "branch_prefix": f"session/{self.session}/",
            "expires_at": self.expiry, "event_hash": "e"*64
        }
        self.post = e._custody_post_transport = Mock(return_value=self.response)

    def request(self, **changes):
        body = {"project_id": self.project, "repository": "fixture/example", "executor_identity": "fixture-agent",
                "expires_at": self.expiry, "access": "read", "allowed_paths": ["**"], "base_commit": "f"*40}
        return self.engine._request_custody_authorization("fixture-seed", {**body, **changes})

    def test_scoped_read_request_uses_fresh_assertions_and_records_only_pending_access(self):
        assertions = []
        for _ in range(2):
            result = self.request()
            url, raw, headers, _timeout = self.post.call_args.args
            self.assertEqual(url, "https://custody.invalid/api/v2/work-sessions")
            self.assertEqual(result["status"], "pending_creator_approval")
            self.assertTrue(result["recorded"])
            data = json.loads(raw)
            self.assertEqual((data["repository_id"], data["project_id"]), (self.repo, self.project))
            self.assertEqual(data["sponsor"], {"type":"creator","id":self.owner})
            self.assertEqual(data["base_commit"], "c"*40)
            self.assertEqual(data["access"]["allowed_read_paths"], ["src/example.py"])
            self.assertEqual(data["access"]["allowed_write_paths"], [])
            self.assertEqual(data["access"]["repository"], "read")
            self.assertTrue(data["access"]["prohibited_paths"])
            kind, token = headers["Authorization"].split()
            self.assertEqual(kind, "Bearer")
            head, claims, sig = token.split(".")
            decode = lambda s: json.loads(base64.urlsafe_b64decode(s + "="*(-len(s)%4)))
            self.assertEqual(decode(head)["kid"], self.kid)
            self.assertEqual(decode(head)["alg"], "EdDSA")
            self.assertEqual(self.signed[-1], (head+"."+claims).encode())
            c = decode(claims)
            self.assertEqual((c["iss"],c["sub"],c["aud"]), (self.principal,self.principal,"custody-core"))
            self.assertTrue(0 < c["exp"]-c["iat"] <= 300)
            assertions.append(c["jti"])
        self.assertNotEqual(*assertions)

    def test_unapproved_state_cannot_be_reported_as_granted(self):
        self.response.update(status="active", requires_approval=False)
        result = self.request()
        self.assertNotEqual(result["status"], "pending_creator_approval")
        self.registry.record_custody_authorization.assert_not_called()

    def test_health_and_signer_do_not_establish_operational_access(self):
        client = CustodyClient("https://custody.invalid", system_signer=self.engine._custody_system_signer,
                               transport=lambda *_: {"status":"ok","service":"Custody Core Server"})
        self.assertFalse(client.status()["operational_integration"])
