import json
from pathlib import Path
import unittest


class MobilePwaExperienceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1] / "srt1_platform" / "pwa"
        cls.experience = (root / "experience.html").read_text(encoding="utf-8")
        cls.installer = (root / "pwa-install.js").read_text(encoding="utf-8")
        cls.worker = (root / "sw.js").read_text(encoding="utf-8")
        cls.manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        cls.engine = (
            Path(__file__).resolve().parents[1] / "srt1_code_indexer" / "engine.py"
        ).read_text(encoding="utf-8")

    def test_standard_experience_is_the_installable_app_entry(self):
        self.assertIn('rel="manifest" href="manifest.json"', self.experience)
        self.assertIn('src="pwa-install.js"', self.experience)
        self.assertIn("navigator.serviceWorker.register('/sw.js')", self.experience)
        self.assertEqual(self.manifest["start_url"], "/experience.html")
        self.assertIn("guided", self.manifest["description"].lower())

    def test_service_worker_provides_shell_without_caching_dynamic_api(self):
        self.assertIn("SRT1_SHELL_CACHE", self.worker)
        self.assertIn("/experience.html", self.worker)
        self.assertIn("requestUrl.pathname.startsWith('/api/')", self.worker)
        self.assertIn("fetch(event.request)", self.worker)
        self.assertIn("caches.match('/experience.html')", self.worker)
        self.assertIn('"srt1_platform", "pwa", "manifest.json"', self.engine)
        self.assertIn('"srt1_platform", "pwa", "sw.js"', self.engine)

    def test_mobile_identity_and_layout_are_not_misclassified_or_overflowing(self):
        self.assertNotIn("const CONSUMER_PATHS = [''];", self.installer)
        self.assertIn("location.pathname === '/'", self.installer)
        self.assertIn("100dvh", self.experience)
        self.assertIn("scroll-snap-type: x mandatory", self.experience)
        self.assertIn("env(safe-area-inset-bottom", self.experience)
        self.assertIn("min-height: 44px", self.experience)


if __name__ == "__main__":
    unittest.main()
