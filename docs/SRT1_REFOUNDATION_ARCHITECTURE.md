# SRT-1 Refoundation Architecture

**Status:** Partially superseded directional architecture
**Authorized:** 2026-11-07
**Constitutional authority:** `SRT1_CONSTITUTION.md` remains the Authority Baseline
**Implementation status:** Not implemented; capabilities require Forge evidence

> **Founder correction — 2026-11-08:** The direction to rebuild SRT-1 as a
> replacement product and reduce its primary navigation is superseded by
> `SRT1_PRESERVATION_FIRST_REDESIGN.md`. The original SRT-1 implementation is
> canonical. Its capabilities and vocabulary must be preserved while its
> existing experience is reorganized. The separate `srt1-rebuild` work is not a
> source or migration target. The Forge and Custody ownership boundaries in
> this document remain directional authority where they do not conflict with
> that correction.

## 1. Objective

Rebuild SRT-1 as one coherent mission operating system rather than extending
the current crowded UI and backend. Preserve proven implementations through a
governed harvest, reconstruct weak seams behind explicit contracts, and give a
non-technical creator a calm experience without hiding expert evidence.

This is a refoundation, not a blind rewrite and not a visual reskin.

## 2. Governing constraints

The refoundation must preserve these constitutional boundaries:

- the human remains the sovereign sponsor and final interpreter;
- SRT-1 may observe, explain, scope, prepare, verify, and record;
- source mutation requires explicit sponsorship and a bounded WorkCell path;
- no subsystem may autonomously merge, self-heal, remediate, or redefine truth;
- interpretive continuity metrics remain signals rather than commands;
- private signing authority, private keys, SCIA memory/security implementation,
  SION internals, and private audit implementation remain outside public Core;
- unavailable authority or verification fails closed and is reported honestly.

## 3. Governing lifecycle

```text
Mission
  -> Seed
  -> WorkCell
  -> Authorized executor
  -> Proposed change or result
  -> Forge evidence
  -> Human review
  -> Accept, return, or hold
  -> Signed continuity record
```

Every transition has an owning contract, evidence requirement, failure state,
and human-visible result. No interface or subsystem may skip a transition.

## 4. Product surfaces

### Creator Workspace

The default experience answers:

1. What is happening?
2. What needs my decision?
3. Is the mission protected?

Its primary navigation is limited to:

- Home
- Projects
- Work
- Review
- People & Access

Internal architecture is progressively disclosed only when it helps the user
understand evidence, risk, authority, or a pending decision.

### Control Room

The expert experience exposes:

- WorkCell lifecycle and execution traces;
- Forge capabilities, evidence, holds, mutations, and gates;
- assistant and provider coordination;
- Custody doors and repository access state;
- integration and runtime health;
- trust and signature metadata;
- audit projections and failure evidence.

The Control Room prepares and observes bounded actions. It does not own merge,
remediation, sponsorship, or final acceptance authority.

## 5. Authority ownership

| Component | Owns | Must not own |
| --- | --- | --- |
| SION | User-facing mission bookend and authorized execution | Governance truth, memory truth, or completion truth |
| SeedFlow | Mandatory cognition | Repository credentials or final acceptance |
| SRT-1 WorkCell | Objective, scope, executor, lifecycle, proposal, and verification state | External credential custody |
| Forge | Capability evidence, source provenance, holds, audit state, and completion gate | Mission ownership or mutation authority |
| Custody Core | External contributor access, credentials, gateway, expiry, and custody evidence | Work correctness or completion |
| Seed Signature | Creator authorization, attribution, and signed checkpoints | Execution or repository mutation |
| Human owner | Sponsorship, interpretation, acceptance, and authority changes | Nothing delegated implicitly |

## 6. Backend form

Begin with a modular monolith for the ordinary SRT-1 domains. Enforce code,
contract, and data ownership boundaries before introducing distributed-service
complexity.

```text
Experience API
  |- Identity and Organization
  |- Mission and Project
  |- Seed and WorkCell
  |- Executor Coordination
  |- Forge Evidence
  |- Review and ChangeProposal
  |- Trust and Signature Metadata
  |- Notifications
  `- Unified Activity Projection
```

Custody remains independently deployable because it holds GitHub App authority,
gateway credentials, repository mirrors, agreement records, and time-bounded
external access. Separate deployment must not create a separate user journey.

## 7. Forge placement

Forge is an integrated SRT-1 proof subsystem, not a competing product flow.

Each WorkCell may carry Forge state beneath SRT-1-owned runtime storage. Forge
owns capability/test binding, red-first evidence, source/license provenance,
holds, blocked-attempt evidence, mutations, audit state, and gate reporting.

SRT-1 must not present work as complete when the current required Forge gate
does not permit that claim. Creator Workspace presents evidence in plain
language; Control Room exposes the underlying record.

Forge installation must not rewrite repository-owned standing instructions
during normal SRT-1 operation.

## 8. Custody placement

Custody Core remains a separately inspectable and independently deployable
open-source security boundary. SRT-1 Enterprise integrates it as the external
contributor access path.

An SRT-1-created Custody authorization must bind:

- project, Seed, and WorkCell identity;
- repository and base commit;
- allowed and prohibited paths;
- door branch prefix;
- executor identity and rights;
- expiration;
- Forge specification hash;
- acceptance-criteria hash;
- creator authorization checkpoint.

Custody must reject pushed changes outside the authorized WorkCell paths before
forwarding them upstream. Custody controls access; Forge proves requirements;
SRT-1 prepares the ChangeProposal; the human decides.

## 9. Evidence and signatures

Authoritative records remain separate and cross-link immutable checkpoint
hashes:

- SRT-1 records WorkCell continuity and human decisions;
- Forge records build and proof evidence;
- Custody records access and repository custody events;
- Seed Signature records creator authorization and attribution.

Developer agreement consent, creator authorization, Forge specification
approval, and Seed Signature attribution have distinct meanings. They must not
be collapsed into one generic `signed` state.

## 10. Edition direction

Baseline safety is not a paid restriction.

- **Free:** one project, local understanding and WorkCells, baseline Forge
  enforcement, assistant handoff/review, local health, PWA review, and public
  trust metadata.
- **Pro:** multiple projects, advanced coordination, expanded integrations,
  richer evidence automation, and individual collaborator workflows.
- **Enterprise:** Custody-governed external contributors, teams and roles,
  organizational policy, multiple approvals, SSO/SCIM, retention, audit export,
  customer-owned storage, and managed/private deployment.

The final capability matrix requires a separate founder-approved entitlement
contract and server-side enforcement tests.

## 11. Migration discipline

Every existing capability receives one disposition:

- preserve unchanged;
- extract and harden;
- reconstruct behind a new contract;
- replace;
- quarantine pending evidence;
- retire with approved lineage and disposition authority.

No implementation is removed because a replacement looks cleaner. Retirement
requires observed behavior, migration evidence, rollback behavior, and founder
authority. Existing uncommitted work remains owner property and must be
preserved.

## 12. Required build order

1. Freeze and publish authority boundaries.
2. Inventory existing capabilities and evidence.
3. Approve the Creator Workspace and Control Room experience contract.
4. Establish backend domain contracts and persistence ownership.
5. Prove one complete vertical WorkCell journey.
6. Integrate Forge evidence and completion gating.
7. Integrate Custody path-scoped Enterprise access.
8. Enforce edition entitlements.
9. Compare old and new behavior.
10. Complete independent audit, deployment proof, and approved migration.

## 13. Completion rule

This document authorizes direction, not completion claims. A capability is not
working merely because code exists. It must carry the evidence required by its
Forge capability, relevant live-path verification, boundary checks, and human
acceptance.
