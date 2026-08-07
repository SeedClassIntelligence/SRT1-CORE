# SRT1 Routing Intelligence Process

This document captures the release-critical process recovered from the SRT-1
Code Assistant intent and system architecture note.

## Purpose

SRT-1 must reduce repeated repository rereads without corrupting the
repository's standing instructions.

It does this by treating repository files as stable evidence and producing its
own compressed, queryable operational intelligence for assistants.

## Core Principle

SRT-1 does not rewrite `AGENTS.md`, `CLAUDE.md`, `.cursorrules`, README files,
or architecture documents during normal repository understanding.

Those files remain repository-owned source truth.

SRT-1 reads them, fingerprints them, extracts their guidance, connects that
guidance to the codebase, and stores the result as SRT-1-owned routing
intelligence.

```text
Stable repository files
-> SRT-1 reads and fingerprints them
-> SRT-1 extracts instructions and provenance
-> SRT-1 connects instructions to code, tests, docs, and WorkCells
-> SRT-1 stores compressed routing intelligence
-> assistants query SRT-1 before rereading the repository
```

## Stable Source Files

Examples:

- `AGENTS.md`
- `CLAUDE.md`
- `.cursorrules`
- `README.md`
- `CONTRIBUTING.md`
- architecture documents
- build documents
- local folder-level instruction files

These files may be read and indexed. They must not be silently rewritten,
merged, regenerated, or replaced during ordinary repository activation,
context generation, recall, reinjection, or WorkCell execution.

## SRT-1-Owned Intelligence

SRT-1 may generate and update operational intelligence such as:

- repository identity
- instruction registry
- instruction fingerprints
- architecture spine
- component index
- route index
- FileCell intelligence
- WorkCell packages
- dependency relationships
- test relationships
- conflict register
- freshness state
- context packets
- recall packets

This intelligence belongs in SRT-1 runtime/state surfaces such as `.srt1`,
manifest outputs, WorkCell packages, FileCell records, or other approved
SRT-1-owned stores.

It does not replace the source files it was derived from.

## Instruction Registry

SRT-1 should maintain an instruction registry that records:

- source path
- scope
- authority level
- fingerprint/hash
- last verified time
- mutation policy
- extracted rules
- route relationships
- freshness state

Example shape:

```yaml
instruction_sources:
  - path: AGENTS.md
    scope: repository
    status: active
    mutation_policy: read_only_unless_authorized
    freshness_state: fresh
  - path: services/billing/AGENTS.md
    scope: services/billing
    status: active
    mutation_policy: read_only_unless_authorized
    freshness_state: fresh
```

## Route Index

SRT-1 should convert repository evidence into task routes.

Routes map likely user intent to:

- applicable instructions
- affected directories
- likely files
- symbols or components
- tests
- forbidden paths
- verification requirements
- freshness warnings

Example:

```yaml
routes:
  authentication:
    instructions:
      - AGENTS.md
      - src/auth/AGENTS.md
    code:
      - src/auth/
      - src/middleware/session.py
    tests:
      - tests/auth/
    rules:
      - never log tokens or credentials
```

## Context Packet Behavior

When a coding assistant receives a task, it should ask SRT-1 for focused
context before rereading broad repository areas.

SRT-1 should return:

- task classification
- relevant instructions
- affected components
- likely paths
- related tests
- boundary rules
- freshness state
- files that must be directly reread

SRT-1 does not eliminate file reading entirely. It eliminates unnecessary
full-repository rediscovery.

## Freshness Rules

Every stable instruction source should be fingerprinted.

If a file is unchanged:

```text
reuse extracted guidance
reuse routes
reuse context summaries
avoid recompression
```

If a file changed:

```text
invalidate only affected extracted guidance
reread the changed file
update affected routes and constraints
mark dependent context stale until refreshed
```

A full repository remap should happen only when change evidence indicates broad
architectural impact.

## Local Instruction Precedence

SRT-1 must preserve instruction scope.

For a file under `services/billing/`, the applicable instruction set may be:

```text
repository root instructions
+ services-level instructions
+ billing-specific instructions
```

The more specific instruction governs its local scope unless it conflicts with
an explicitly higher authority or protected repository-wide rule.

SRT-1 should return the resolved instruction set instead of forcing assistants
to reopen and reconcile every instruction file repeatedly.

## Conflict Handling

Normal repository reading must not cause SRT-1 to:

- rewrite instruction files
- add new instructions to source files
- replace repository owner language
- consolidate conflicting guidance
- delete outdated instructions
- declare one conflicting instruction canonical without authority

When SRT-1 detects conflict, it should report a separate finding with:

- conflicting sources
- affected scope
- recommended interpretation
- user decision required, if needed

## Explicit Editing Mode

Stable source instruction files may be edited only when the user explicitly asks
for an instruction-file transformation.

Example authorized request:

```text
Convert this repository's AGENTS.md into the new router format.
```

That is a controlled editing operation:

```text
read existing instruction files
extract current instructions
detect duplication and conflict
propose compressed router structure
preserve authoritative rules
present diff or replacement
edit only after authorization
```

It is separate from normal repository understanding.

## Relationship To Dynamic Skill Loading

This process is the upstream architecture for dynamic skill loading.

The router intelligence layer decides which skill, contract, instruction, route,
or context packet is needed for a task.

The skill-loading system then loads only that bounded intelligence instead of
loading every Markdown file into active context.

## Release Requirement

SRT-1 Core is not release-clean until it can demonstrate:

- stable instruction files are treated as read-only source truth;
- instruction fingerprints are recorded;
- extracted guidance is stored as SRT-1-owned intelligence;
- routes are produced from repository evidence;
- assistants can receive focused context packets;
- stale or changed sources force bounded rereads;
- source instruction files are not silently rewritten;
- context reduction can be measured against a full-repo reread baseline.

## Boundary Rule

This process belongs in public SRT-1 Core.

It may mention external Seed Signature trust state and attribution metadata, but
it must not include private signing service implementation, private keys,
private audit chains, SCIA memory/security implementation, SION internals, or
Enterprise backend implementation.
