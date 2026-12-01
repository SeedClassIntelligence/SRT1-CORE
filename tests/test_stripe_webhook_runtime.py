import hashlib
import hmac
import json
import tempfile
import unittest
from pathlib import Path

from srt1_platform.entitlements import RuntimeEntitlementProvider, StripeWebhookError


class StripeWebhookRuntimeTests(unittest.TestCase):
    secret = "whsec_test_only"
    now = 1794072000
    prices = {"price_pro": "pro", "price_enterprise": "enterprise"}

    def signed(self, event, timestamp=None):
        timestamp = self.now if timestamp is None else timestamp
        payload = json.dumps(event, separators=(",", ":")).encode()
        digest = hmac.new(self.secret.encode(), str(timestamp).encode() + b"." + payload,
                          hashlib.sha256).hexdigest()
        return payload, f"t={timestamp},v1={digest}"

    def event(self, event_id, created, status="active", price="price_pro"):
        return {
            "id": event_id, "created": created,
            "type": "customer.subscription.updated",
            "data": {"object": {"customer": "cus_runtime", "status": status,
                                  "items": {"data": [{"price": {"id": price}}]}}},
        }

    def test_signed_subscription_event_persists_verified_plan(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", "cus_runtime")
            payload, signature = self.signed(self.event("evt_pro", 200))
            result = provider.apply_stripe_webhook(
                payload, signature, self.secret, self.prices, self.now,
            )
            current = provider.current()

        self.assertTrue(result["applied"])
        self.assertEqual(current["plan"], "pro")
        self.assertTrue(current["verified"])

    def test_duplicate_and_older_events_cannot_reapply_or_downgrade(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", "cus_runtime")
            newest, newest_sig = self.signed(self.event("evt_new", 300, price="price_enterprise"))
            provider.apply_stripe_webhook(newest, newest_sig, self.secret, self.prices, self.now)
            duplicate = provider.apply_stripe_webhook(newest, newest_sig, self.secret, self.prices, self.now)
            older, older_sig = self.signed(self.event("evt_old", 200, status="canceled"))
            stale = provider.apply_stripe_webhook(older, older_sig, self.secret, self.prices, self.now)
            current = provider.current()

        self.assertEqual(duplicate["reason"], "duplicate_event")
        self.assertEqual(stale["reason"], "stale_event")
        self.assertEqual(current["plan"], "enterprise")

    def test_invalid_or_stale_signature_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", "cus_runtime")
            payload, signature = self.signed(self.event("evt_bad", 200))
            with self.assertRaises(StripeWebhookError):
                provider.apply_stripe_webhook(payload, "t=1,v1=bad", self.secret, self.prices, self.now)
            with self.assertRaises(StripeWebhookError):
                provider.apply_stripe_webhook(payload, signature, self.secret, self.prices, self.now + 301)

    def test_cancellation_and_unknown_prices_fail_closed_to_core(self):
        for status, price in (("canceled", "price_pro"), ("active", "price_unknown")):
            with self.subTest(status=status, price=price), tempfile.TemporaryDirectory() as directory:
                provider = RuntimeEntitlementProvider(Path(directory) / "entitlements.db", "cus_runtime")
                payload, signature = self.signed(self.event("evt_core", 200, status=status, price=price))
                provider.apply_stripe_webhook(payload, signature, self.secret, self.prices, self.now)
                self.assertEqual(provider.current()["plan"], "core")

    def test_runtime_exposes_dedicated_signature_authenticated_route(self):
        source = Path(__file__).resolve().parents[1] / "srt1_code_indexer" / "engine.py"
        text = source.read_text(encoding="utf-8")
        self.assertIn('/api/v1/billing/stripe/webhook', text)
        self.assertIn('Stripe-Signature', text)
        self.assertIn('SRT1_STRIPE_WEBHOOK_SECRET', text)


if __name__ == "__main__":
    unittest.main()
