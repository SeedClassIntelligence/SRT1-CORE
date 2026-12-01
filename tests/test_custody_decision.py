import unittest
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from unittest.mock import patch
from srt1_platform.custody import CustodyClient


class CustodyDecisionTests(unittest.TestCase):
    def test_readback_binds_decision_to_original_workcell(self):
        session, principal, project, repo, sponsor, kid = [str(uuid4()) for _ in range(6)]
        mapping = dict(PRINCIPAL_ID=principal, PROJECT_ID=project, REPOSITORY_ID=repo,
                       SPONSOR_ID=sponsor, KEY_ID=kid, ALGORITHM="EdDSA")
        row = dict(id=session, project_id=project, repository_id=repo, sponsor_id=sponsor,
                   requested_by={"principal_id": principal}, approved_by="creator:" + sponsor,
                   approved_at=datetime.now(timezone.utc).isoformat(),
                   external_context={"namespace": "com.seedclass.srt1", "context":
                                     {"queue_seed_id": "seed", "workcell_id": "cell"}},
                   expires_at=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat())
        client = CustodyClient("https://custody.example", system_signer=lambda _: "A"*86)
        def lookup(url, headers, timeout):
            self.assertEqual(url, "https://custody.example/api/v2/work-sessions/"+session)
            self.assertTrue(headers["Authorization"].startswith("Bearer "))
            return {"work_session": row}
        with patch.dict("os.environ", {"SRT1_CUSTODY_"+k:v for k,v in mapping.items()}), patch.object(client, "_read_json", lookup, create=True):
            for raw, expected in [("approved","approved"),("rejected","denied"),("closed","revoked"),("expired","expired")]:
                row["status"] = raw
                self.assertEqual(client.read_decision(session, "seed", "cell")["status"], expected)
            row["status"] = "approved"
            self.assertEqual(client.read_decision(session, "other", "cell")["status"], "unavailable")
            row["approved_by"] = sponsor
            self.assertEqual(client.read_decision(session, "seed", "cell")["status"], "unavailable")
            row["approved_by"] = "creator:" + sponsor
            row["expires_at"] = (datetime.now(timezone.utc)-timedelta(seconds=1)).isoformat()
            self.assertEqual(client.read_decision(session, "seed", "cell")["status"], "expired")
