# SRT-1 CTO-to-CTO Code Assistant Handoff

**Prepared:** 2026-12-01  
**Audience:** CTO, senior architect, coding agent, independent auditor, or implementation assistant  
**Repository:** `https://github.com/SeedClassIntelligence/SRT1-CORE`  
**Canonical local source:** `C:\Users\SEEDN\Downloads\SRT1 CODING`  
**Branch:** `main`  
**Pre-handoff product baseline:** `251484b`  
**Current package version:** `2.4.0`  
**Current Forge specification:** `405f3998a7e2`

## 1. Read This First

This repository contains the canonical SRT-1 Core platform.

Do not work from similarly named folders such as `SRT1 CODE`, `SRT1 main`, an abandoned rebuild, a prototype export, or a copied HTML file.

Do not begin by redesigning the interface.

Do not create a new SRT-1 implementation.

Do not treat passing tests as proof that the full product promise is complete.

The immediate mission is to complete the existing platform around persistent project understanding and closed-loop product completion.

The primary planning authority for this mission is:

- `SRT1_PRODUCT_TRUTH_AND_COMPLETION_PLAN.md`

This handoff explains how to continue that plan safely from the current repository state.

## 2. Mission

SRT-1 must become a conversation-first project operating system that carries software work from founder intent to proven, durable completion.

The product promise is:

> Bring the idea once. SRT-1 keeps the assistant on task and carries the work to completion.

The promise is not satisfied by generating code, changing files, passing isolated tests, or displaying a dashboard.

SRT-1 must understand the project, preserve that understanding, govern bounded work, execute it, verify complete product behavior, obtain owner review, and retain accepted evidence for the next session.

## 3. Required Authority Load Order

Read these files before modifying code:

1. `CAS-doctrine.md`
2. `SRT1_CONSTITUTION.md`
3. `SRT1_DECISIONS.md`
4. `SRT1_CURRENT_STATE.md`
5. `SRT1_CONTEXT_INDEX.md`
6. `SRT1_PRODUCT_TRUTH_AND_COMPLETION_PLAN.md`
7. `SRT1_NATIVE_EXECUTION_RUNTIME.md`
8. `BUILD.md`
9. `AGENTS.md`
10. `srt1_platform/SRT1_PLATFORM_CANONICAL.json`
11. `REPORT.md`

Historical walkthroughs and recovery documents are evidence. They do not override current canonical authority.

## 4. Governing Relationship

CAS governs how the assistant serves the owner.

The owner controls the mission, scope, architecture decisions, and acceptance.

The assistant must provide full technical judgment without claiming mission ownership.

Before reporting a limitation, investigate the constraint and attempt independent resolution paths.

Before changing architecture, identify the owning module, contract, allowed files, prohibited actions, acceptance evidence, and rollback behavior.

Do not silently reinterpret the mission into an easier product.

## 5. Product Position

SRT-1 is not merely:

- a repository scanner;
- a coding assistant;
- a chat application;
- a dashboard;
- a project manager;
- a test runner;
- a code-generation adapter;
- Forge;
- Custody.

SRT-1 coordinates these capabilities around a persistent project model and owner-controlled mission lifecycle.

The owner should experience:

```text
I am running my projects through SRT-1.
```

The owner should not need to understand Seeds, WorkCells, FileCells, manifests, provider adapters, execution identifiers, or backend modules during ordinary work.

Those concepts remain visible through Control Room when inspection is requested.

## 6. Central Differentiator

SRT-1 must prevent repeated repository rediscovery.

The target behavior is:

```text
Map the project once
  -> persist verified intelligence
  -> validate what changed
  -> refresh affected intelligence
  -> retrieve only relevant context
  -> give the active agent a bounded WorkCell package
  -> retain accepted results for later recall
```

SRT-1 may rehash files or inspect changed content.

The assistant should not repeatedly reread the entire repository, reconstruct the architecture, or relearn unchanged decisions.

The distinction is important:

> Repository validation may repeat. Repository cognition should be preserved and reused.

## 7. Current Architecture

```text
Owner conversation
  -> Mission and Seed continuity
  -> Repository Understanding
  -> persistent manifest, symbols, dependencies, contracts, and recall evidence
  -> Forge capability authority
  -> WorkCell objective boundary
  -> FileCell repository boundary
  -> Custody access decision when required
  -> provider or native execution
  -> ChangeProposal
  -> verification
  -> owner review
  -> accepted continuity state
```

### Module ownership

| Area | Owner |
| --- | --- |
| Repository scanning and manifests | `srt1_code_indexer/` |
| Local platform lifecycle | `srt1_platform/` |
| WorkCells and conversation continuity | `srt1_platform/workcell.py` |
| FileCell boundaries | `srt1_platform/filecell.py` and `manifest_deriver.py` |
| Native execution boundary | `srt1_platform/native_execution_runtime.py` |
| Change proposals | `srt1_platform/change_proposal.py` |
| Verification | `srt1_platform/verification.py` |
| Forge project activation | `srt1_platform/forge_activation.py` and `.forge/` |
| Custody boundary | `srt1_platform/custody*.py` |
| Standard Experience and Playground | `srt1_platform/pwa/experience.html` |
| Advanced Control Room | `srt1_platform/pwa/dashboard.html` |
| Public/Pro context bundling | `srt1_pro/` |

Do not move authority between modules for implementation convenience.

## 8. Current Governed State

At baseline commit `251484b`:

- package version is `2.4.0`;
- branch `main` matches `origin/main`;
- the worktree was clean after the push;
- 312 repository tests passed;
- Forge capabilities C1-C20 passed;
- Forge gate passed;
- Forge audit recorded 9/9 categories complete;
- the report retained five medium and four low findings;
- 6/6 recorded governance mutations were killed;
- auditor signatures were not verified in the local builder environment;
- CI or an independent auditor must verify those signatures.

Do not restate this baseline as current without rerunning the evidence after later changes.

## 9. What Has Been Built

### Canonical source and packaging

The repository declares one shipping source boundary, CLI entry points, frontend assets, dependencies, exclusions, and release checks.

Evidence:

- `srt1_platform/SRT1_PLATFORM_CANONICAL.json`
- `pyproject.toml`
- `tests/test_platform_canonical_manifest.py`

### Project creation and activation

SRT-1 can create local projects, preserve a founder brief, plant an initial Seed, create a Forge draft, register existing folders, register supported GitHub sources, activate projects, and launch local runtimes.

Evidence:

- `srt1_platform/project_foundry.py`
- `srt1_platform/repository_activation.py`
- `tests/test_project_foundry*.py`
- `tests/test_repository_activation.py`

### Repository understanding

SRT-1 scans files, hashes content, parses supported languages, extracts symbols, maps dependencies and calls, detects duplicate fingerprints, builds a deterministic manifest, and creates synopsis and routing evidence.

Evidence:

- `srt1_code_indexer/indexer.py`
- `srt1_code_indexer/engine.py`
- `tests/test_repo_understanding_indexer.py`

### Continuity, recall, and context delivery

SRT-1 preserves Seeds, WorkCell state, activity, conversation, RecallPackets, manifest candidates, MCP context, and bounded assistant packages.

Evidence:

- `srt1_platform/seed_queue.py`
- `srt1_platform/recall_packet.py`
- `srt1_platform/mcp_server.py`
- `srt1_pro/context_bundler.py`
- `tests/test_seed_queue_compatibility.py`
- `tests/test_task_response_identity.py`
- `tests/test_mcp_usability.py`

### WorkCells and FileCells

SRT-1 can infer bounded work, derive file scope, write execution packages, record state, validate writes, manage review decisions, and preserve conversation and activity evidence.

Evidence:

- `srt1_platform/workcell.py`
- `srt1_platform/filecell.py`
- `srt1_platform/manifest_deriver.py`
- `tests/test_workcell_runtime.py`
- `tests/test_workcell_boundary.py`

### Change proposals and verification

SRT-1 can create, validate, review, reject, apply, snapshot, and verify bounded proposals.

Evidence:

- `srt1_platform/change_proposal.py`
- `srt1_platform/verification.py`
- `tests/test_execution_bridge_core.py`

### Forge

Forge governs capability definitions, test bindings, owner acknowledgements, holds, audit records, signatures, and completion gates.

The current approved specification is `405f3998a7e2`.

Forge does not replace SRT-1 continuity, repository intelligence, or product behavior.

### Custody

SRT-1 has scoped Custody work-session contracts, machine authentication, decision reads, read-only workspace actions, attribution handling, and fail-closed external boundaries.

Evidence:

- `srt1_platform/custody.py`
- `srt1_platform/custody_attribution.py`
- `srt1_platform/custody_attestation.py`
- `tests/test_custody_*.py`

### Native execution Phase 1 and Phase 2

SRT-1 defines the native execution contract and creates bounded local handoff packages.

The handoff records acceptance criteria, verification commands, forbidden paths, result shape, runner instructions, and WorkCell activity.

Evidence:

- `SRT1_NATIVE_EXECUTION_RUNTIME.md`
- `srt1_platform/native_execution_runtime.py`
- `tests/test_native_execution_runtime.py`
- `tests/test_native_execution_handoff.py`

### Workspace / Playground

The source-available local Playground supports project connection, conversation, bounded work, WorkCell inspection, provider handoff, proposals, verification, and Custody actions.

Evidence:

- `srt1_platform/pwa/experience.html`
- `tests/test_standard_experience_guidance.py`
- `tests/test_playground_custody.py`

The repository uses Business Source License 1.1.

Do not make an inaccurate OSI open-source licensing claim.

## 10. What Is Not Complete

### Persistent intelligence is not fully hardened

The manifest and semantic caches exist.

The runtime does not yet prove incremental refresh across every startup, watcher, deletion, rename, and restart path.

The product cannot yet guarantee that every agent avoids whole-repository cognitive rereads.

### Product behavior loops are not first-class

SRT-1 maps files, symbols, dependencies, calls, and selected consistency evidence.

It does not yet maintain a complete typed graph from user trigger through downstream user-visible outcome.

### Native execution stops at handoff

SRT-1 creates a bounded execution folder and accepts a result.

It does not yet launch, supervise, cancel, recover, and collect evidence from its own local coding process.

### Playground is not a complete operating surface

Several actions are provider handoffs, local intent routing, or structural controls.

The browser has not proven one complete founder-defined product loop.

### Custody is not proven as one live production loop

Local and disposable integration evidence exists.

The complete browser, deployed Custody, repository checkout, execution, commit, attestation, and promotion chain remains unproven.

### Forge signatures require independent verification

The owner approvals are recorded.

The builder environment does not hold the independent auditor key.

### Release operations remain incomplete

Clean-machine, cross-platform, container, TLS, proxy, backup, restore, rollback, performance, concurrency, and live billing exercises remain.

## 11. The Missing Product Capability

The missing capability is Persistent Product Loop Intelligence.

SRT-1 must model:

```text
Founder intent
  -> trigger
  -> handler
  -> authorization and capability gate
  -> persistence or external state
  -> read-back
  -> downstream effect
  -> actor-visible result
  -> recipient-visible result
```

Each edge requires producer, consumer, schema, state, permission, freshness, failure, and verification evidence.

Each behavioral WorkCell must prove:

1. Trigger.
2. Action.
3. Saved state.
4. Read-back after reload.
5. Downstream effect.
6. User-visible result.
7. Founder intent closure.

A unit test, HTTP 200 response, or changed file cannot substitute for missing loop evidence.

## 12. Build Sequence

Follow this order unless the owner explicitly changes it:

1. synchronize product truth documentation;
2. harden persistent repository intelligence;
3. build the Product Loop Graph and dead-end scanner;
4. implement native subprocess execution;
5. prove one real closed-loop pilot;
6. close Forge and Custody across that real loop;
7. incorporate embedded multi-provider execution;
8. complete the conversation-first Playground;
9. perform release and operational hardening.

Do not expand Forge, Custody, billing, or UI independently of the critical path.

## 13. Immediate Pickup Task

### Work packet A: Documentation truth synchronization

Finish Phase 0 from `SRT1_PRODUCT_TRUTH_AND_COMPLETION_PLAN.md`.

Review and update these stale or incomplete records:

- `SRT1_CURRENT_STATE.md`
- `SRT1_FRONTIER.md`
- `docs/FORGE_AUDITOR_HANDOFF.md`
- `SRT1_NATIVE_EXECUTION_RUNTIME.md`
- `BUILD.md`
- `README.md`

Required result:

- each document distinguishes verified, partial, planned, and external behavior;
- Forge references use the current specification and capability state;
- native execution identifies Phase 1 and Phase 2 as implemented;
- closed-loop product completion is explicitly not done;
- the Playground is described as the owner collaboration surface;
- no document claims live interoperability without live evidence.

Do not change application behavior during this packet.

### Work packet B: Persistent repository intelligence hardening

After documentation truth is synchronized, begin test-first implementation.

First inspect:

- `srt1_code_indexer/indexer.py`
- `srt1_code_indexer/engine.py`
- `srt1_platform/repository_activation.py`
- `srt1_platform/recall_packet.py`
- `srt1_pro/context_bundler.py`
- `tests/test_repo_understanding_indexer.py`
- `tests/test_repository_activation.py`
- `tests/test_engine_core_orchestration.py`
- `tests/test_task_response_identity.py`

Write separate tests for separate promises.

Required first tests:

1. An unchanged registered repository reuses persisted structural intelligence after restart.
2. An unchanged repository avoids repeated semantic provider work.
3. A changed file invalidates its affected symbols and dependency evidence.
4. A deleted file removes stale symbols and graph edges.
5. A renamed file does not leave duplicate stale intelligence.
6. Targeted context excludes unrelated files by default.
7. Stale or degraded intelligence cannot be presented as current fact.
8. Reused and refreshed intelligence counts are observable.

Do not combine these promises into one broad Forge capability.

Propose concise capability statements for owner review before adding them to Forge.

Do not bind tests until they fail for the intended missing behavior.

## 14. Forge Operating Procedure

At the start of each work packet:

```powershell
python .forge/forge.py status
python .forge/forge.py next
```

For a new capability:

1. write a concise capability statement;
2. obtain owner agreement when the definition changes product authority;
3. add the capability through Forge commands;
4. write the test first;
5. bind the test;
6. run verification and observe the intended failure;
7. implement the smallest authority-correct change;
8. run focused tests;
9. run the full regression;
10. run Forge verification, gate, and report;
11. obtain owner acknowledgement for rebinds or specification changes;
12. rerun the gate before claiming completion.

Never edit `.forge/forge.json` or `.forge/log.jsonl` manually.

Never use the owner key or auditor key as the builder.

Never weaken a test to get a passing result.

## 15. Custody Operating Boundary

Custody remains external and replaceable.

SRT-1 constructs the work and release context.

Custody controls scoped access, approval, session duration, evidence, attribution, and promotion.

Seed Signature owns its private signing authority.

The owner controls approval and authority registration.

Do not:

- store private keys in SRT-1;
- send owner keys through the browser or API;
- treat Custody unavailability as approval;
- grant access after denial, expiry, revocation, or identity mismatch;
- recreate private Custody or Seed Signature internals inside Core;
- claim live integration from mocked or disposable tests.

## 16. Playground Product Boundary

The Standard Experience is `srt1_platform/pwa/experience.html`.

The Control Room is `srt1_platform/pwa/dashboard.html`.

The Playground should let the owner:

- create or connect a project;
- ask SRT-1 about the project;
- define and refine work;
- start bounded execution;
- observe real progress;
- review changes and evidence;
- approve, reject, pause, resume, or return work;
- inspect technical machinery only when requested;
- resume after restart from preserved continuity.

Do not place backend modules into permanent Standard Experience panels.

Do not place simulated assistant responses outside the conversation.

Do not create controls without backend behavior.

Do not redesign the Playground before the operating contract is proven.

## 17. Code Change Rules

Observe existing ownership and patterns before editing.

Use existing structured contracts instead of ad hoc text parsing.

Keep changes bounded to the current work packet.

Add an abstraction only when it removes proven complexity or matches an existing authority boundary.

Do not modify unrelated files.

Do not revert owner changes.

Do not move, delete, archive, merge, or rename competing implementations without explicit lineage and disposition authority.

Do not introduce secrets, runtime state, caches, build outputs, or private implementations into Git.

## 18. Verification Commands

Baseline commands:

```powershell
python -m unittest discover -s tests
python -m compileall -q srt1_code_indexer srt1_platform srt1_pro
python .forge/forge.py verify --timeout 300
python .forge/forge.py gate
python .forge/forge.py report
```

Release-boundary commands:

```powershell
python -m build
```

Then install the wheel into a clean environment.

Smoke-test:

```text
srt1 --help
srt1-index --help
Experience route
Control Room route
repository registration
repository understanding
WorkCell creation
provider or native handoff
proposal review
verification
restart continuity
```

Do not report browser behavior without running browser-level evidence.

Do not report live-service behavior without exercising the live or approved test service.

## 19. Commit and Push Procedure

Before staging:

1. inspect `git status --short -uall`;
2. inspect the exact diff;
3. run `git diff --check`;
4. confirm generated and private paths are excluded;
5. confirm focused and full tests pass;
6. confirm Forge gate passes;
7. stage only the work packet files and generated Forge evidence;
8. use a specific commit message;
9. push only with owner authorization;
10. verify `HEAD` equals `origin/main`;
11. verify the working tree is clean.

## 20. Completion Stop Rules

Do not claim a work packet or product loop complete when:

- founder intent is ambiguous;
- repository intelligence is stale or degraded;
- a required edge lacks evidence;
- a live dependency is unavailable;
- an assistant changed files outside scope;
- verification is missing or inconclusive;
- Forge is stale or unapproved;
- Custody is absent, denied, expired, revoked, or mismatched;
- owner review is pending;
- accepted state does not survive restart;
- the release artifact cannot reproduce the behavior;
- only mock, string, or structural tests support a live product claim.

## 21. Required Status Report to the Owner

Every substantive return should separate:

- verified facts;
- execution evidence;
- inferences;
- assumptions;
- unresolved issues;
- architecture conflicts;
- owner decisions required;
- files changed;
- tests executed;
- Forge status;
- commit and push status.

Do not use the word complete when the evidence only supports partial implementation.

## 22. First Product Proof

The first decisive SRT-1 proof must use a real incomplete platform.

The owner must select the target repository and founder-priority loop.

The assistant must not assume the target from conversation history alone.

The proof must demonstrate:

```text
connect the repository
  -> reuse or build persistent understanding
  -> define the founder-intended loop
  -> locate its open edge
  -> create bounded WorkCells
  -> execute the repair
  -> verify every required edge
  -> show the user-visible outcome
  -> obtain owner review
  -> restart
  -> resume from accepted evidence without whole-repository rediscovery
```

Success on one loop is the prerequisite for scaling the protocol.

## 23. Handoff Definition

This handoff is successful when the next assistant can:

1. identify the canonical repository;
2. explain SRT-1 without overstating current capability;
3. distinguish SRT-1, Forge, Custody, Seed Signature, and execution authority;
4. locate the implemented source and tests;
5. identify persistent intelligence and product-loop completion as the critical path;
6. begin the immediate work packet without redesigning the product;
7. follow Forge and owner authority correctly;
8. produce evidence another assistant can independently verify.

