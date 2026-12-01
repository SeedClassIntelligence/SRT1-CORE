import json
import tempfile
import unittest
from pathlib import Path

from srt1_platform.project_foundry import LocalRepositoryProvider, ProjectCreationRequest, ProjectFoundry
from srt1_platform.repository_activation import RepositoryActivationRegistry


class TestProjectFoundryGovernance(unittest.TestCase):
    def test_idea_becomes_canonical_seed_and_unapproved_forge_draft(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(
                str(Path(root) / "state"), max_repositories=None, plan="pro", entitlement_verified=True
            )
            foundry = ProjectFoundry(registry, providers={"local": LocalRepositoryProvider()})
            idea = "Give creators a governed way to build and release software."
            result = foundry.create(ProjectCreationRequest(
                name="Creator Studio",
                parent_directory=str(Path(root) / "projects"),
                brief={"idea": idea, "product_type": "web_application"},
            ))

            repository = Path(result["repository"]["path"])
            queue = json.loads((repository / ".srt1" / "seeds" / "seed_queue.json").read_text("utf-8"))
            seed = next(iter(queue["seeds"].values()))
            self.assertEqual(seed["intent"], idea)
            self.assertEqual(seed["source"], "project_foundry")
            self.assertEqual(seed["stage"], "planted")

            draft = json.loads(
                (repository / ".srt1" / "foundry" / "forge_specification.draft.json").read_text("utf-8")
            )
            self.assertEqual(draft["status"], "draft")
            self.assertFalse(draft["owner_approved"])
            self.assertTrue(draft["requires_owner_approval"])
            self.assertEqual(draft["seed_id"], seed["seed_id"])
            self.assertEqual(draft["capabilities"][0]["statement"], idea)
            self.assertRegex(draft["project_brief_sha256"], r"^[0-9a-f]{64}$")
            self.assertFalse((repository / ".forge" / "forge.json").exists())
            self.assertEqual(result["bootstrap"]["seed_id"], seed["seed_id"])
            self.assertEqual(result["bootstrap"]["forge_specification_status"], "draft")


if __name__ == "__main__":
    unittest.main()
