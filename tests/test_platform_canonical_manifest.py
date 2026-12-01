import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "srt1_platform" / "SRT1_PLATFORM_CANONICAL.json"


class CanonicalPlatformManifestTests(unittest.TestCase):
    def test_manifest_declares_complete_shipping_platform_boundary(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["product"]["name"], "SRT-1 Core")
        self.assertEqual(manifest["source_root"], ".")
        self.assertEqual(manifest["primary_entry_point"], "srt1_platform.cli:main")
        self.assertEqual(manifest["runtime_orchestrator"], "srt1_code_indexer/engine.py")
        self.assertEqual(
            manifest["standard_experience"],
            "srt1_platform/pwa/experience.html",
        )

        required_groups = (
            "authority_documents",
            "shipping_sources",
            "frontend_surfaces",
            "verification_sources",
        )
        for group in required_groups:
            self.assertTrue(manifest[group], group)
            for relative_path in manifest[group]:
                self.assertTrue((ROOT / relative_path).exists(), relative_path)

        excluded_roots = set(manifest["excluded_from_public_release"])
        self.assertIn("memory/", excluded_roots)
        self.assertIn("scia_memory/", excluded_roots)
        self.assertIn("scia_security/", excluded_roots)
        self.assertIn(".srt1/", excluded_roots)
        self.assertIn("developer-pwa/", excluded_roots)

    def test_manifest_preserves_owner_and_workcell_authority(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        flow = manifest["execution_authority_order"]

        self.assertEqual(flow[0], "owner_intent")
        self.assertLess(flow.index("workcell_scope"), flow.index("native_execution"))
        self.assertLess(flow.index("verification"), flow.index("owner_review"))
        self.assertEqual(flow[-1], "accepted_continuity_state")

    def test_required_external_runtime_dependencies_are_declared(self):
        project_config = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

        self.assertIn('"httpx>=', project_config)
        self.assertIn('"cryptography>=', project_config)


if __name__ == "__main__":
    unittest.main()
