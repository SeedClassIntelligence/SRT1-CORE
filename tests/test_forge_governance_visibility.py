import tempfile
import unittest
from pathlib import Path

from srt1_code_indexer.engine import SRT1Engine
from srt1_platform.workcell import WorkCellRegistry


class TestForgeGovernanceVisibility(unittest.TestCase):
    def test_status_separates_dispatch_authority_from_completion_proof(self):
        with tempfile.TemporaryDirectory() as root:
            engine = object.__new__(SRT1Engine)
            engine.repo_path = root
            engine.workcell_registry = WorkCellRegistry(repo_path=root)

            status = engine._get_forge_governance_status()

        self.assertFalse(status["dispatch_authority"]["allowed"])
        self.assertEqual(status["dispatch_authority"]["reason"], "forge_not_adopted")
        self.assertFalse(status["completion_proof"]["allowed"])
        self.assertIn("next_action", status)
        self.assertIn("open_holds", status)

        page = Path("srt1_platform/pwa/experience.html").read_text(encoding="utf-8")
        for marker in (
            "renderForgeGovernance",
            "Specification approval",
            "Assistant dispatch",
            "Proof gate",
            "Open holds",
            "forge-governance",
            "const ready = Boolean(governanceAuthorized && pkgReady",
        ):
            self.assertIn(marker, page)


if __name__ == "__main__":
    unittest.main()
