# SRT-1 Product Truth and Completion Build Plan

**Prepared:** 2026-12-01  
**Repository:** `SeedClassIntelligence/SRT1-CORE`  
**Canonical source root:** `C:\Users\SEEDN\Downloads\SRT1 CODING`  
**Current package version:** `2.4.0`  
**Purpose:** Establish one evidence-backed description of SRT-1, identify the gap between the current platform and its promise, and define the shortest governed build path to product completion.

This document is a planning and audit artifact. It does not replace the Constitution, architectural decisions, current-state record, Forge specification, source code, or tests. Current capability claims must remain traceable to implementation and evidence.

## 1. Status Language

Every capability in this document uses one of four labels.

| Status | Meaning |
| --- | --- |
| **Verified** | Current source and automated evidence demonstrate the stated bounded behavior. |
| **Partial** | A real implementation exists, but the complete product outcome or operating environment is not proven. |
| **Planned** | The capability is required by the product promise but is not implemented as a complete runtime. |
| **External** | SRT-1 contains a governed integration boundary, while the authoritative implementation or live service remains outside public Core. |

Passing tests prove their tested contracts. They do not prove every live environment, provider, user journey, or founder-intended outcome.

## 2. Product Definition

SRT-1 is a conversation-first project operating system for carrying software work from founder intent through understanding, execution, verification, review, and durable completion.

SRT-1 is not only a chat interface, code generator, repository scanner, dashboard, project manager, or execution agent. It coordinates those functions around one persistent project model.

The owner-facing promise is:

> Bring the idea once. SRT-1 keeps the assistant on task and carries the work to completion.

That promise requires SRT-1 to:

1. understand what the owner intends;
2. map the repository and preserve that understanding;
3. detect what changed without forcing every agent to rediscover unchanged code;
4. identify complete product behavior loops, not only files and functions;
5. divide work into bounded WorkCells and FileCells;
6. give each assistant only the relevant, current context;
7. govern execution, access, verification, and review;
8. prove user-visible outcomes instead of equating code changes with completion;
9. preserve accepted evidence for the next session;
10. resume the mission without requiring the owner to repeat the project history.

## 3. The Persistent Understanding Principle

SRT-1 must separate repository validation from agent rediscovery.

The system may rescan metadata, compare hashes, inspect changed files, and rebuild affected graph segments. The assistant should not repeatedly read the entire repository, reconstruct its architecture, rediscover the same dependencies, or spend model context on unchanged code.

The target operating cycle is:

```text
Initial repository understanding
  -> persistent manifest, symbols, dependencies, contracts, decisions, and loop graph
  -> file and environment change detection
  -> refresh only affected intelligence
  -> derive the active WorkCell and FileCell context
  -> inject only current, relevant evidence
  -> retain accepted results for future recall
```

The correct product claim is:

> SRT-1 maps the project, preserves that understanding, validates what changed, and supplies bounded context without making each agent cognitively rediscover the repository.

The incorrect claim is that SRT-1 never reads repository files again. Freshness and integrity require deterministic validation.

## 4. Intended Owner Capabilities

The owner should operate SRT-1 through intentions.

| Intention | Representative requests |
| --- | --- |
| Create | Create a project, architecture, roadmap, database, application, documentation, or new idea. |
| Connect | Open a folder, clone GitHub, use the current workspace, or connect an approved external service. |
| Understand | Explain the project, architecture, file, function, dependencies, defects, changes, or unfinished work. |
| Plan | Break work into tasks, prioritize it, create milestones, create WorkCells, or combine ideas. |
| Execute | Continue, implement, fix, refactor, test, document, clean, or complete bounded work. |
| Observe | Explain current activity, progress, blockers, assistants, reviews, and completed work. |
| Review | Show changes, compare states, explain decisions, inspect tests, approve, reject, or return work. |
| Inspect | Open Control Room, WorkCells, verification, manifests, repository intelligence, logs, or Constellation. |
| Collaborate | Assign or switch assistants, request another review, share approved context, or resume later. |
| Learn | Preserve lessons, identify recurring failures, derive patterns, or create reusable knowledge. |
| Manage | Pause, resume, archive, duplicate, rename, delete, move, merge, or reopen governed work. |
| Search | Find conversations, code, Seeds, decisions, documentation, reviews, or prior evidence. |

Backend concepts may support these intentions. They must not become permanent frontend clutter.

## 5. Complete Operating Model

```text
Owner conversation
  -> Mission and Seed continuity
  -> persistent repository and product-loop understanding
  -> Forge capability and proof authority
  -> WorkCell objective boundary
  -> FileCell repository boundary
  -> Custody access decision when external repository custody is required
  -> native or provider execution
  -> ChangeProposal and write-scope validation
  -> closed-loop verification
  -> owner review
  -> accepted continuity and recall state
  -> next session resumes from verified evidence
```

### Authority responsibilities

| Authority | Responsibility |
| --- | --- |
| SRT-1 | Owner intent, project state, repository understanding, continuity, WorkCells, verification, conversation, and completion narrative. |
| Forge | Founder-approved capability specification, tests, holds, audit evidence, and proof-gate enforcement. |
| Custody | Scoped repository access, creator approval, contributor sessions, evidence, attribution, and promotion boundaries. |
| Seed Signature | External/private attribution authority and detached signing ceremony. Private keys never enter public Core. |
| Native execution runtime | Bounded inspection, editing, commands, tests, patches, and structured execution evidence. |
| Owner | Mission authority, capability approval, access decisions, review decisions, and final acceptance. |

## 6. Current Capability Truth

### 6.1 Canonical packaging and source boundary — Verified

SRT-1 has one canonical repository, a package manifest, a declared source boundary, CLI entry points, and a versioned wheel/sdist process.

Evidence:

- `srt1_platform/SRT1_PLATFORM_CANONICAL.json`
- `pyproject.toml`
- `tests/test_platform_canonical_manifest.py`
- `BUILD.md`

Remaining work:

- repeat clean-machine installation on every release candidate;
- inspect built artifacts for excluded private/runtime paths;
- automate package and boundary checks in CI.

### 6.2 Project creation and repository activation — Verified

SRT-1 can create a local project, preserve its brief, plant an initial Seed, draft a Forge specification, register local repositories, clone supported GitHub repositories, activate an existing repository, and launch a project runtime.

Evidence:

- `srt1_platform/project_foundry.py`
- `srt1_platform/repository_activation.py`
- `tests/test_project_foundry*.py`
- `tests/test_repository_activation.py`
- Forge capabilities C2-C10

Remaining work:

- prove the complete first-run flow on clean Windows, macOS, and Linux environments;
- improve recovery when cloning, indexing, runtime launch, or activation is interrupted.

### 6.3 Repository understanding — Verified foundation, Partial product promise

SRT-1 scans files, computes hashes, parses supported languages, extracts symbols, maps dependencies and call chains, detects duplicate fingerprints, creates a deterministic manifest, generates a project synopsis, and derives routing intelligence.

Evidence:

- `srt1_code_indexer/indexer.py`
- `srt1_code_indexer/engine.py`
- `srt1_platform/auto_injector.py`
- `tests/test_repo_understanding_indexer.py`
- `tests/test_engine_core_orchestration.py`

Current limitation:

- the deterministic map persists, and semantic synopsis work is hash-cached;
- startup and refresh paths still need a formally proven incremental-index contract;
- SRT-1 does not yet guarantee that only changed files and affected graph segments are reparsed in every runtime path;
- repository structure is mapped more completely than product behavior loops.

Completion requirement:

- unchanged repositories must reuse verified intelligence;
- changed repositories must refresh only affected intelligence where safe;
- stale or degraded state must be visible and must block unsupported certainty;
- agents must receive bounded context instead of whole-repository rereads by default.

### 6.4 FileCells and context isolation — Verified foundation

SRT-1 represents file-level intelligence and derives least-privilege read, write, and forbidden-path boundaries for bounded work.

Evidence:

- `srt1_platform/filecell.py`
- `srt1_platform/manifest_deriver.py`
- `srt1-skills/filecell-manifest-derivation/SKILL.md`
- `tests/test_workcell_boundary.py`
- `tests/test_workcell_runtime.py`

Remaining work:

- prove symlink, reparse-point, case-normalization, and platform-specific escape handling under the native execution runtime;
- refresh affected FileCells after accepted changes without discarding unchanged intelligence.

### 6.5 Seeds, continuity, recall, and reinjection — Partial

SRT-1 preserves queue Seed identity, WorkCell state, conversation history, activity events, RecallPacket-shaped evidence, manifest recall candidates, and assistant reinjection surfaces.

Evidence:

- `srt1_platform/seed_queue.py`
- `srt1_platform/recall_packet.py`
- `srt1_platform/workcell.py`
- `srt1_pro/context_bundler.py`
- `srt1_platform/mcp_server.py`
- `tests/test_seed_queue_compatibility.py`
- `tests/test_task_response_identity.py`
- `tests/test_mcp_usability.py`

Current limitation:

- long-term approved-summary governance is not yet a complete public runtime;
- stale historical evidence can be classified, but every assistant path does not yet prove targeted recall and exclusion of stale context;
- accepted product-loop evidence does not yet exist as a first-class recall object.

### 6.6 WorkCells and bounded execution lifecycle — Verified foundation

SRT-1 can infer and activate WorkCells, generate execution packages, persist runtime state, record conversation and activity, control execution states, validate writes, record verification, and preserve review decisions.

Evidence:

- `srt1_platform/workcell.py`
- `tests/test_workcell_runtime.py`
- `tests/test_workcell_boundary.py`

Remaining work:

- make a complete product loop, rather than a file-oriented task, the default WorkCell completion unit;
- require user-visible outcome evidence before final completion when the mission is behavioral.

### 6.7 Workspace / Playground — Partial

The Workspace / Playground is the public, local, source-available collaboration surface where an owner can connect a project, discuss it, plant bounded work, communicate with configured assistants, inspect WorkCells, review proposals, run verification, and request Custody actions.

The Playground is intended to help complete real projects. It is not a mock chat and must not become a second authority system.

Evidence:

- `srt1_platform/pwa/experience.html`
- `srt1_platform/pwa/dashboard.html`
- `tests/test_standard_experience_guidance.py`
- `tests/test_dashboard_workspace_architecture.py`
- `tests/test_playground_custody.py`

Current limitation:

- several interactions remain local intent routing or provider handoff rather than a complete native execution loop;
- browser-level end-to-end evidence is incomplete;
- the Playground cannot yet prove that a founder-intended product loop is closed;
- the current repository license is Business Source License 1.1. The source is available, but the project must not make an inaccurate OSI open-source licensing claim.

Completion requirement:

- the owner can connect a project, ask a natural-language question, start bounded execution, observe progress, review evidence, and resume later from the same conversation;
- execution results must appear within the conversation;
- technical machinery must remain inspectable through Control Room;
- every visible control must have a working product purpose and backend contract.

### 6.8 Assistant and model providers — Partial

SRT-1 has file-handoff, Codex-labeled handoff, custom HTTP, OpenAI-compatible, Anthropic, and Gemini adapter boundaries. MCP and context files provide additional assistant surfaces.

Evidence:

- `srt1_platform/assistant_adapters.py`
- `srt1_platform/mcp_server.py`
- `tests/test_assistant_adapter_surfaces.py`
- `tests/test_execution_bridge_core.py`

Current limitation:

- provider handoff is not the same as an embedded SRT-1 execution runtime;
- live provider interoperability and failure recovery are not comprehensively proven;
- model responses do not by themselves prove repository mutation or product completion.

### 6.9 Native execution runtime — Phase 1 and Phase 2 Verified, later phases Planned

SRT-1 defines a native execution contract and can create a local, bounded WorkCell handoff containing scope, acceptance criteria, verification requirements, forbidden paths, result templates, and continuity events.

Evidence:

- `SRT1_NATIVE_EXECUTION_RUNTIME.md`
- `srt1_platform/native_execution_runtime.py`
- `tests/test_native_execution_runtime.py`
- `tests/test_native_execution_handoff.py`
- Forge capability C20

Current limitation:

- SRT-1 does not yet launch and supervise the local coding process;
- Phase 3 subprocess execution is not implemented;
- Phase 4 embedded execution with open-weight or OpenAI-compatible models is not implemented;
- Phase 5 conversation-first execution presentation is incomplete.

### 6.10 Change proposals and verification — Verified foundation, Partial completion proof

SRT-1 can create structured ChangeProposals, validate scope, review or reject them, apply approved changes, capture snapshots, identify scope violations, and record verification evidence.

Evidence:

- `srt1_platform/change_proposal.py`
- `srt1_platform/verification.py`
- `srt1-skills/post-execution-verification/SKILL.md`
- `tests/test_workcell_runtime.py`
- `tests/test_execution_bridge_core.py`

Current limitation:

- verification is strongest at files, diffs, commands, and tests;
- it does not yet model every product trigger, persistence edge, downstream effect, and user-visible result;
- a passing unit suite can coexist with an open product loop.

### 6.11 Forge governance — Verified current specification, operational closure Partial

Forge governs capabilities, test bindings, owner acknowledgements, holds, audit evidence, and completion claims. The current specification records C1-C20 as passed. The current gate passes after owner approval.

Evidence:

- `.forge/forge.py`
- `.forge/forge.json`
- `REPORT.md`
- `tests/test_forge_*.py`
- specification reference `405f3998a7e2`

Remaining work:

- verify signatures in CI with the independent auditor key;
- disposition recorded medium and low audit findings;
- update stale Forge handoff documentation;
- make the complete product-loop done-gate a founder-approved Forge capability.

### 6.12 Custody integration — Verified contracts, Partial live workflow

SRT-1 can request scoped Custody v2 work sessions using machine authentication, preserve creator approval, read and persist decisions, open and end approved read-only workspaces, and retain accepted commit attribution evidence.

Evidence:

- `srt1_platform/custody.py`
- `srt1_platform/custody_attribution.py`
- `srt1_platform/custody_attestation.py`
- `srt1_platform/custody_bridge.py`
- `tests/test_custody_*.py`
- Forge capabilities C16-C19

Current limitation:

- full browser-to-live-Custody interoperability is not proven;
- real repository checkout, write, commit, attribution, and promotion remain unproven as one production loop;
- production creator identity binding and Seed Signature authority configuration remain external work.

### 6.13 Seed Signature attribution — External authority with Verified fail-closed bridge

SRT-1 can construct deterministic attestation input, call an external signing authority, validate the returned identity and digest, and retain the resulting lineage without importing a private key.

Evidence:

- `srt1_platform/custody_attestation.py`
- `docs/CUSTODY_SEED_SIGNATURE_INTEGRATION.md`
- `tests/test_custody_seed_signature.py`
- `tests/test_custody_attribution*.py`

Remaining work:

- deploy and configure the external authority;
- implement the owner-facing signing ceremony;
- prove live Custody verification and promotion.

### 6.14 Reflection, drift, and consistency — Verified bounded checks, Partial system coverage

SRT-1 contains doctrine, consistency, delta, and detective checks. It can report divergence without granting itself autonomous correction authority.

Evidence:

- `srt1_platform/consistency_auditor.py`
- `srt1_platform/delta_auditor.py`
- `srt1_platform/detective_scanner.py`
- `tests/test_detective_scanners.py`
- `tests/test_delta_audit_persistence.py`

Current limitation:

- these checks do not yet form a complete product-loop dead-end scanner;
- reflection remains observational and must not silently mutate architecture.

### 6.15 Constellation and multi-project awareness — Partial

SRT-1 can register independent local runtimes and expose workspace connector concepts without merging project context by default.

Evidence:

- `srt1_platform/operational_registry.py`
- `srt1_pro/workspace_connector.py`
- `tests/test_operational_registry.py`
- `tests/test_workspace_connector.py`

Remaining work:

- prove multi-project lifecycle behavior;
- define explicit cross-project context authorization;
- prevent accidental context contamination.

### 6.16 Entitlements, billing, mobile, and deployment — Partial

SRT-1 includes entitlement boundaries, Stripe readiness contracts, webhook handling, mobile review surfaces, deployment configuration, and preflight checks.

Evidence:

- `srt1_platform/entitlements.py`
- `tests/test_entitlements.py`
- `tests/test_stripe_*.py`
- `tests/test_mobile_pwa_experience.py`
- `tests/test_deployment_readiness.py`
- `docs/DEPLOYMENT.md`

Current limitation:

- real Stripe test-mode and production billing loops are not fully proven;
- mobile is an observability/review companion, not a complete execution client;
- clean-machine, proxy, TLS, backup, restore, and rollback exercises remain.

### 6.17 Closed-loop product completion — Planned critical capability

SRT-1 does not yet treat a complete founder-intended product behavior loop as the canonical unit of completion.

This is the largest gap between the current platform and its promise.

## 7. Persistent Product Loop Intelligence

SRT-1 must extend repository intelligence into a typed product behavior graph.

For each feature, the graph must represent:

```text
Founder intent
  -> trigger
  -> handler or action
  -> authorization and capability gate
  -> persistence or external state
  -> read-back path
  -> downstream effect
  -> actor-visible result
  -> recipient-visible result
```

Each connected edge must record:

- producer location;
- consumer location;
- input and output schema;
- authentication and capability requirements;
- persistence destination;
- downstream side effects;
- retry and failure behavior;
- live environment dependency;
- verification evidence;
- freshness and confidence;
- founder-intended outcome.

### Mechanical dead-end checks

The first scanner must detect candidates for:

1. writes with no read path;
2. controls with no handler;
3. handlers with no reachable control or caller;
4. events with no consumer;
5. API calls with no route;
6. routes with no caller when one is expected;
7. payment creation with no attribution or fulfillment webhook;
8. uploads with no processing, status, playback, or retrieval path;
9. database table or column references missing from the connected live schema;
10. producer and consumer contract mismatches;
11. capability gates that silently reject intended actors;
12. background jobs with no completion or failure surface;
13. successful backend work with no user-visible result.

### WorkCell closed-loop protocol

Every behavioral WorkCell must prove:

1. **Trigger:** The exact UI control, URL, webhook, schedule, message, or external event.
2. **Action:** The handler, route, authorization, validation, and execution path.
3. **Saved:** The exact database, storage, payment, queue, or external state mutation.
4. **Read Back:** Evidence that state survives reload and is read accurately.
5. **Downstream Effect:** The resulting ledger, webhook, notification, payout, publication, playback, or dependent state.
6. **User Sees Result:** Evidence for each actor who should observe an outcome.
7. **Founder Intent Check:** One sentence naming where the current loop stops and what the owner considers closed.

SRT-1 must not mark a behavioral WorkCell complete when one required link is missing, inconclusive, stale, or unverified.

## 8. Product Completion Definition

SRT-1 reaches its intended first complete product state only when one owner can perform this entire journey:

```text
Install SRT-1
  -> connect or create a real project
  -> allow Repository Understanding to create a persistent map
  -> ask a natural-language product question
  -> receive an evidence-grounded answer without whole-repo rediscovery
  -> define a founder-intended product loop
  -> see where the loop is open
  -> authorize bounded work
  -> let SRT-1 execute through a WorkCell
  -> observe progress conversationally
  -> verify every required loop link
  -> review and accept the result
  -> restart SRT-1
  -> resume from the accepted state without repeating the project history
```

Completion additionally requires:

- Forge proof gates remain current;
- Custody decisions remain creator-controlled where Custody is required;
- no write escapes FileCell scope;
- no private key enters public Core;
- no completion claim lacks evidence;
- the Workspace / Playground remains usable without exposing backend machinery;
- Control Room exposes technical evidence on request;
- failure, cancellation, denial, expiry, and restart states preserve continuity;
- the packaged release reproduces the tested behavior.

## 9. Build Plan

### Phase 0 — Product truth synchronization

**Objective:** Make repository documentation describe the same current product.

Deliverables:

- this product truth and completion plan;
- updated current-state, frontier, Forge handoff, README, and native execution status references;
- one evidence matrix mapping each public claim to source and tests;
- removal or clear marking of stale completion claims;
- CI check for contradictory version, capability, and canonical-surface statements.

Acceptance criteria:

- another assistant can identify what is verified, partial, planned, and external without relying on chat history;
- no canonical document claims a live capability that only has a placeholder or contract test;
- the Forge specification and product completion definition do not conflict.

### Phase 1 — Persistent repository intelligence hardening

**Objective:** Prove map-once, validate-change, inject-bounded-context behavior.

Deliverables:

- versioned repository intelligence store;
- file, symbol, dependency, contract, and product-loop graph snapshots;
- incremental change detector;
- affected-graph invalidation and refresh;
- explicit fresh, stale, degraded, and unknown states;
- targeted context retrieval by Mission, Seed, WorkCell, FileCell, symbol, contract, and product loop;
- metrics showing reused versus reparsed intelligence;
- restart tests proving durable reuse.

Acceptance criteria:

- unchanged code does not trigger repeated semantic analysis;
- changed files invalidate affected intelligence;
- deleted and renamed files remove stale graph edges;
- an assistant receives only bounded relevant context by default;
- stale evidence cannot masquerade as current understanding.

### Phase 2 — Product Loop Graph and dead-end scanner

**Objective:** Model complete product behavior and locate open loops mechanically.

Deliverables:

- ProductLoop, ProductNode, ProductEdge, ContractEvidence, and LoopLedger contracts;
- framework adapters for UI controls, routes, events, database references, storage, queues, webhooks, schedules, and external providers;
- producer-consumer schema comparison;
- live-schema connector boundary for approved environments;
- confidence, freshness, and inconclusive states;
- deterministic candidate scanner;
- owner-reviewed loop definition and Founder Intent Check;
- Playground and Control Room views of loop status.

Acceptance criteria:

- scanner finds seeded dead ends and contract mismatches;
- false certainty is prohibited when live schema or external evidence is unavailable;
- every finding links to files, symbols, routes, schemas, or live evidence;
- owner can approve the intended terminal outcome of a loop.

### Phase 3 — Native Execution subprocess runtime

**Objective:** Move from manual handoff to supervised local execution.

Deliverables:

- SRT-1-owned runner process contract;
- approved executable and argument policy;
- WorkCell-only context loading;
- stdout, stderr, exit code, timeout, cancellation, and resource capture;
- diff, command, test, and result-contract collection;
- path-escape and restricted-path enforcement;
- secret filtering;
- crash and restart recovery;
- activity and conversation projection.

Acceptance criteria:

- no execution starts without an active WorkCell;
- the runner cannot broaden scope;
- missing or malformed evidence fails closed;
- cancellation terminates child processes and preserves state;
- completed work becomes a proposal or review state, never an unrecorded mutation.

### Phase 4 — First real closed-loop pilot

**Objective:** Prove SRT-1 against an incomplete external product, not only against itself.

Pilot selection requirements:

- high founder value;
- known multi-system failure risk;
- observable user outcome;
- test environment access;
- bounded enough for one WorkCell family.

Example pilot:

```text
Fan share link
  -> attributed visit
  -> checkout metadata
  -> successful payment
  -> webhook fulfillment
  -> commission ledger
  -> fan-visible earnings
  -> creator-visible attributed sale
  -> payout eligibility
```

Deliverables:

- persisted Product Loop Graph;
- initial Loop Ledger;
- exact open-edge diagnosis;
- bounded repair WorkCells;
- execution and verification evidence;
- owner review record;
- post-restart recall demonstrating no full rediscovery.

Acceptance criteria:

- SRT-1 identifies the actual stopping edge;
- the repair closes all founder-required links;
- both actor and recipient outcomes are observed;
- evidence survives restart and can be explained conversationally;
- the same protocol can be applied to a second loop without redesigning the system.

### Phase 5 — Forge and Custody end-to-end closure

**Objective:** Prove governance and access across the real execution loop.

Deliverables:

- closed-loop completion capabilities added to Forge;
- independent signature verification in CI;
- deployed Custody interoperability test;
- owner approval, denial, expiry, and revocation exercises;
- real checkout or workspace access;
- accepted commit evidence;
- Seed Signature signing ceremony;
- Custody verification and promotion decision;
- recovery from unavailable external services.

Acceptance criteria:

- Forge defines and proves the loop completion contract;
- Custody grants only approved scope and duration;
- execution cannot proceed after denial, expiry, or revocation;
- attribution survives the accepted commit path;
- external failure never becomes implicit approval.

### Phase 6 — Embedded multi-provider execution

**Objective:** Make coding-agent capability native SRT-1 machinery.

Deliverables:

- selected open-source execution-loop components incorporated under their licenses;
- open-weight and OpenAI-compatible model support;
- provider capability discovery;
- environment- or vault-backed credentials;
- consistent WorkCell result contract across providers;
- provider fallback without authority transfer;
- license and attribution inventory.

Acceptance criteria:

- the owner works with SRT-1, not an exposed provider product;
- changing providers does not change WorkCell, Forge, Custody, verification, or review authority;
- provider failure preserves continuity and supports safe resume;
- no provider credential enters repository state or execution packages.

### Phase 7 — Conversation-first Workspace / Playground completion

**Objective:** Make conversation the operating surface for the complete lifecycle.

Deliverables:

- one conversation stream per active project and mission context;
- inline repository explanations, plans, execution updates, reviews, and outcomes;
- working project attachment and import flow;
- owner-intention routing across create, connect, understand, plan, execute, observe, review, inspect, collaborate, learn, manage, and search;
- proactive session brief generated from real state;
- inline review with inspect, approve, reject, and return actions;
- Control Room deep links for technical evidence;
- accessibility and responsive verification.

Acceptance criteria:

- no permanent backend-module panels are required for ordinary work;
- all visible controls perform a defined action;
- responses appear in the conversation rather than stacking outside it;
- the owner can complete the pilot without using raw APIs or repository screens;
- technical users can inspect every governing artifact through Control Room.

### Phase 8 — Release and operational hardening

**Objective:** Produce a reproducible release that sustains the completed loop.

Deliverables:

- complete automated regression and browser end-to-end suites;
- security and dependency scans;
- path, symlink, reparse-point, malformed-input, and secret tests;
- large-repository and concurrent-WorkCell benchmarks;
- clean Windows, macOS, and Linux installation tests;
- container, persistent-volume, TLS, proxy, restart, backup, restore, and rollback exercises;
- real provider failure drills;
- package boundary inspection;
- signed release artifacts, hashes, release notes, and GitHub release.

Acceptance criteria:

- the canonical wheel installs and launches on supported environments;
- the first closed-loop pilot reproduces from the release artifact;
- private and runtime-only paths remain excluded;
- operational recovery is documented and exercised;
- Forge gate, independent signatures, tests, scans, and release evidence pass.

## 10. Critical Path

The shortest defensible sequence is:

```text
Product truth synchronization
  -> persistent repository intelligence hardening
  -> Product Loop Graph and scanner
  -> native subprocess execution
  -> one real closed-loop pilot
  -> Forge and Custody end-to-end closure
  -> embedded multi-provider execution
  -> conversation-first Playground completion
  -> release hardening
```

Forge and Custody must not expand independently of this path. They should deepen only where the closed-loop runtime requires governance, access, attribution, or promotion evidence.

## 11. Stop Rules

The following conditions block a completion claim:

- code changed but no founder-intended outcome was observed;
- tests passed but a required product-loop edge is unverified;
- a provider returned success without repository or user-visible evidence;
- repository intelligence is stale or degraded;
- a WorkCell exceeded its FileCell scope;
- live schema, webhook, payment, storage, or external-service evidence is required but unavailable;
- Forge specification or proof gate is stale;
- Custody authorization is absent, denied, expired, revoked, or mismatched;
- verification evidence is missing or inconclusive;
- owner review is required and has not occurred;
- accepted state cannot survive restart;
- the packaged artifact cannot reproduce the tested behavior.

## 12. External Audit Procedure

Another code assistant should evaluate this plan against the repository using the following method.

1. Read authority documents in the canonical manifest order.
2. Treat current source and tests as implementation evidence.
3. Treat Forge state and `REPORT.md` as governed evidence, not as proof of untested live services.
4. Verify every **Verified** claim against a source path and test.
5. Downgrade claims when tests prove only structure, strings, mocks, or local contracts.
6. Identify unlisted capabilities, duplicate authorities, dead surfaces, and stale documents.
7. Test whether repository understanding survives restart and avoids repeated semantic work.
8. Test whether the Playground can complete one real project loop.
9. Test whether Forge blocks stale or unapproved completion.
10. Test whether Custody fails closed under denial, expiry, revocation, mismatch, and outage.
11. Report every disagreement with file, line, command, and observed evidence.

Recommended commands:

```powershell
python -m unittest discover -s tests
python -m compileall -q srt1_code_indexer srt1_platform srt1_pro
python .forge/forge.py verify --timeout 300
python .forge/forge.py gate
python .forge/forge.py report
python -m build
```

The auditor should additionally run browser-level and live-service tests. The repository suite alone cannot prove complete product behavior.

## 13. Immediate Next Milestone

The next implementation milestone is not another dashboard or isolated integration.

It is:

> Attach SRT-1 to one incomplete real platform, preserve its repository understanding, model one founder-defined product loop, locate the open edge, execute a bounded repair, prove the user-visible result, and resume from that accepted evidence after restart.

That milestone converts SRT-1 from a governed repository and WorkCell platform into the project-completion operating system described by its promise.

