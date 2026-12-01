import unittest
from pathlib import Path


class TestProjectFoundryExperience(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = Path("srt1_platform/pwa/experience.html").read_text(encoding="utf-8")

    def test_project_intake_exposes_new_project_foundry(self):
        self.assertIn("Create a new project", self.page)
        self.assertIn('id="newProjectName"', self.page)
        self.assertIn('id="newProjectParent"', self.page)
        self.assertIn('data-action-kind="create-project"', self.page)
        self.assertIn("async function createNewProject()", self.page)
        self.assertIn("postJson('/api/v1/projects'", self.page)
        self.assertIn("Review governance", self.page)
        self.assertIn("showGovernanceDraft", self.page)
        self.assertNotIn("await launchProject(repository.repo_id);", self.page)


if __name__ == "__main__":
    unittest.main()
