import subprocess
import tempfile
import unittest
from pathlib import Path

from srt1_platform.project_foundry import LocalRepositoryProvider, ProjectCreationRequest, ProjectFoundry
from srt1_platform.repository_activation import RepositoryActivationRegistry


class TestProjectFoundry(unittest.TestCase):
    def test_local_provider_creates_git_repository_and_registers_it(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(
                str(Path(root) / "state"), max_repositories=None, plan="pro", entitlement_verified=True
            )
            foundry = ProjectFoundry(registry, providers={"local": LocalRepositoryProvider()})

            result = foundry.create(
                ProjectCreationRequest(
                    name="Creator Studio",
                    parent_directory=str(Path(root) / "projects"),
                    provider="local",
                )
            )

            project_path = Path(result["repository"]["path"])
            self.assertEqual(project_path.name, "creator-studio")
            self.assertTrue((project_path / ".git").is_dir())
            self.assertEqual(result["provider"], "local")
            self.assertEqual(result["repository"]["repo_id"], registry.active_repository()["repo_id"])
            self.assertEqual(
                subprocess.run(
                    ["git", "-C", str(project_path), "branch", "--show-current"],
                    capture_output=True,
                    text=True,
                    check=True,
                ).stdout.strip(),
                "main",
            )

    def test_project_name_cannot_escape_parent_directory(self):
        with tempfile.TemporaryDirectory() as root:
            registry = RepositoryActivationRegistry(str(Path(root) / "state"))
            foundry = ProjectFoundry(registry, providers={"local": LocalRepositoryProvider()})
            with self.assertRaises(ValueError):
                foundry.create(
                    ProjectCreationRequest(
                        name="../outside",
                        parent_directory=str(Path(root) / "projects"),
                        provider="local",
                    )
                )


if __name__ == "__main__":
    unittest.main()
