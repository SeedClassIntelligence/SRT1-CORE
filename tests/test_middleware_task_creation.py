import tempfile
import unittest

from srt1_platform.middleware import SCIALiveEngine


class MiddlewareTaskCreationTests(unittest.TestCase):
    def test_real_engine_task_creation_returns_seed_identity(self):
        with tempfile.TemporaryDirectory() as repo_path:
            engine = SCIALiveEngine.__new__(SCIALiveEngine)
            engine.repo_path = repo_path
            engine.reflection_interval = 3
            engine.manifest = {"file_manifest": []}
            engine.symbol_table = {}
            engine.curation_report = {}
            result = engine.set_task("Authorized middleware task")

        self.assertEqual(result["status"], "task_set")
        self.assertIsInstance(result["seed_id"], str)
        self.assertTrue(result["seed_id"])


if __name__ == "__main__":
    unittest.main()
