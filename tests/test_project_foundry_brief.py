import json
import tempfile
import unittest
from pathlib import Path

from srt1_platform.project_foundry import LocalRepositoryProvider, ProjectCreationRequest, ProjectFoundry
from srt1_platform.repository_activation import RepositoryActivationRegistry


class TestProjectFoundryBrief(unittest.TestCase):
    def test_founder_brief_is_preserved_in_created_workspace(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(
                str(Path(root) / "state"), max_repositories=None, plan="pro", entitlement_verified=True
            )
            foundry = ProjectFoundry(registry, providers={"local": LocalRepositoryProvider()})
            result = foundry.create(ProjectCreationRequest(
                name="Field Studio",
                parent_directory=str(Path(root) / "projects"),
                provider="local",
                brief={
                    "idea": "Help creators build governed software from anywhere.",
                    "product_type": "web_application",
                    "preferred_stack": "TypeScript and Python",
                    "storage_mode": "local",
                    "assistant_preference": "codex",
                },
            ))

            brief_path = Path(result["repository"]["path"]) / ".srt1" / "project_brief.json"
            brief = json.loads(brief_path.read_text(encoding="utf-8"))
            self.assertEqual(brief["idea"], "Help creators build governed software from anywhere.")
            self.assertEqual(brief["product_type"], "web_application")
            self.assertEqual(brief["preferred_stack"], "TypeScript and Python")
            self.assertEqual(brief["storage_mode"], "local")
            self.assertEqual(brief["assistant_preference"], "codex")
            self.assertEqual(brief["schema_version"], 1)

    def test_foundry_ui_collects_the_brief_without_claiming_custody_is_connected(self):
        page = Path("srt1_platform/pwa/experience.html").read_text(encoding="utf-8")
        for marker in (
            'id="newProjectIdea"',
            'id="newProjectType"',
            'id="newProjectStack"',
            'id="newProjectStorage"',
            'id="newProjectAssistant"',
            "brief:",
        ):
            self.assertIn(marker, page)
        self.assertIn("Custody-managed (requires connection)", page)
        self.assertIn('value="custody" disabled', page)


if __name__ == "__main__":
    unittest.main()
