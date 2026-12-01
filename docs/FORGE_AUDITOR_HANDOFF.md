# SRT-1 Forge Auditor Handoff

Updated from the local SRT-1 worktree on 2026-11-10. This is an evidence map, not an audit conclusion. The builder must not mark these categories checked.

## Current release truth

- Forge project: strict; full nine-category audit required.
- Current specification reference: `3c493d53a48e`; owner acknowledgment `A7` is recorded and its signature verifies.
- Mutation result: 6/6 deliberate governance bugs killed; 0 survived; 0 invalid.
- Deployment preflight: `READY`, with Stripe billing disabled (fail-closed to Core) and external Seed Signature authority unconfigured.
- Signature verification: `OK` using the recovered owner key from its Windows user-bound vault; the key was not exposed to the builder or repository.
- C1, C4, C11, and C12 rebinds are owner-acknowledged. C1-C13 report passed.
- The full regression suite passes: 289 tests on the latest builder run.
- Controlled owner-key recovery retired fingerprint `5671ab5b2da5e705`, registered `22070104a3793752`, preserved the event chain, and explicitly recorded broken cryptographic continuity as trust epoch 1. No prior acknowledgments existed to migrate.
- Forge doctor passes. The only doctor warning is that no independent auditor key is registered.
- Forge gate and release status remain **NOT DONE** solely until the required independent audit is executed and recorded (and any auditor findings are resolved).

## Required role separation

The independent auditor must use an auditor identity and must not rely on builder assertions. The owner alone acknowledges specification and rebind decisions. Neither role should expose its key to the builder, browser, repository, logs, or ordinary API payloads.

## Reproduction commands

```powershell
python -m unittest discover -s tests
python .forge\forge.py verify -p . --timeout 180
python .forge\forge.py signatures -p .
python .forge\forge.py gate -p . --strict --timeout 180
python scripts\deployment_preflight.py
python .forge\forge.py mutate --mutations scripts\forge-mutations.json --by independent-auditor --timeout 180 -p .
python -m unittest tests.test_forge_owner_recovery
```

On Windows, the installed mutation runner currently tries to copy generated `.pytest_cache` and `dist` artifacts. The completed builder run used an external, byte-compatible Forge maintenance copy that excluded generated cache/build directories and decoded subprocess output as UTF-8. The repository's pinned `.forge/forge.py` was not modified for that run. An auditor should either reproduce with that reviewed maintenance fix or first land the fix through Forge's own update/acknowledgment path.

## Nine-category evidence map

### 1. Functional correctness

Evidence candidates:

- `tests/test_project_foundry.py`
- `tests/test_project_foundry_api.py`
- `tests/test_project_foundry_brief.py`
- `tests/test_project_foundry_governance.py`
- `tests/test_project_governance_review.py`
- `tests/test_project_capability_editor.py`
- `tests/test_forge_project_activation.py`
- `tests/test_forge_agent_enforcement.py`
- `tests/test_forge_governance_visibility.py`

Auditor must verify the complete user path: create project, review/edit capabilities, sign activation from a one-shot owner runtime, launch Repository Understanding, create bounded work, dispatch, return proposals, verify, and accept only after a current proof gate.

### 2. Interface and integration boundaries

Evidence candidates:

- `tests/test_assistant_adapter_surfaces.py`
- `tests/test_execution_bridge_core.py`
- `tests/test_custody_integration.py`
- `tests/test_mcp_usability.py`
- `tests/test_stripe_webhook_runtime.py`
- `tests/test_owner_signing_session.py`

Unresolved external evidence: real Custody adapter interoperability, real Stripe test-account webhook flow, fresh-session assistant hooks, Slack production signing, and future WhatsApp/Twitch adapters.

### 3. Error handling and failure modes

Evidence candidates:

- Fail-closed project creation cleanup in `srt1_platform/project_foundry.py`.
- Fail-closed activation cleanup in `srt1_platform/forge_activation.py`.
- Rejection of browser/API owner secrets.
- WorkCell cancellation, pause, stop, validation, and completion refusal tests in `tests/test_workcell_runtime.py`.

Auditor must inject interrupted writes, malformed JSON, missing Git, subprocess timeout, stale Forge state, corrupt Forge log, unavailable provider, runtime restart during activation, and partial filesystem permissions.

### 4. Data integrity

Evidence candidates:

- Atomic governance draft replacement.
- Forge hash-chained state/log integrity and signed acknowledgments.
- `tests/test_forge_owner_recovery.py` proves recovery preserves evidence and the chain, refuses fingerprint mismatch without mutation, retires the old key, and records an explicit trust-epoch break.
- `tests/test_delta_audit_persistence.py`
- `tests/test_seed_queue_compatibility.py`
- `tests/test_task_response_identity.py`

Auditor must independently recompute Forge integrity, verify no Seed identity changes during capability edits, and prove recovery from interrupted state writes.

### 5. Security and permission boundaries

Evidence candidates:

- `tests/test_forge_project_activation.py`
- `tests/test_forge_agent_enforcement.py`
- `tests/test_owner_signing_session.py`
- `tests/test_authority_client.py`
- `tests/test_workcell_boundary.py`
- Six governance mutations killed.

Required checks: secret scanning, dependency review, HTTP authentication/CSRF/origin behavior, path traversal, symlink/reparse-point escape, subprocess argument safety, malicious Forge draft content, privilege separation, and confirmation that owner/auditor keys never persist.

### 6. Performance and resource behavior

Existing live evidence: the latest SRT-1 run indexed approximately 245 files, 7,623 symbols, and 1,317 call chains. This is observational, not a benchmark.

No formal performance audit exists. Auditor must measure cold start, incremental indexing, memory, CPU, file-watcher churn, concurrent WorkCells, large repository behavior, mutation duration, and timeout/cancellation resource cleanup.

### 7. Structural and architectural conformance

Evidence candidates:

- `docs/SRT1_REFOUNDATION_ARCHITECTURE.md`
- `docs/SRT1_PRESERVATION_FIRST_REDESIGN.md`
- `tests/test_runtime_context_ownership.py`
- `tests/test_dashboard_workspace_architecture.py`
- `tests/test_repository_activation.py`

Auditor must confirm Forge governs rather than replaces SRT-1 monitoring; SRT-1 retains chronological context, WorkCell boundaries, and repository intelligence; Custody remains a replaceable provider boundary; private SCIA/Seed Signature authority is not recreated in Core.

### 8. Regression coverage

Evidence:

- Full unittest discovery currently passes after the latest implementation.
- Forge C1 binds the existing suite.
- Mutation record: 6/6 governance mutations killed.

Limit: mutation coverage is targeted at the new governance boundary, not the entire SRT-1 codebase. Auditor should sample additional high-risk billing, authentication, file-write, and provider mutations.

### 9. Deployment readiness

Evidence candidates:

- `Dockerfile`
- `render.yaml`
- `.dockerignore`
- `.env.production.example`
- `docs/DEPLOYMENT.md`
- `scripts/deployment_preflight.py`
- `tests/test_deployment_readiness.py`
- `tests/test_stripe_billing_readiness.py`

Current preflight says READY only for configured local/Core behavior. Paid billing is disabled without Stripe configuration; external Seed Signature authority is unconfigured. Auditor must perform a clean-machine install, container build/run, persistent-volume test, restart/recovery test, TLS/proxy/origin test, real Stripe test-mode flow, backup/restore, logging/retention review, and rollback exercise.

## Owner actions before an auditor can evaluate the current specification

Complete. The owner acknowledged all current rebinds and specification `3c493d53a48e`. The auditor must verify those signatures independently and must stop if the specification reference changes.

## Honest stopping point

Engineering evidence is substantially stronger, but the project is not audited and not release-cleared. The next legitimate milestone is an independent auditor registering an auditor key, executing the nine categories, recording evidence and findings, and rerunning the strict gate.
