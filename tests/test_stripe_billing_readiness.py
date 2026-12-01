import tempfile
import unittest
from pathlib import Path

from srt1_platform.entitlements import (
    RuntimeEntitlementProvider,
    StripeBillingConfigurationError,
    StripeBillingGateway,
)


class StripeBillingReadinessTests(unittest.TestCase):
    def test_missing_keys_report_readiness_without_exposing_secrets(self):
        gateway = StripeBillingGateway("", "", "", "")
        status = gateway.readiness()

        self.assertFalse(status["configured"])
        self.assertIn("SRT1_STRIPE_SECRET_KEY", status["missing"])
        self.assertNotIn("secret_key", status)
        with self.assertRaises(StripeBillingConfigurationError):
            gateway.create_checkout_session("user_1", "person@example.com", "pro")

    def test_checkout_carries_user_identity_but_does_not_grant_entitlement(self):
        calls = []

        def transport(path, fields):
            calls.append((path, fields))
            return {"id": "cs_test", "url": "https://checkout.stripe.test/session"}

        gateway = StripeBillingGateway(
            "sk_test", "price_pro", "price_enterprise", "https://app.example.test", transport
        )
        result = gateway.create_checkout_session("user_1", "person@example.com", "pro")

        self.assertEqual(result["checkout_url"], "https://checkout.stripe.test/session")
        self.assertEqual(calls[0][0], "/v1/checkout/sessions")
        self.assertEqual(calls[0][1]["client_reference_id"], "user_1")
        self.assertEqual(calls[0][1]["subscription_data[metadata][srt1_user_id]"], "user_1")
        self.assertEqual(calls[0][1]["line_items[0][price]"], "price_pro")

    def test_portal_requires_existing_bound_customer(self):
        gateway = StripeBillingGateway(
            "sk_test", "price_pro", "price_enterprise", "https://app.example.test",
            lambda path, fields: {"id": "bps_test", "url": "https://billing.stripe.test/portal"},
        )
        with self.assertRaises(StripeBillingConfigurationError):
            gateway.create_portal_session("")

    def test_provider_returns_customer_only_for_its_bound_user(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", None)
            provider.bind_customer("user_1", "cus_1", "evt_1")
            self.assertEqual(provider.customer_for_user("user_1"), "cus_1")
            self.assertIsNone(provider.customer_for_user("user_2"))

    def test_runtime_exposes_authenticated_billing_routes(self):
        source = (
            Path(__file__).resolve().parents[1] / "srt1_code_indexer" / "engine.py"
        ).read_text(encoding="utf-8")
        self.assertIn('"/api/v1/billing/status"', source)
        self.assertIn('"/api/v1/billing/checkout"', source)
        self.assertIn('"/api/v1/billing/portal"', source)
        self.assertIn("_authenticate_cloud()", source)

    def test_plan_settings_expose_authenticated_checkout_and_portal_readiness(self):
        dashboard = (
            Path(__file__).resolve().parents[1] / "srt1_platform" / "pwa" / "dashboard.html"
        ).read_text(encoding="utf-8")
        self.assertIn('id="billingReadiness"', dashboard)
        self.assertIn("loadBillingStatus", dashboard)
        self.assertIn("startStripeCheckout", dashboard)
        self.assertIn("openStripePortal", dashboard)
        self.assertIn("Paid capability activates only after a verified Stripe webhook", dashboard)


if __name__ == "__main__":
    unittest.main()
