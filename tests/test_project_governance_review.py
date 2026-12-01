import json
import tempfile
import unittest
from pathlib import Path

from srt1_code_indexer.engine import SRT1Engine
from srt1_platform.project_foundry import LocalRepositoryProvider, ProjectCreationRequest, ProjectFoundry
from srt1_platform.repository_activation import RepositoryActivationRegistry


class TestProjectGovernanceReview(unittest.TestCase):
    def test_founder_can_read_governance_bundle_before_launch(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(
                str(Path(root) / "state"), max_repositories=None, plan="pro", entitlement_verified=True
            )
            result = ProjectFoundry(registry, {"local": LocalRepositoryProvider()}).create(
                ProjectCreationRequest(
                    name="Governed Studio",
                    parent_directory=str(Path(root) / "projects"),
                    brief={"idea": "Build a creator-controlled studio.", "product_type": "web_application"},
                )
            )
            engine = object.__new__(SRT1Engine)
            engine._get_repository_registry = lambda: registry

            review = engine._get_project_governance_draft(result["repository"]["repo_id"])

            self.assertEqual(review["status"], "ready_for_review")
            self.assertEqual(review["brief"]["idea"], "Build a creator-controlled studio.")
            self.assertEqual(review["seed"]["source"], "project_foundry")
            self.assertEqual(review["specification"]["status"], "draft")
            self.assertFalse(review["specification"]["owner_approved"])
            self.assertEqual(review["allowed_next_action"], "owner_review")

        engine_source = Path("srt1_code_indexer/engine.py").read_text(encoding="utf-8")
        page = Path("srt1_platform/pwa/experience.html").read_text(encoding="utf-8")
        self.assertIn('path.startswith("/api/v1/projects/") and path.endswith("/governance-draft")', engine_source)
        self.assertIn("showGovernanceDraft", page)
        self.assertIn("Review governance", page)
        self.assertNotIn("await launchProject(repository.repo_id);", page)


if __name__ == "__main__":
    unittest.main()
