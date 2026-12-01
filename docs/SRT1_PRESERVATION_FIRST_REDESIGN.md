# SRT-1 Preservation-First Redesign Boundary

**Status:** Founder-authorized execution boundary
**Authorized:** 2026-11-08
**Supersedes:** Any direction to replace the original SRT-1 product, reduce its
capability set, or use the separate `srt1-rebuild` implementation
**Canonical implementation:** This repository and its existing local working tree

## Objective

Complete the original SRT-1 platform. Preserve its working capabilities and
operating vocabulary, integrate Forge and Custody beneath the SRT-1 lifecycle,
and reorganize the existing user experience so a non-technical owner can
understand and operate it without losing expert evidence.

This is not authorization to build another SRT-1, harvest code from the rejected
rebuild, or replace the original application shell with generic SaaS pages.

## Ownership

- `srt1_platform/pwa/` owns the existing consumer workspace and Control Room.
- `srt1_platform/` owns WorkCells, assistant coordination, verification, and the
  human decision lifecycle.
- Forge governs every participating agent's capability evidence, tests, holds,
  audit state, and completion claim.
- Custody Core governs external repository access, contributor doors,
  credentials, agreements, expiry, and custody evidence.
- SRT-1 remains the single user journey and continuity authority.

## Required product coverage

The redesign must preserve visible access to:

1. Workspace / Playground;
2. Overview;
3. Work and WorkCells;
4. Reviews and verification;
5. Intelligence and chronological repository understanding;
6. Integrations, assistant providers, MCP, mobile, and Seed Signature status;
7. Constellation;
8. Observatory;
9. Settings, entitlement, billing, and deployment state.

Forge and Custody are underlying protection layers. Their evidence must be
visible where it affects work, review, access, or a decision; they must not
become competing top-level products.

## Experience rule

Every primary surface answers, in this order:

1. What is happening?
2. What needs the owner's attention?
3. What can the owner do next?
4. What evidence supports that state?

Technical records remain available through named details and expert surfaces.
They do not dominate the default view, and they are never discarded merely to
make a page appear simpler.

## Allowed files for the first slice

- `srt1_platform/pwa/dashboard.html`
- `tests/test_dashboard_workspace_architecture.py`
- this execution-boundary document
- `docs/SRT1_REFOUNDATION_ARCHITECTURE.md` only to record supersession

## Prohibited actions

- No use of `srt1-rebuild` code, designs, contracts, or architecture.
- No removal or retirement of existing capability.
- No backend ownership changes.
- No private Enterprise implementation copied into public Core.
- No claim that Custody is operationally integrated without a live adapter,
  contract tests, and an observable end-to-end authorization path.
- No claim that Forge is fully integrated merely because its completion gate
  passes.

## First-slice acceptance evidence

- The sidebar visibly preserves the complete original operating model.
- Navigation is grouped by user purpose instead of presented as an undifferentiated list.
- Overview visually explains the distinct roles of SRT-1, Forge, and Custody.
- The page honestly distinguishes local work from Enterprise external access.
- Existing dashboard architecture tests and the full repository test suite pass.

## Rollback and escalation

The first slice is limited to HTML/CSS structure and tests. It does not change
runtime data or backend behavior. It can be rolled back as one bounded change.
Any requested capability removal, authority transfer, or conflict with the
Constitution returns to the founder for a specific decision.
