import unittest
from unittest.mock import Mock
from srt1_platform.custody_attribution import reconcile_commit


class AcceptedCommitAttributionTests(unittest.TestCase):
    def test_failure_is_visible_and_retry_recovers_without_signing_again(self):
        ledger = {}
        session = "44e93bb9-b2b3-473e-bc27-c4cb6e315394"
        commit = "a" * 40
        accepted = {"session_id": session, "commit": commit}
        signer = Mock(return_value={"signature_id": "test-authority-record"})
        verify = Mock(return_value=True)
        publish = Mock(side_effect=[OSError("service offline"), True])
        def save(record):
            ledger[(session, commit)] = record.copy()
        def run():
            return reconcile_commit(accepted, ledger.get((session,commit)), signer, verify, save, publish)
        self.assertNotEqual(run()["status"], "verified")
        self.assertEqual(run()["status"], "verified")
        self.assertEqual(run()["status"], "verified")
        self.assertEqual(signer.call_count, 1)
        self.assertEqual(publish.call_count, 2)