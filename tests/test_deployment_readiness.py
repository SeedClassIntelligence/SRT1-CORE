import tempfile
import unittest
from pathlib import Path

from scripts.deployment_preflight import evaluate_environment


class DeploymentReadinessTests(unittest.TestCase):
    def test_core_deployment_can_be_ready_without_stripe(self):
        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as data:
            result = evaluate_environment({
                "SRT1_DEPLOYMENT_MODE": "production",
                "SRT1_REPO_PATH": repo,
                "SRT1_DATA_DIR": data,
                "SRT1_AUTH_SECRET": "a" * 48,
                "SRT1_PUBLIC_URL": "https://srt1.example.test",
                "PORT": "7486",
            })
        self.assertTrue(result["ready"])
        self.assertIn("Stripe billing is disabled", " ".join(result["warnings"]))

    def test_partial_stripe_configuration_fails_preflight(self):
        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as data:
            result = evaluate_environment({
                "SRT1_DEPLOYMENT_MODE": "production",
                "SRT1_REPO_PATH": repo,
                "SRT1_DATA_DIR": data,
                "SRT1_AUTH_SECRET": "a" * 48,
                "SRT1_PUBLIC_URL": "https://srt1.example.test",
                "SRT1_STRIPE_SECRET_KEY": "sk_test_only",
                "PORT": "7486",
            })
        self.assertFalse(result["ready"])
        self.assertIn("partial", " ".join(result["errors"]).lower())

    def test_production_requires_durable_auth_and_https(self):
        with tempfile.TemporaryDirectory() as repo, tempfile.TemporaryDirectory() as data:
            result = evaluate_environment({
                "SRT1_DEPLOYMENT_MODE": "production",
                "SRT1_REPO_PATH": repo,
                "SRT1_DATA_DIR": data,
                "SRT1_PUBLIC_URL": "http://example.test",
                "PORT": "7486",
            })
        self.assertFalse(result["ready"])
        combined = " ".join(result["errors"])
        self.assertIn("SRT1_AUTH_SECRET", combined)
        self.assertIn("HTTPS", combined)

    def test_deployment_assets_define_persistence_and_readiness(self):
        root = Path(__file__).resolve().parents[1]
        dockerfile = (root / "Dockerfile").read_text(encoding="utf-8")
        render = (root / "render.yaml").read_text(encoding="utf-8")
        engine = (root / "srt1_code_indexer" / "engine.py").read_text(encoding="utf-8")
        deployment = (root / "docs" / "DEPLOYMENT.md").read_text(encoding="utf-8")

        self.assertIn("deployment_preflight.py", dockerfile)
        self.assertIn("/ready", dockerfile)
        self.assertIn("disk:", render)
        self.assertIn("SRT1_DATA_DIR", render)
        self.assertIn('os.environ.get("SRT1_CLOUD_DB"', engine)
        self.assertIn('path == "/ready"', engine)
        self.assertIn("Rollback", deployment)
        self.assertIn("Stripe webhook", deployment)


if __name__ == "__main__":
    unittest.main()
