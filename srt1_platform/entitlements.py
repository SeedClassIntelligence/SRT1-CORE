"""Persistent, fail-closed runtime entitlement projection for SRT-1."""

import hashlib
import hmac
import json
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
from contextlib import closing
from pathlib import Path
from typing import Optional


class StripeWebhookError(ValueError):
    """Raised when a Stripe webhook cannot be authenticated or projected."""


class EntitlementBindingError(ValueError):
    """Raised when a user/customer binding would violate one-to-one identity."""


class StripeBillingConfigurationError(ValueError):
    """Raised when authenticated billing cannot be started safely."""


class StripeBillingGateway:
    """Small stdlib-only Stripe billing client; entitlement still comes from verified webhooks."""

    def __init__(self, secret_key: str, pro_price_id: str, enterprise_price_id: str,
                 return_base_url: str, transport=None):
        self._secret_key = str(secret_key or "").strip()
        self._prices = {
            "pro": str(pro_price_id or "").strip(),
            "enterprise": str(enterprise_price_id or "").strip(),
        }
        self._return_base_url = str(return_base_url or "").strip().rstrip("/")
        self._transport = transport or self._stripe_post

    def readiness(self) -> dict:
        missing = []
        if not self._secret_key:
            missing.append("SRT1_STRIPE_SECRET_KEY")
        if not self._prices["pro"]:
            missing.append("SRT1_STRIPE_PRO_PRICE_ID")
        if not self._prices["enterprise"]:
            missing.append("SRT1_STRIPE_ENTERPRISE_PRICE_ID")
        if not self._valid_return_base_url():
            missing.append("SRT1_PUBLIC_URL")
        return {
            "configured": not missing,
            "checkout_ready": bool(self._secret_key and self._valid_return_base_url()
                                   and any(self._prices.values())),
            "portal_ready": bool(self._secret_key and self._valid_return_base_url()),
            "plans_ready": [plan for plan, price in self._prices.items() if price],
            "missing": missing,
            "entitlement_activation": "verified_stripe_webhook",
        }

    def create_checkout_session(self, user_id: str, email: str, plan: str,
                                customer_id: Optional[str] = None) -> dict:
        normalized_plan = str(plan or "").strip().lower()
        if not self._secret_key or not self._valid_return_base_url():
            raise StripeBillingConfigurationError("Stripe checkout is not configured")
        if normalized_plan not in self._prices or not self._prices[normalized_plan]:
            raise StripeBillingConfigurationError("The requested Stripe plan is not configured")
        user_id = str(user_id or "").strip()
        if not user_id:
            raise StripeBillingConfigurationError("Authenticated SRT-1 user identity is required")
        fields = {
            "mode": "subscription",
            "client_reference_id": user_id,
            "line_items[0][price]": self._prices[normalized_plan],
            "line_items[0][quantity]": "1",
            "metadata[srt1_user_id]": user_id,
            "subscription_data[metadata][srt1_user_id]": user_id,
            "success_url": f"{self._return_base_url}/experience.html?billing=success",
            "cancel_url": f"{self._return_base_url}/srt1-core.html#pricing",
        }
        if customer_id:
            fields["customer"] = str(customer_id)
        elif email:
            fields["customer_email"] = str(email)
        response = self._transport("/v1/checkout/sessions", fields)
        if not response.get("url"):
            raise StripeBillingConfigurationError("Stripe did not return a checkout URL")
        return {
            "session_id": response.get("id"),
            "checkout_url": response["url"],
            "plan": normalized_plan,
            "entitlement_active": False,
            "activation": "awaiting_verified_webhook",
        }

    def create_portal_session(self, customer_id: str) -> dict:
        if not self._secret_key or not self._valid_return_base_url():
            raise StripeBillingConfigurationError("Stripe billing portal is not configured")
        customer_id = str(customer_id or "").strip()
        if not customer_id:
            raise StripeBillingConfigurationError("A verified Stripe customer binding is required")
        response = self._transport("/v1/billing_portal/sessions", {
            "customer": customer_id,
            "return_url": f"{self._return_base_url}/experience.html",
        })
        if not response.get("url"):
            raise StripeBillingConfigurationError("Stripe did not return a billing portal URL")
        return {"portal_url": response["url"]}

    def _valid_return_base_url(self) -> bool:
        parsed = urllib.parse.urlparse(self._return_base_url)
        return parsed.scheme == "https" and bool(parsed.netloc) or (
            parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost"}
        )

    def _stripe_post(self, path: str, fields: dict) -> dict:
        request = urllib.request.Request(
            "https://api.stripe.com" + path,
            data=urllib.parse.urlencode(fields).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + self._secret_key,
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "SRT1-Core/2.3",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as exc:
            raise StripeBillingConfigurationError("Stripe billing request failed") from exc


class RuntimeEntitlementProvider:
    def __init__(self, database_path, subject_id: Optional[str]):
        self.database_path = str(Path(database_path))
        self.subject_id = str(subject_id or "").strip() or None
        self.storage_available = False
        self.storage_error = None
        try:
            Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
            self._initialize()
            self.storage_available = True
        except (OSError, sqlite3.Error) as exc:
            self.storage_error = str(exc)

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with closing(self._connect()) as connection, connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS customer_entitlements (
                    customer_id TEXT PRIMARY KEY,
                    plan TEXT NOT NULL,
                    verified INTEGER NOT NULL,
                    source TEXT NOT NULL,
                    event_id TEXT NOT NULL,
                    event_created INTEGER NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS stripe_events (
                    event_id TEXT PRIMARY KEY,
                    event_created INTEGER NOT NULL,
                    customer_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    applied INTEGER NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS user_customer_mappings (
                    user_id TEXT PRIMARY KEY,
                    customer_id TEXT NOT NULL UNIQUE,
                    source_event_id TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def record_verified(self, subject_id: str, plan: str, event_id: str,
                        event_created: int, verified: bool = True) -> None:
        """Project a previously verified billing event; webhook verification occurs upstream."""
        if not self.storage_available:
            raise RuntimeError("Entitlement storage is unavailable")
        normalized = str(plan or "core").lower()
        if normalized not in {"core", "pro", "enterprise"}:
            normalized = "core"
            verified = False
        with closing(self._connect()) as connection, connection:
            connection.execute("""
                INSERT INTO customer_entitlements
                (customer_id, plan, verified, source, event_id, event_created)
                VALUES (?, ?, ?, 'stripe_webhook', ?, ?)
                ON CONFLICT(customer_id) DO UPDATE SET
                  plan=excluded.plan, verified=excluded.verified,
                  source=excluded.source, event_id=excluded.event_id,
                  event_created=excluded.event_created
                WHERE excluded.event_created >= customer_entitlements.event_created
            """, (subject_id, normalized, int(bool(verified)), event_id, int(event_created)))

    def current(self) -> dict:
        if not self.storage_available:
            return self._core("storage_unavailable")
        if not self.subject_id:
            return self._core("identity_missing")
        return self._current_customer(self.subject_id, self.subject_id)

    def bind_customer(self, user_id: str, customer_id: str, event_id: str) -> None:
        user_id = str(user_id or "").strip()
        customer_id = str(customer_id or "").strip()
        if not user_id or not customer_id or not event_id:
            raise EntitlementBindingError("User, customer, and source event identity are required")
        with closing(self._connect()) as connection, connection:
            by_user = connection.execute(
                "SELECT customer_id FROM user_customer_mappings WHERE user_id = ?", (user_id,)
            ).fetchone()
            by_customer = connection.execute(
                "SELECT user_id FROM user_customer_mappings WHERE customer_id = ?", (customer_id,)
            ).fetchone()
            if by_user and by_user["customer_id"] != customer_id:
                raise EntitlementBindingError("SRT1 user is already bound to another Stripe customer")
            if by_customer and by_customer["user_id"] != user_id:
                raise EntitlementBindingError("Stripe customer is already bound to another SRT1 user")
            connection.execute("""
                INSERT OR IGNORE INTO user_customer_mappings
                (user_id, customer_id, source_event_id) VALUES (?, ?, ?)
            """, (user_id, customer_id, event_id))

    def current_for_user(self, user_id: str) -> dict:
        if not self.storage_available:
            return self._core("storage_unavailable", subject_id=user_id)
        with closing(self._connect()) as connection:
            mapping = connection.execute(
                "SELECT customer_id FROM user_customer_mappings WHERE user_id = ?", (user_id,)
            ).fetchone()
        if mapping is None:
            return self._core("customer_mapping_missing", subject_id=user_id)
        return self._current_customer(mapping["customer_id"], user_id)

    def customer_for_user(self, user_id: str) -> Optional[str]:
        if not self.storage_available:
            return None
        with closing(self._connect()) as connection:
            mapping = connection.execute(
                "SELECT customer_id FROM user_customer_mappings WHERE user_id = ?", (str(user_id or ""),)
            ).fetchone()
        return str(mapping["customer_id"]) if mapping else None

    def _current_customer(self, customer_id: str, subject_id: str) -> dict:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT * FROM customer_entitlements WHERE customer_id = ?",
                (customer_id,),
            ).fetchone()
        if row is None:
            return self._core("entitlement_missing", subject_id=subject_id)
        plan = str(row["plan"] or "core").lower()
        verified = bool(row["verified"])
        if not verified or plan not in {"core", "pro", "enterprise"}:
            return self._core("entitlement_unverified", subject_id=subject_id)
        return {
            "subject_id": subject_id,
            "customer_id": customer_id,
            "plan": plan,
            "verified": True,
            "max_repositories": 1 if plan == "core" else None,
            "multi_project": plan in {"pro", "enterprise"},
            "source": row["source"],
            "event_id": row["event_id"],
            "event_created": row["event_created"],
            "reason": "verified",
        }

    def apply_stripe_webhook(self, payload: bytes, signature_header: str,
                             webhook_secret: str, price_to_plan: dict,
                             now: int, tolerance_seconds: int = 300) -> dict:
        if not self.storage_available:
            raise StripeWebhookError("Entitlement storage is unavailable")
        if not webhook_secret:
            raise StripeWebhookError("Stripe webhook secret is not configured")
        fields = {}
        for part in str(signature_header or "").split(","):
            key, separator, value = part.partition("=")
            if separator:
                fields.setdefault(key.strip(), []).append(value.strip())
        try:
            timestamp = int(fields["t"][0])
            signatures = fields["v1"]
        except (KeyError, IndexError, ValueError) as exc:
            raise StripeWebhookError("Malformed Stripe-Signature header") from exc
        if abs(int(now) - timestamp) > tolerance_seconds:
            raise StripeWebhookError("Stripe webhook timestamp is outside tolerance")
        expected = hmac.new(
            webhook_secret.encode(), str(timestamp).encode() + b"." + payload,
            hashlib.sha256,
        ).hexdigest()
        if not any(hmac.compare_digest(expected, candidate) for candidate in signatures):
            raise StripeWebhookError("Stripe webhook signature verification failed")
        try:
            event = json.loads(payload)
        except (TypeError, json.JSONDecodeError) as exc:
            raise StripeWebhookError("Stripe webhook payload is not valid JSON") from exc

        event_id = str(event.get("id") or "")
        event_type = str(event.get("type") or "")
        subscription = event.get("data", {}).get("object", {})
        customer_id = str(subscription.get("customer") or "")
        if not event_id or not customer_id:
            raise StripeWebhookError("Stripe event and customer identity are required")
        created = int(event.get("created") or timestamp)
        status = str(subscription.get("status") or "")
        items = subscription.get("items", {}).get("data", [])
        price_ids = [item.get("price", {}).get("id") for item in items]
        paid_plan = next((price_to_plan.get(price_id) for price_id in price_ids
                          if price_to_plan.get(price_id) in {"pro", "enterprise"}), None)
        plan = paid_plan if status in {"active", "trialing"} and paid_plan else "core"
        user_id = str((subscription.get("metadata") or {}).get("srt1_user_id") or "").strip()
        if user_id:
            try:
                self.bind_customer(user_id, customer_id, event_id)
            except EntitlementBindingError as exc:
                raise StripeWebhookError(str(exc)) from exc

        with closing(self._connect()) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            if connection.execute(
                "SELECT 1 FROM stripe_events WHERE event_id = ?", (event_id,)
            ).fetchone():
                return {"applied": False, "reason": "duplicate_event", "event_id": event_id, "plan": plan}
            current = connection.execute(
                "SELECT event_created FROM customer_entitlements WHERE customer_id = ?",
                (customer_id,),
            ).fetchone()
            applied = current is None or created >= current["event_created"]
            connection.execute(
                "INSERT INTO stripe_events VALUES (?, ?, ?, ?, ?)",
                (event_id, created, customer_id, event_type or "unknown", int(applied)),
            )
            if applied:
                connection.execute("""
                    INSERT INTO customer_entitlements
                    (customer_id, plan, verified, source, event_id, event_created)
                    VALUES (?, ?, 1, 'stripe_webhook', ?, ?)
                    ON CONFLICT(customer_id) DO UPDATE SET
                      plan=excluded.plan, verified=1, source=excluded.source,
                      event_id=excluded.event_id, event_created=excluded.event_created
                """, (customer_id, plan, event_id, created))
        return {
            "applied": applied,
            "reason": "applied" if applied else "stale_event",
            "event_id": event_id,
            "customer_id": customer_id,
            "user_id": user_id or None,
            "plan": plan,
            "verified": True,
        }

    def _core(self, reason: str, subject_id: Optional[str] = None) -> dict:
        return {
            "subject_id": self.subject_id if subject_id is None else subject_id,
            "plan": "core",
            "verified": False,
            "max_repositories": 1,
            "multi_project": False,
            "source": "default",
            "reason": reason,
        }
