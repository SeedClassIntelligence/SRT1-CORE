import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from srt1_code_indexer.engine import SRT1Engine


class DeltaAuditPersistenceTests(unittest.TestCase):
    def test_delta_audit_is_written_atomically(self):
        with tempfile.TemporaryDirectory() as repo:
            engine = SRT1Engine.__new__(SRT1Engine)
            engine.repo_path = repo
            result = engine._persist_delta_audit({"status": "verified", "changes": 2})
            saved = json.loads(Path(repo, "srt1_audit_delta.json").read_text(encoding="utf-8"))

        self.assertEqual(result["status"], "saved")
        self.assertEqual(saved["changes"], 2)
        self.assertFalse(Path(result["temporary_path"]).exists())

    def test_locked_primary_path_creates_recoverable_pending_evidence(self):
        with tempfile.TemporaryDirectory() as repo:
            engine = SRT1Engine.__new__(SRT1Engine)
            engine.repo_path = repo
            real_replace = os.replace
            primary = os.path.realpath(Path(repo, "srt1_audit_delta.json"))

            def lock_primary(source, destination):
                if os.path.realpath(destination) == primary:
                    raise PermissionError("simulated locked audit file")
                return real_replace(source, destination)

            with patch("srt1_code_indexer.engine.os.replace", side_effect=lock_primary):
                result = engine._persist_delta_audit({"status": "verified", "changes": 3})

            pending = Path(result["pending_path"])
            saved = json.loads(pending.read_text(encoding="utf-8"))

        self.assertEqual(result["status"], "pending")
        self.assertEqual(result["reason"], "primary_path_unavailable")
        self.assertEqual(saved["changes"], 3)
        self.assertIn(".srt1", str(pending))


if __name__ == "__main__":
    unittest.main()
