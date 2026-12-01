import json
import tempfile
import unittest
from pathlib import Path

from srt1_code_indexer.engine import SRT1Engine
from srt1_platform.project_foundry import LocalRepositoryProvider, ProjectCreationRequest, ProjectFoundry
from srt1_platform.repository_activation import RepositoryActivationRegistry


class TestProjectCapabilityEditor(unittest.TestCase):
    def test_founder_can_replace_unapproved_capability_draft_without_changing_seed(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(
                str(Path(root) / "state"), max_repositories=None, plan="pro", entitlement_verified=True
            )
            created = ProjectFoundry(registry, {"local": LocalRepositoryProvider()}).create(
                ProjectCreationRequest(
                    name="Capability Studio",
                    parent_directory=str(Path(root) / "projects"),
                    brief={"idea": "Build governed software.", "product_type": "web_application"},
                )
            )
            engine = object.__new__(SRT1Engine)
            engine._get_repository_registry = lambda: registry
            repo_id = created["repository"]["repo_id"]
            original = engine._get_project_governance_draft(repo_id)

            updated = engine._update_project_governance_draft(repo_id, {"capabilities": [
                {"statement": "Creators can define the product mission.", "required": True},
                {"statement": "Creators can select an optional deployment target.", "required": False},
            ]})

            self.assertEqual(updated["status"], "ready_for_review")
            self.assertEqual(updated["seed"]["seed_id"], original["seed"]["seed_id"])
            capabilities = updated["specification"]["capabilities"]
            self.assertEqual([item["id"] for item in capabilities], ["C1", "C2"])
            self.assertEqual([item["required"] for item in capabilities], [True, False])
            self.assertFalse(updated["specification"]["owner_approved"])
            self.assertEqual(updated["specification"]["status"], "draft")

            draft_path = Path(created["repository"]["path"]) / ".srt1" / "foundry" / "forge_specification.draft.json"
            draft = json.loads(draft_path.read_text("utf-8"))
            draft["status"] = "activated"
            draft["owner_approved"] = True
            draft_path.write_text(json.dumps(draft), encoding="utf-8")
            rejected = engine._update_project_governance_draft(repo_id, {"capabilities": capabilities})
            self.assertEqual(rejected["status"], "rejected")

        engine_source = Path("srt1_code_indexer/engine.py").read_text(encoding="utf-8")
        page = Path("srt1_platform/pwa/experience.html").read_text(encoding="utf-8")
        self.assertIn('path.endswith("/governance-draft")', engine_source)
        self.assertIn('id="capabilityEditorOverlay"', page)
        self.assertIn("addDraftCapability", page)
        self.assertIn("saveDraftCapabilities", page)
        self.assertIn("Required capability", page)


if __name__ == "__main__":
    unittest.main()
