# Report — SRT-1 Core

Generated 2026-12-05T14:25:06Z. Builder: Codex. Idea: Creator-controlled software creation, repository intelligence, governed assistant execution, verification, custody integration, attribution, and release from any authorized surface.

**Status: GATE PASSED** — with: audit findings: 5 medium, 4 low; signatures not verified in this run (CI verifies them); test strength: 6/6 mutations killed

## Verified (FORGE ran the bound test and it passed)
- C1: The existing test suite keeps passing (regression guard for behaviour that already exists)  — test `tests/test_platform_canonical_manifest.py`, last run 2026-12-05T14:24:41Z
- C2: When a creator starts a new project, SRT-1 creates and registers a local Git repository through a repository-provider boundary.  — test `tests/test_project_foundry.py`, last run 2026-12-05T14:24:41Z
- C3: When an authorized client requests project creation, the SRT-1 API returns the newly registered repository.  — test `tests/test_project_foundry_api.py`, last run 2026-12-05T14:24:42Z
- C4: When a creator opens Project Intake, the Experience offers a dedicated new-project form and submits it to the Project Foundry API.  — test `tests/test_project_foundry_experience.py`, last run 2026-12-05T14:24:43Z
- C5: When SRT-1 creates a project, it preserves the founder's initial project brief inside the governed workspace.  — test `tests/test_project_foundry_brief.py`, last run 2026-12-05T14:24:43Z
- C6: When a founder creates a project from an idea, SRT-1 plants the first canonical Seed and prepares a draft Forge specification without claiming owner approval.  — test `tests/test_project_foundry_governance.py`, last run 2026-12-05T14:24:44Z
- C7: A founder can review a new project's brief, first Seed, and draft Forge specification before launching work.  — test `tests/test_project_governance_review.py`, last run 2026-12-05T14:24:45Z
- C8: A founder can activate a reviewed Forge draft through a local owner-key boundary without transmitting the key over HTTP.  — test `tests/test_forge_project_activation.py`, last run 2026-12-05T14:24:48Z
- C9: An owner can start a one-shot local signing session without putting the Forge key in a command, browser, or project file.  — test `tests/test_owner_signing_session.py`, last run 2026-12-05T14:24:48Z
- C10: Before activation, a founder can add, revise, remove, and require capabilities in the Forge draft.  — test `tests/test_project_capability_editor.py`, last run 2026-12-05T14:24:49Z
- C11: Every assistant dispatch requires current owner-approved Forge authority; completion additionally requires a passing proof gate.  — test `tests/test_forge_agent_enforcement.py`, last run 2026-12-05T14:24:53Z
- C12: Users can see Forge specification, dispatch, hold, and proof-gate state wherever governed work is reviewed.  — test `tests/test_forge_governance_visibility.py`, last run 2026-12-05T14:24:53Z
- C13: A founder-authorized owner-key recovery preserves Forge evidence and the tamper-evident log, retires the lost key, and records an explicit cryptographic trust-epoch break before future decisions.  — test `tests/test_forge_owner_recovery.py`, last run 2026-12-05T14:24:55Z
- C14: Legacy middleware rejects unauthorized mutation, hostile origins, and static path escape.  — test `tests/test_middleware_security.py`, last run 2026-12-05T14:24:57Z
- C15: Authorized middleware task creation returns the planted Seed identity.  — test `tests/test_middleware_task_creation.py`, last run 2026-12-05T14:24:58Z
- C16: SRT-1 requests scoped Custody v2 work sessions through machine authentication while preserving creator approval.  — test `tests/test_custody_v2_contract.py`, last run 2026-12-05T14:24:59Z
- C17: The original WorkCell dashboard reads the selected session's current decision from Custody using scoped machine authentication, preserves it across reloads by rechecking Custody, distinguishes approved, denied, expired and revoked decisions, and reports unavailable or mismatched responses without granting access.  — test `tests/test_custody_decision.py`, last run 2026-12-05T14:24:59Z
- C18: A creator can open and end a selected WorkCell's approved read-only Custody workspace from the original Playground.  — test `tests/test_playground_custody.py`, last run 2026-12-05T14:25:00Z
- C19: WorkCells automatically retain and verify Seed Signature attribution for accepted Custody commits and display recoverable signing, storage, or submission failures.  — test `tests/test_custody_attribution.py, tests/test_custody_attribution_bridge.py`, last run 2026-12-05T14:25:01Z
- C20: A local WorkCell handoff preserves bounded execution evidence in WorkCell continuity.  — test `tests/test_native_execution_handoff.py, tests/test_native_execution_runtime.py`, last run 2026-12-05T14:25:02Z
- C21: Folder intake opens only the selected repository after matching indexed evidence.  — test `tests/test_project_intake_runtime.cjs`, last run 2026-12-05T14:25:02Z
- C22: Execution reports cannot accept a Seed without governed WorkCell approval.  — test `tests/test_task_response_identity.py`, last run 2026-12-05T14:25:05Z

## Not verified
- none

## Blocked (not built)
- none

## Known gaps (in scope or implied by the idea, not built, not blocked)
- none declared

## Open holds (need an owner decision)
- none

## Sources and licenses
- no third-party code

## Test strength (mutation check)
- 6/6 deliberate bugs caught by the tests (2026-11-10T07:16:00Z, run by Codex).

## Audit: COMPLETE (9/9)
- Functional correctness: checked by independent-forge-auditor — Core governed creation and shipped middleware authorized task creation pass; no browser-driven end-to-end human session was executed.
- Interface & integration boundaries: checked by independent-forge-auditor — Local boundaries pass; live Custody, Stripe, Slack and fresh-session hook interoperability remain unverified.
- Error handling & failure modes: checked by independent-forge-auditor — Covered fail-closed paths pass, but the full requested OS fault-injection matrix was not executed.
- Data integrity: checked by independent-forge-auditor — Atomic persistence, identity continuity and owner-key recovery evidence pass; power-loss simulation was not performed.
- Security & permission boundaries: checked by independent-forge-auditor — Previously reproduced middleware CORS, authentication and traversal vulnerabilities are remediated; residual security evidence limitations are non-blocking.
- Performance & resource behavior: checked by independent-forge-auditor — No formal cold-start, memory, concurrency, large-repository or cancellation resource benchmark exists.
- Structural / architectural conformance: checked by independent-forge-auditor — Tested architecture preserves SRT-1 context ownership, complete operating model and replaceable provider boundaries.
- Regression coverage: checked by independent-forge-auditor — Full regression passes, but the independent mutation rerun aborts on Windows encoding after killing only the first mutation.
- Deployment readiness: checked by independent-forge-auditor — Core preflight is ready; clean-machine, container, backup/restore, proxy/TLS, rollback and real Stripe exercises remain outstanding.

## Open problems
- ~ C1: retrofit capability — the tests were written after the code, so test-first is not demonstrated; its strength rests on the mutation check
- ~ C1: test was rebound 5x — the definition of done changed; owner should see why
- ~ C2: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C4: statement may hold more than one promise (21 words (aim for 20 or fewer); joins several behaviours) — split it so each has one test
- ~ C4: test was rebound 1x — the definition of done changed; owner should see why
- ~ C6: statement may hold more than one promise (25 words (aim for 20 or fewer); joins several behaviours) — split it so each has one test
- ~ C7: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C9: statement may hold more than one promise (21 words (aim for 20 or fewer)) — split it so each has one test
- ~ C10: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C11: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C11: test was rebound 1x — the definition of done changed; owner should see why
- ~ C12: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C12: test was rebound 1x — the definition of done changed; owner should see why
- ~ C13: statement may hold more than one promise (25 words (aim for 20 or fewer); joins several behaviours) — split it so each has one test
- ~ C13: retrofit capability — the tests were written after the code, so test-first is not demonstrated; its strength rests on the mutation check
- ~ C14: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C14: retrofit capability — the tests were written after the code, so test-first is not demonstrated; its strength rests on the mutation check
- ~ C14: test was rebound 2x — the definition of done changed; owner should see why
- ~ C15: retrofit capability — the tests were written after the code, so test-first is not demonstrated; its strength rests on the mutation check
- ~ C17: statement may hold more than one promise (39 words (aim for 20 or fewer); joins several behaviours) — split it so each has one test
- ~ C17: passed on its first ever run — never seen failing, so test-first is unproven (confirm the test is not vacuous)
- ~ C17: test was rebound 1x — the definition of done changed; owner should see why
- ~ C18: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C19: statement may hold more than one promise (joins several behaviours) — split it so each has one test
- ~ C19: test was rebound 1x — the definition of done changed; owner should see why
- ~ C20: passed on its first ever run — never seen failing, so test-first is unproven (confirm the test is not vacuous)
- ~ C20: test was rebound 2x — the definition of done changed; owner should see why
- ~ 40 signature(s) present but not verified in this environment (no key here); `forge signatures` with the keys verifies them

## Limits
- Passing tests confirm the tests were satisfied, not that every requirement is met.
- A partial audit is not an audit. Silence on a category means it was not checked.
