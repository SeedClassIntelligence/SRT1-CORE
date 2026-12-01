import tempfile
import unittest
from pathlib import Path

from srt1_code_indexer.engine import SRT1Engine
from srt1_platform.repository_activation import RepositoryActivationRegistry


class TestProjectFoundryAPI(unittest.TestCase):
    def test_engine_creates_project_and_exposes_versioned_route(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(
                str(Path(root) / "state"), max_repositories=None, plan="pro", entitlement_verified=True
            )
            engine = object.__new__(SRT1Engine)
            engine._get_repository_registry = lambda: registry

            result = engine._create_project({
                "name": "Field Studio",
                "parent_directory": str(Path(root) / "projects"),
                "provider": "local",
            })

            self.assertEqual(result["status"], "created")
            self.assertEqual(result["repository"]["name"], "field-studio")
            self.assertEqual(result["repository"]["repo_id"], registry.active_repository()["repo_id"])

        engine_source = Path("srt1_code_indexer/engine.py").read_text(encoding="utf-8")
        self.assertIn('path == "/api/v1/projects"', engine_source)
        self.assertIn("engine._create_project(body)", engine_source)


if __name__ == "__main__":
    unittest.main()
