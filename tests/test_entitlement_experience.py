import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPERIENCE = (ROOT / "srt1_platform" / "pwa" / "experience.html").read_text(encoding="utf-8")
DASHBOARD = (ROOT / "srt1_platform" / "pwa" / "dashboard.html").read_text(encoding="utf-8")


class EntitlementExperienceTests(unittest.TestCase):
    def test_consumer_project_menu_explains_edition_and_allowance(self):
        self.assertIn('id="projectEntitlement"', EXPERIENCE)
        self.assertIn("getJson('/api/v1/entitlement')", EXPERIENCE)
        self.assertIn("renderProjectEntitlement", EXPERIENCE)
        self.assertIn("grandfathered", EXPERIENCE)
        self.assertIn("View Pro options", EXPERIENCE)

    def test_consumer_connect_actions_are_disabled_when_core_limit_is_reached(self):
        self.assertIn("projectLimitReached", EXPERIENCE)
        self.assertIn("setProjectConnectAvailability", EXPERIENCE)
        self.assertIn("data-entitlement-connect", EXPERIENCE)
        self.assertIn("['choose-folder', 'paste-path', 'connect-github']", EXPERIENCE)

    def test_control_room_shows_machine_readable_entitlement_state(self):
        self.assertIn('id="repoEntitlementPlan"', DASHBOARD)
        self.assertIn('id="repoEntitlementUsage"', DASHBOARD)
        self.assertIn("/api/v1/entitlement", DASHBOARD)
        self.assertIn("renderRepositoryEntitlement", DASHBOARD)

    def test_limit_errors_are_rendered_instead_of_becoming_generic_errors(self):
        self.assertIn("renderRepositoryLimit", DASHBOARD)
        self.assertIn("result.status === 'limit_reached'", DASHBOARD)


if __name__ == "__main__":
    unittest.main()
