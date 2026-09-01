# SRT1 Release Blueprint

This blueprint is the release discipline SRT-1 Core must follow going forward.
It exists to keep release work focused, public-safe, and product-real.

## Release Principle

SRT-1 Core is released only when it is usable as a local repo-continuity and
assistant-alignment platform without exposing private or Enterprise
implementation.

Release work must strengthen the actual product, not only the description of
the product.

## CAS Claim Verification Gate

SRT-1 release work follows the CAS audit rule:

```text
Code existing is not proof.
Only observed behavior is proof.
```

No release task may be reported as done, ready, working, or release-clean unless
the real user or caller path has been invoked and observed:

```text
trigger -> handler -> backend logic -> response -> UI/state/timeline result
```

Valid evidence includes:

- a clicked UI control with the observed rendered result;
- a called API or CLI command with the observed response;
- an end-to-end trace from frontend action to backend state update;
- a regression test that exercises the same path and proves the expected result.

If a path has been implemented but not executed, the report must say:

```text
Implemented, not yet verified end to end.
```

This gate applies to every release claim, not only final release audits. The
release report must classify each major capability as one of:

- verified by live path;
- verified by automated test only;
- implemented but not end-to-end verified;
- blocked/fail-closed with evidence;
- not implemented.

## SRT-1 Must Use SRT-1

SRT-1 is designed to prevent repeated full-repo rereads by producing durable
repo intelligence:

- runtime codebase map
- reinjection context
- manifest-derived summaries
- FileCell and WorkCell packages
- recovery decisions
- authority and boundary records

Release work must use these generated context outputs first. A full repo scan
is allowed only when:

- the generated context is missing;
- the generated context is stale;
- the requested change touches a file not covered by the context;
- verification requires source inspection;
- SRT-1 itself reports uncertainty, drift, or violation findings.

If SRT-1 context is available, it is the first source of repo orientation. Code
files are then read only as bounded evidence for the current task.

## Priority: Stable Instructions, Generated Intelligence

Release work must protect the distinction between repository-owned source
instructions and SRT-1-owned operational intelligence.

Stable repository files include:

- `AGENTS.md`
- `CLAUDE.md`
- `.cursorrules`
- `README.md`
- `CONTRIBUTING.md`
- architecture and build documents

These files are source artifacts. SRT-1 may read them, extract guidance, record
provenance, and use them to build routing intelligence. SRT-1 must not rewrite
or regenerate them during normal repository understanding, context generation,
recall, reinjection, or WorkCell execution unless the user explicitly authorizes
that edit.

SRT-1-owned generated intelligence belongs under runtime/state surfaces such as:

- `.srt1/context`
- `.srt1/workcells`
- `.srt1` manifest and intelligence outputs
- WorkCell execution packages
- FileCell intelligence records
- route, freshness, dependency, and conflict indexes

The release priority is:

```text
Repository files remain stable source truth.
SRT-1 derives compressed, queryable, provenance-aware operational intelligence.
Assistants query SRT-1 first, then reread source files only when freshness,
scope, uncertainty, or verification requires it.
```

This priority is release-critical because it is how SRT-1 reduces repeated repo
reading without corrupting the repository's standing instructions.

## Release-Clean Definition

SRT-1 Core is release-clean when all of these are true:

1. Runtime starts reliably from the documented command.
2. Experience page is the primary user entry point.
3. Dashboard/control room remains advanced visibility and administration.
4. Repository intake works for local folder, pasted path, and GitHub URL.
5. Repository Understanding produces a usable synopsis, manifest, FileCells,
   WorkCells, and dependency/authority evidence.
6. The user can move from onboarding to project conversation without falling
   back to raw backend screens.
7. WorkCell execution is bounded by allowed paths and visible to the user.
8. Assistant/provider selection is explicit and session-safe.
9. Seed Signature is represented as external trust/signing integration, not as
   private Core implementation.
10. No Enterprise/private files or implementation are shipped in public Core.
11. Tests pass for the release-critical paths.
12. Stable instruction files are not mutated by generated context, recall,
    reinjection, Repository Understanding, or WorkCell execution.
13. Repository intelligence benchmarks are produced for coverage, routing,
    context reduction, freshness, and incremental update cost.
14. SRT-1 demonstrates routing intelligence from stable instruction sources:
    it fingerprints instruction files, extracts guidance, builds route/context
    intelligence, and forces bounded rereads when source evidence is stale.
15. Git status contains only intentional Core changes before commit and push.

## Public Core Boundary

Public Core may include:

- repo understanding
- manifest generation
- AST/symbol/dependency extraction
- continuity and seed queue lifecycle
- reflection and drift findings
- recall packets
- reinjection/context delivery
- WorkCell and FileCell boundaries
- verification evidence
- human approval/revision gates
- constellation awareness
- trust-state vocabulary
- external assistant/provider adapter contracts
- external Seed Signature integration hooks

Public Core must not include:

- private Seed Signature service implementation
- private keys
- private audit chain
- SCIA memory implementation
- SCIA security implementation
- SION internals
- Enterprise backend implementation
- proprietary governance loops
- private execution infrastructure
- unrelated external product/workspace implementation

Seed Signature may be mentioned as the external signing and attribution
platform. Core may request or store public metadata such as signature status,
signature id, certificate URL, lineage, and verification state. Core must not
ship the private signing platform.

## Product Separation

SRT-1 Core, SRT-1 Enterprise, and Seed Reflection are separate products.

SRT-1 Core release work must not blur these lines:

- Seed Reflection is the consumer reflection product.
- SRT-1 Core is the local coding continuity and assistant-alignment product.
- SRT-1 Enterprise is a separate private/team/cloud product with its own
  dashboard and backend.

Core may link to Seed Reflection or Seed Signature as external products, but
their implementations must not be absorbed into Core.

## Required Release Gates

### Gate 1: Runtime Gate

Verify:

- SRT-1 starts.
- `/status` responds.
- `/experience.html?start=1` shows onboarding.
- `/dashboard` loads.
- stop/restart behavior is known.

### Gate 2: User Journey Gate

Verify the real user path:

```text
Open Experience
-> choose folder / paste path / GitHub URL
-> register repository
-> run Repository Understanding
-> read project synopsis
-> discuss direction
-> plant seed
-> create/select WorkCell
-> select assistant/provider
-> execute or hand off
-> review changes
-> verify
-> approve, return, or pause
```

The user must not be trapped in the control room to perform normal work.

### Gate 2A: Instruction Intelligence Gate

Verify:

- `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, README, and similar standing files
  are treated as read-only source instructions unless explicitly edited by the
  user;
- SRT-1 extracts instruction provenance into generated intelligence instead of
  rewriting the source instruction files;
- generated route/context/recall intelligence is stored under SRT-1-owned
  runtime/state surfaces;
- assistant context packets cite their source instruction evidence where
  practical;
- stale, missing, ambiguous, or changed sources force bounded rereads instead
  of blind reliance on old generated context.

### Gate 2B: Repository Intelligence Benchmark Gate

Verify that SRT-1 can measure the value of its repository understanding instead
of only claiming it.

Minimum benchmark output must include:

- files discovered, indexed, classified, mapped, and unknown;
- FileCell coverage and WorkCell coverage;
- manifest freshness and stale/degraded/unknown counts;
- route accuracy sample for representative user tasks;
- context reduction estimate comparing raw repository context to SRT-1 context
  packets;
- repository scan elimination estimate after initial indexing;
- incremental update cost for changed files;
- affected tests and dependency relationships for sampled changes.

Benchmark claims must stay evidence-backed. SRT-1 may report estimates and
confidence levels, but must not claim near-perfect repository understanding
without a reproducible benchmark result and source evidence.

### Gate 2C: Routing Intelligence Gate

Verify that SRT-1 operationalizes stable repository instruction files without
rewriting them during normal use.

Minimum evidence:

- `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, README, and architecture/build docs
  are fingerprinted as stable source truth;
- extracted guidance records source path, scope, freshness, and mutation policy;
- route intelligence maps user intent to relevant instructions, files, tests,
  WorkCells, and forbidden paths;
- focused context packets are built from SRT-1-owned intelligence before broad
  source rereads;
- changed instruction fingerprints invalidate only affected routing/context
  intelligence when possible;
- source instruction files are modified only in explicit editing mode;
- context reduction is measured against a full-repository reread baseline.

Reference:

- `docs/recovery/SRT1_ROUTING_INTELLIGENCE_PROCESS.md`

### Gate 3: WorkCell Boundary Gate

Verify:

- execution receives allowed paths;
- forbidden paths are enforced;
- assistant actions are attached to a WorkCell;
- visible timeline records dispatch, pause, stop, verification, and approval;
- no assistant can write outside the assigned WorkCell boundary.

### Gate 4: Trust Gate

Verify:

- unsigned work is labeled unsigned;
- unverified work is labeled unverified;
- missing lineage is visible;
- Seed Signature integration fails closed when unavailable;
- no private signing code or keys are present.

### Gate 5: Documentation Gate

Verify:

- README install/start path is accurate;
- website copy matches product reality;
- pricing/payment copy is not misleading;
- Core/Pro/Enterprise boundaries are explicit;
- release notes name known limitations honestly.

### Gate 6: Test Gate

Minimum release-critical checks:

```text
python -m unittest discover -s tests
python -m py_compile <changed python files>
```

Focused checks must include:

- repository activation
- WorkCell runtime/boundary
- seed queue compatibility
- task response identity
- assistant adapter/provider surfaces
- execution bridge fail-closed behavior
- public website messaging

### Gate 7: Boundary Scan Gate

Before commit or push, scan staged diff for:

- private keys
- raw API secrets
- private Seed Signature implementation
- SCIA memory/security implementation
- SION internals
- private audit ledger/chain implementation
- Enterprise backend implementation
- unrelated external product/workspace bleed
- generated runtime state
- scratch/demo artifacts

### Gate 8: Git Gate

Before push:

- inspect `git status --short -uall`;
- stage only intentional files;
- confirm staged file list;
- run tests;
- run boundary scan;
- commit with clean message;
- push only after explicit approval.

## Current Release Posture

Current state from SRT-1 generated context:

- SRT-1 has generated repo intelligence.
- It reports 195 source files, 5871 symbols, and 980 cross-file call chains.
- It reports duplicate and drift findings that must be reviewed before release.
- It has current runtime context files under `.srt1/context`.
- The worktree contains many uncommitted changes.

Therefore, SRT-1 is runtime-capable but not release-clean until the gates above
are satisfied.

## Next Release Stages

These stages are the active release-build queue. They are ordered by proof, not
by feature excitement.

### Stage 1: Repository Reference Layer

Goal:

```text
SRT-1 becomes the first point of reference after repository activation.
```

Required proof:

- repository activation writes `routing_intelligence.json`;
- stable instruction files are fingerprinted, not rewritten;
- route intelligence is built from manifest/source evidence;
- WorkCell/context requests can cite SRT-1-owned routing intelligence;
- assistants are directed to query SRT-1 before broad repo rereads.

Release value:

```text
This is the mechanism that stops assistants from rereading the whole repo over
and over again.
```

### Stage 2: Conversational Project Understanding

Goal:

```text
The Experience surface uses SRT-1 repo intelligence to discuss the project in
plain language.
```

Required proof:

- `Explain this project` answers from synopsis, manifest, and routing evidence;
- technical metadata stays in the side rail, not the chat thread;
- suggested follow-up questions guide nontechnical users;
- provider-backed responses use SRT-1 context instead of generic model guesses;
- no API key is required for basic project explanation.

### Stage 3: Bounded WorkCell Execution Proof

Goal:

```text
An assistant can perform one narrow task inside one secured WorkCell.
```

Required proof:

- user plants a seed from the Experience surface;
- SRT-1 creates/selects the WorkCell;
- allowed paths are explicit and minimal;
- provider/Codex handoff receives only bounded package context;
- proposed changes outside the WorkCell are blocked;
- approved in-scope change is applied or prepared as a proposal;
- verification runs;
- timeline records dispatch, stop/pause, verification, and review.

### Stage 4: Human Review And Approval Loop

Goal:

```text
The user can see what changed, accept it, return it, or stop it.
```

Required proof:

- WorkCell dashboard shows current job, changed files, proposals, and status;
- approval/revision actions update Continuity state;
- failed or stopped work remains visible;
- no hidden backend-only flow is required for normal use.

### Stage 5: Trust And Signing Readiness

Goal:

```text
Every level of work can carry Seed Signature trust metadata without shipping
private signing implementation in Core.
```

Required proof:

- unsigned/unverified/missing-lineage work is visible;
- Seed Signature is represented as external attribution/signing authority;
- SRT-1 can be registered as a Seed Signature platform client;
- SRT-1 exposes a create/link Seed Signature identity path from the dashboard;
- SRT-1 requests widget sessions through Seed Signature's platform-client
  endpoint using the SRT-1 platform API key server-to-server;
- Core stores only public metadata such as signature id, certificate URL,
  lineage, and verification state;
- platform API keys and creator private keys never reach the browser;
- unavailable signing fails closed.

### Stage 6: Release Packaging

Goal:

```text
SRT-1 Core is installable, usable, testable, and public-safe.
```

Required proof:

- docs match product behavior;
- public website and Experience flow point to the correct entry points;
- full tests and syntax checks pass;
- boundary scan is clean;
- Git status contains only intentional Core changes;
- push happens only after explicit approval.

## Operating Rule For Future Work

Every future release task must start with:

1. Check SRT-1 runtime/context availability.
2. Read generated SRT-1 context before source files.
3. Define the smallest affected WorkCell/FileCell set.
4. Make the narrowest change that satisfies the release gate.
5. Verify with tests and browser checks when UI is affected.
6. Report exact evidence, remaining risk, and next step.

This is the release blueprint I will follow until it is superseded by an
approved release blueprint version.
