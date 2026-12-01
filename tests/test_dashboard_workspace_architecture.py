from pathlib import Path
import unittest


class DashboardWorkspaceArchitectureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dashboard = (
            Path(__file__).resolve().parents[1]
            / "srt1_platform"
            / "pwa"
            / "dashboard.html"
        ).read_text(encoding="utf-8")

    def test_overview_leads_with_continuity_and_active_work(self):
        self.assertIn('id="missionOverview"', self.dashboard)
        self.assertIn("AI Continuity State", self.dashboard)
        self.assertIn("Active Work", self.dashboard)
        self.assertIn("Needs Your Review", self.dashboard)
        self.assertIn("Next Best Action", self.dashboard)

    def test_technical_inventory_is_progressively_disclosed(self):
        self.assertIn("Configure Project", self.dashboard)
        self.assertIn("Full repository controls, entitlement, and known projects", self.dashboard)
        self.assertIn("settingsToolStage.appendChild(repoManager)", self.dashboard)
        self.assertIn("intelligenceToolStage.appendChild(codebaseMap)", self.dashboard)
        self.assertIn("overviewPane.insertBefore(missionOverview, overviewPane.firstChild)", self.dashboard)

    def test_duplicate_top_tab_bar_is_removed(self):
        self.assertNotIn('class="dash-tabs"', self.dashboard)

    def test_workcells_prioritize_active_work_over_registry_dump(self):
        self.assertIn("Your Governed Work", self.dashboard)
        self.assertIn('id="workcellViewFilter"', self.dashboard)
        self.assertIn("Active and recent work", self.dashboard)
        self.assertIn("visibleExecutions", self.dashboard)
        self.assertIn("slice(0, 8)", self.dashboard)
        self.assertIn("Open technical details", self.dashboard)
        self.assertIn("window.scrollTo({ top: 0", self.dashboard)

    def test_intelligence_is_architecture_first_with_on_demand_tools(self):
        self.assertIn('id="intelligenceWorkspace"', self.dashboard)
        self.assertIn("How this module is built", self.dashboard)
        self.assertIn("Architecture at a glance", self.dashboard)
        self.assertIn("Risk that deserves attention", self.dashboard)
        self.assertIn("Explore technical intelligence", self.dashboard)
        self.assertIn("showIntelligenceTool", self.dashboard)
        self.assertIn("intelligence-tool-surface", self.dashboard)

    def test_reflection_is_a_decision_workspace_not_a_findings_feed(self):
        self.assertIn('id="reflectionWorkspace"', self.dashboard)
        self.assertIn("What needs a decision", self.dashboard)
        self.assertIn("Blocking now", self.dashboard)
        self.assertIn("Needs review", self.dashboard)
        self.assertIn("Informational", self.dashboard)
        self.assertIn("showReflectionTool", self.dashboard)
        self.assertIn("reflection-tool-surface", self.dashboard)

    def test_seeds_show_lifecycle_before_queue_records(self):
        self.assertIn('id="seedLifecycleWorkspace"', self.dashboard)
        self.assertIn("From intent to verified completion", self.dashboard)
        self.assertIn("Plant", self.dashboard)
        self.assertIn("Understand", self.dashboard)
        self.assertIn("WorkCell", self.dashboard)
        self.assertIn("Verify", self.dashboard)
        self.assertIn("Decide", self.dashboard)
        self.assertIn("showSeedTool", self.dashboard)
        self.assertIn("seed-tool-surface", self.dashboard)

    def test_connections_report_honest_state_before_configuration(self):
        self.assertIn('id="connectionsWorkspace"', self.dashboard)
        self.assertIn("How SRT-1 connects", self.dashboard)
        self.assertIn("Context delivery", self.dashboard)
        self.assertIn("Assistant runtime", self.dashboard)
        self.assertIn("Team intake", self.dashboard)
        self.assertIn("Mobile review", self.dashboard)
        self.assertIn("showConnectionTool", self.dashboard)
        self.assertIn("connection-tool-surface", self.dashboard)

    def test_settings_separate_configuration_domains_and_hide_test_repositories(self):
        self.assertIn('id="settingsWorkspace"', self.dashboard)
        self.assertIn("Configure this SRT-1 engine", self.dashboard)
        self.assertIn("Project &amp; runtime", self.dashboard)
        self.assertIn("Plan &amp; billing", self.dashboard)
        self.assertIn("Install &amp; mobile", self.dashboard)
        self.assertIn("External authority", self.dashboard)
        self.assertIn("isUserVisibleRepository", self.dashboard)
        self.assertIn("diagnostic records hidden", self.dashboard)

    def test_control_room_uses_owner_readable_durable_workspace_routes(self):
        for route in ("overview", "work", "reviews", "intelligence", "integrations", "settings"):
            self.assertIn(f'data-dashboard-route="{route}"', self.dashboard)
        self.assertIn("function resolveDashboardRoute", self.dashboard)
        self.assertIn("window.history.replaceState", self.dashboard)
        self.assertIn("window.addEventListener('hashchange'", self.dashboard)
        self.assertIn("Work", self.dashboard)
        self.assertIn("Reviews", self.dashboard)
        self.assertIn("Integrations", self.dashboard)

    def test_sidebar_preserves_the_complete_srt1_operating_model(self):
        for section in ("Create &amp; Operate", "Understand &amp; Review", "Govern &amp; Connect"):
            self.assertIn(section, self.dashboard)
        for destination in (
            "Workspace / Playground",
            "Overview",
            "Work",
            "Reviews",
            "Intelligence",
            "Integrations",
            "Constellation",
            "Observatory",
            "Settings",
        ):
            self.assertIn(destination, self.dashboard)

    def test_overview_explains_the_three_distinct_protection_layers(self):
        self.assertIn('id="protectionModel"', self.dashboard)
        self.assertIn("How SRT-1 protects the work", self.dashboard)
        self.assertIn("SRT-1 coordinates", self.dashboard)
        self.assertIn("Forge governs proof", self.dashboard)
        self.assertIn("Custody controls access", self.dashboard)
        self.assertIn("Not required for private local work", self.dashboard)

    def test_workcell_exposes_forge_governance_at_the_completion_boundary(self):
        self.assertIn('id="workcellForgeGovernance"', self.dashboard)
        self.assertIn("Forge Governance", self.dashboard)
        self.assertIn("loadForgeGovernance", self.dashboard)
        self.assertIn("/api/v1/forge/status", self.dashboard)
        self.assertIn("Forge evidence is required before this WorkCell can be completed", self.dashboard)

    def test_reviews_expose_forge_evidence_without_replacing_owner_decision(self):
        self.assertIn('id="reviewForgeGovernance"', self.dashboard)
        self.assertIn("Build proof before decision", self.dashboard)
        self.assertIn("Forge determines whether the evidence permits a completion claim", self.dashboard)
        self.assertIn("The owner determines whether the work is accepted", self.dashboard)

    def test_integrations_report_custody_without_claiming_creator_approval(self):
        self.assertIn('id="custodyConnectionState"', self.dashboard)
        self.assertIn('id="custodyIntegrationDetail"', self.dashboard)
        self.assertIn("/api/v1/custody/status", self.dashboard)
        self.assertIn("Enterprise external access", self.dashboard)
        self.assertIn("Private local work does not require Custody", self.dashboard)

    def test_workcell_exposes_governed_external_access_request(self):
        self.assertIn('id="workcellCustodyAccess"', self.dashboard)
        self.assertIn("External Repository Access", self.dashboard)
        self.assertIn("Send to creator approval", self.dashboard)
        self.assertIn("requestCustodyAuthorization", self.dashboard)
        self.assertIn("/custody/authorize", self.dashboard)
        self.assertIn("SRT-1 derives this WorkCell's paths, current Git commit, and Forge proof", self.dashboard)
        self.assertNotIn('allowed_paths: document.getElementById', self.dashboard)


if __name__ == "__main__":
    unittest.main()
