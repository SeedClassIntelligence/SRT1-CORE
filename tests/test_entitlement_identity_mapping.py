import hashlib
import hmac
import json
import tempfile
import unittest
from pathlib import Path

from srt1_code_indexer import engine as engine_module
from srt1_platform.entitlements import EntitlementBindingError, RuntimeEntitlementProvider
from srt1_platform.repository_activation import RepositoryActivationRegistry


class EntitlementIdentityMappingTests(unittest.TestCase):
    def setUp(self):
        self.secret = "whsec_test_only"
        self.now = 1794072000

    def signed_event(self, user_id="user_1", customer_id="cus_1", event_id="evt_1"):
        event = {
            "id": event_id, "created": 200, "type": "customer.subscription.updated",
            "data": {"object": {
                "customer": customer_id, "status": "active",
                "metadata": {"srt1_user_id": user_id},
                "items": {"data": [{"price": {"id": "price_pro"}}]},
            }},
        }
        payload = json.dumps(event, separators=(",", ":")).encode()
        digest = hmac.new(self.secret.encode(), str(self.now).encode() + b"." + payload,
                          hashlib.sha256).hexdigest()
        return payload, f"t={self.now},v1={digest}"

    def test_verified_webhook_binds_customer_to_srt1_user(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", None)
            payload, signature = self.signed_event()
            result = provider.apply_stripe_webhook(
                payload, signature, self.secret, {"price_pro": "pro"}, self.now,
            )
            entitlement = provider.current_for_user("user_1")

        self.assertTrue(result["applied"])
        self.assertEqual(entitlement["subject_id"], "user_1")
        self.assertEqual(entitlement["customer_id"], "cus_1")
        self.assertEqual(entitlement["plan"], "pro")

    def test_customer_and_user_bindings_are_one_to_one(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", None)
            provider.bind_customer("user_1", "cus_1", "evt_1")
            with self.assertRaises(EntitlementBindingError):
                provider.bind_customer("user_2", "cus_1", "evt_2")
            with self.assertRaises(EntitlementBindingError):
                provider.bind_customer("user_1", "cus_2", "evt_3")

    def test_unmapped_user_fails_closed_without_leaking_another_users_plan(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", None)
            provider.bind_customer("user_1", "cus_1", "evt_1")
            provider.record_verified("cus_1", "enterprise", "evt_1", 200)
            unmapped = provider.current_for_user("user_2")

        self.assertEqual(unmapped["plan"], "core")
        self.assertFalse(unmapped["verified"])
        self.assertNotIn("customer_id", unmapped)

    def test_engine_resolves_entitlement_for_authenticated_user(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", None)
            provider.bind_customer("user_1", "cus_1", "evt_1")
            provider.record_verified("cus_1", "pro", "evt_1", 200)
            engine = engine_module.SRT1Engine.__new__(engine_module.SRT1Engine)
            engine.entitlement_provider = provider
            engine.repository_registry = RepositoryActivationRegistry(
                state_dir=str(Path(directory) / "repositories")
            )
            result = engine._get_entitlement_status(user_id="user_1")

        self.assertEqual(result["plan"], "pro")
        self.assertTrue(result["verified"])


if __name__ == "__main__":
    unittest.main()
