# Custody Core and Seed Signature Integration

## Authority boundaries

- SRT-1 constructs the work and release context.
- Custody Core controls repository access, scoped work sessions, evidence, attribution and promotion.
- Seed Signature owns its private signing key and signs only after its own authorization ceremony.
- The creator remains the Custody authority that registers or revokes the Seed Signature public key and approves promotion.

No private Seed Signature key is stored by or sent to SRT-1 or Custody Core.

## Attestation handshake

1. The creator registers Seed Signature's Ed25519 or P-256 public key in Custody Core as an attestation authority.
2. SRT-1 constructs the exact `custody-core.attestation.v1` canonical JSON statement for one commit produced by one Custody work session.
3. SRT-1 sends that UTF-8 signing input and its SHA-256 to Seed Signature using the external authority boundary.
4. Seed Signature returns its authority id, algorithm, detached base64url signature, signature id and the signed-input SHA-256.
5. SRT-1 refuses a mismatched authority, digest, algorithm or incomplete response.
6. SRT-1 returns two separate artifacts:
   - `custody_submission`: only the fields Custody Core accepts;
   - `seed_signature_receipt`: Seed Signature lineage retained by SRT-1.
7. The creator's authenticated Custody surface submits the detached attestation. Custody verifies it before storage.

## What is implemented

`srt1_platform/custody_attestation.py` implements the deterministic statement and fail-closed bridge. Its contract tests are in `tests/test_custody_seed_signature.py`.

## What remains configuration or external work

- The Seed Signature service URL and authenticated signing transport.
- The Seed Signature authority public key and Custody authority id.
- The owner-facing ceremony that shows the exact claim, commit, payload hash and work session before signing.
- Live interoperability against a deployed Custody Core and Seed Signature service.
- Custody Core repository hygiene: synchronize `package-lock.json` and add a pinned Windows/x64 Gitleaks test build.

The existing SRT-1 `CustodyClient.request_authorization()` now submits `/api/v2/work-sessions` using a short-lived machine JWT assertion. The dashboard handler derives the objective, commit, and file scope from the WorkCell. Custody returns the session for creator approval.

The runtime configuration uses `SRT1_CUSTODY_URL`, `SRT1_CUSTODY_PRINCIPAL_ID`, `SRT1_CUSTODY_KEY_ID`, `SRT1_CUSTODY_ALGORITHM` (`EdDSA` or `ES256`), `SRT1_CUSTODY_PROJECT_ID`, `SRT1_CUSTODY_REPOSITORY_ID`, and `SRT1_CUSTODY_SPONSOR_ID`. Each repository runtime has its own mapping. The machine signer uses `SRT1_CUSTODY_SIGNER_ENDPOINT` and `SRT1_CUSTODY_SIGNER_API_KEY`. It receives base64-encoded JWT signing bytes and returns a detached base64url signature of 64 bytes. The machine key belongs to a registered Custody service principal.

The request has a 60-second assertion and a session lifetime between 60 seconds and 24 hours. The owner approves the session through Custody. Read requests carry an empty write scope. Literal WorkCell paths containing glob syntax are rejected to prevent scope expansion. Transport redirects are refused. Health checks report reachability only.

Disposable integration tests exercised the real SRT-1 request handler against a local Custody API with temporary machine keys and database fixtures. Custody authenticated the signature, recorded a scoped pending session, rejected another creator's approval, and accepted its owner's approval. The fixtures supply WorkCell and Forge evidence and a synthetic base commit. The full browser workflow and real repository checkout remain to be exercised. An embedded PostgreSQL cleanup attempt reported a Windows EBUSY error after the two integration tests passed.

Seed Signature's existing widget mapping remains the source for creator identity. Production binding of that identity to the Custody sponsor and authority still requires the actual external service contract. The detached attestation test uses a disposable signing authority.
