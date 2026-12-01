import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from srt1_code_indexer import engine as engine_module
from srt1_platform.entitlements import RuntimeEntitlementProvider
from srt1_platform.repository_activation import RepositoryActivationRegistry


class RuntimeEntitlementTests(unittest.TestCase):
    def test_unavailable_storage_degrades_to_unverified_core_without_crashing(self):
        with patch("srt1_platform.entitlements.sqlite3.connect", side_effect=sqlite3.OperationalError("denied")):
            provider = RuntimeEntitlementProvider("blocked/entitlements.db", "cus_paid")
            status = provider.current()

        self.assertEqual(status["plan"], "core")
        self.assertFalse(status["verified"])
        self.assertEqual(status["reason"], "storage_unavailable")

    def test_missing_identity_or_database_fails_closed_to_core(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "missing.db", subject_id=None)
            status = provider.current()

        self.assertEqual(status["plan"], "core")
        self.assertFalse(status["verified"])
        self.assertEqual(status["max_repositories"], 1)
        self.assertEqual(status["reason"], "identity_missing")

    def test_verified_paid_entitlement_is_read_from_persistent_projection(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "entitlements.db"
            provider = RuntimeEntitlementProvider(database, subject_id="cus_pro")
            provider.record_verified("cus_pro", "pro", "evt_pro", 200)
            status = provider.current()

        self.assertEqual(status["plan"], "pro")
        self.assertTrue(status["verified"])
        self.assertIsNone(status["max_repositories"])

    def test_engine_syncs_registry_before_project_registration(self):
        with tempfile.TemporaryDirectory() as root, \
             tempfile.TemporaryDirectory() as first, \
             tempfile.TemporaryDirectory() as second:
            provider = RuntimeEntitlementProvider(Path(root) / "entitlements.db", "cus_pro")
            provider.record_verified("cus_pro", "pro", "evt_pro", 200)
            engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
            engine.repo_path = first
            engine.port = 7499
            engine.manifest = {"integrity": {"manifest_hash": "m"}, "file_manifest": []}
            engine.entitlement_provider = provider
            engine.repository_registry = RepositoryActivationRegistry(
                state_dir=str(Path(root) / "repositories")
            )
            engine.workcell_registry = None
            engine._refresh_repository_activation()

            registered = engine._register_repository_path(second)
            entitlement = engine._get_entitlement_status()

        self.assertEqual(registered["status"], "registered")
        self.assertEqual(entitlement["plan"], "pro")
        self.assertEqual(entitlement["registered_repositories"], 2)

    def test_unverified_enterprise_record_cannot_unlock_enterprise(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "entitlements.db"
            provider = RuntimeEntitlementProvider(database, "cus_bad")
            provider.record_verified("cus_bad", "enterprise", "evt_bad", 200, verified=False)
            status = provider.current()

        self.assertEqual(status["plan"], "core")
        self.assertFalse(status["verified"])
        self.assertEqual(status["max_repositories"], 1)


if __name__ == "__main__":
    unittest.main()
