from pathlib import Path
import unittest


class StandardExperienceGuidanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.experience = (
            Path(__file__).resolve().parents[1]
            / "srt1_platform"
            / "pwa"
            / "experience.html"
        ).read_text(encoding="utf-8")

    def test_workspace_explains_current_state_boundary_and_next_action(self):
        self.assertIn('id="guidedWorkspace"', self.experience)
        self.assertIn("Where you are", self.experience)
        self.assertIn("Work boundary", self.experience)
        self.assertIn("What happens next", self.experience)
        self.assertIn("renderGuidedWorkspace", self.experience)
        self.assertIn("guidedPrimaryAction", self.experience)
        self.assertIn("guidedReviewAction", self.experience)

    def test_guidance_reuses_existing_workcell_and_review_paths(self):
        self.assertIn("openWorkcellConsole('overview')", self.experience)
        self.assertIn("showReviewContext()", self.experience)
        self.assertIn("stageForExecution(active)", self.experience)
        self.assertIn("allowedPaths.length", self.experience)

    def test_workcell_overview_leads_with_plain_language_before_technical_detail(self):
        self.assertIn("WorkCell brief", self.experience)
        self.assertIn("Purpose", self.experience)
        self.assertIn("Permitted work", self.experience)
        self.assertIn("Current condition", self.experience)
        self.assertIn("Owner action", self.experience)
        self.assertIn("workcellPlainLanguageState", self.experience)
        self.assertIn("workcellNextDecision", self.experience)
        self.assertIn("Technical status and trust", self.experience)
        self.assertIn('class="workcell-technical"', self.experience)


if __name__ == "__main__":
    unittest.main()
