# SRT-1 Deployment Contract

This release deploys one SRT-1 engine around one mounted repository. It does not provide a multi-tenant remote code-execution service. Core remains one project; verified Pro or Enterprise entitlement expands the registered-project allowance, but customer repository transport and Enterprise Custody infrastructure remain separate deployment work.

## Canonical path

Docker is the portable contract. `render.yaml` is the first hosted implementation. The container runs deployment preflight before starting the engine and refuses to start when production identity or persistence is unsafe.

Required production configuration:

- `SRT1_REPO_PATH`: readable and writable mounted repository.
- `SRT1_DATA_DIR`: persistent mounted directory for SRT-1 state.
- `SRT1_CLOUD_DB`: persistent account/session database path.
- `SRT1_ENTITLEMENTS_DB`: persistent Stripe projection database path.
- `SRT1_PUBLIC_URL`: final HTTPS origin.
- `SRT1_AUTH_SECRET`: durable random value of at least 32 characters.
- `PORT`: listening port supplied by the host.

Run `python scripts/deployment_preflight.py --json` before startup. `/health` proves the process is alive. `/ready` additionally proves repository access, manifest availability, persistent storage, entitlement storage, durable production identity, and secure public origin.

## Stripe

Stripe is optional for a Core-only deployment. Configure all four values together or none:

- `SRT1_STRIPE_SECRET_KEY`
- `SRT1_STRIPE_WEBHOOK_SECRET`
- `SRT1_STRIPE_PRO_PRICE_ID`
- `SRT1_STRIPE_ENTERPRISE_PRICE_ID`

Create the Stripe webhook destination as:

`https://YOUR_HOST/api/v1/billing/stripe/webhook`

Subscribe to subscription creation, update, and deletion events. The subscription must retain `srt1_user_id` metadata created by SRT-1 checkout. Checkout completion never grants paid capability; the signed Stripe webhook projection does.

## PWA and networking

Production must use HTTPS. The service worker caches only the application shell. `/api/*` and `/dashboard-summary` remain network-only so authorization, review, and execution state cannot be replaced by stale cache data.

## Persistent volume

The Render blueprint mounts `/app/.srt1`. Back up that volume before deployment because it contains repository continuity, WorkCells, seeds, account sessions, and entitlement projection. The source repository itself is baked into this initial image; deployments that operate on a different repository must mount that repository and set `SRT1_REPO_PATH` accordingly.

## Verification

Before release:

1. Run `python -m unittest discover -s tests -q`.
2. Run `python scripts/deployment_preflight.py --json` with the production environment.
3. Confirm `/health` returns 200.
4. Confirm `/ready` returns 200 and every required check is true.
5. Confirm `/manifest.json` and `/sw.js` return 200 over HTTPS.
6. Confirm unauthenticated billing status and checkout return 401.
7. In Stripe test mode, complete checkout and confirm entitlement remains Core until the signed webhook arrives.

## Rollback

1. Disable auto-deploy and retain the previous image digest.
2. Snapshot the persistent volume before migration or release.
3. If readiness fails, restore the previous image without replacing the volume.
4. If a schema or state regression is confirmed, stop the service, restore the matching volume snapshot, then restore the previous image.
5. Re-run `/health`, `/ready`, account login, repository activation, and entitlement verification before reopening traffic.

Never roll back by deleting `.srt1`, the account database, or the entitlement database. Those are continuity and identity records, not disposable cache.
