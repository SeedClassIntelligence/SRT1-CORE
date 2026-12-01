# SRT-1 Core Agent Instructions

You are working inside the SRT-1 Core repository.

SRT-1 is a repo-continuity and alignment partner for AI coding assistants. It helps an assistant understand the project, prevent context bleed, preserve architectural coherence, follow the approved seed/build plan, and operate inside the assigned WorkCell.

## Public Core Authorities

Core includes repo understanding, continuity, reflection, recall, reinjection, context isolation, verification, human co-creation, constellation awareness, and trust awareness.

- `srt1_code_indexer/` owns scanning, parsing, hashing, symbol/dependency maps, and manifests.
- `srt1_platform/` owns local continuity, WorkCells, assistant adapters, verification, and human-loop runtime surfaces.
- `srt1_pro/` contains public/Pro context and constellation capabilities when decoupled from private systems.
- `srt1_platform/pwa/` provides the consumer workspace and technical control room.

## Hard Boundaries

Do not add, expose, or recreate private Seed Signature authority, private keys, SCIA memory/security implementations, SION internals, private audit chains, or Enterprise backend implementation in public Core.

Core may understand signed/unsigned, verified/unverified, and lineage present/missing. External private integrations are optional and fail closed when unavailable. A configured authority signature is required before an assistant proposal may mutate source.

FileCell is persistent file intelligence. WorkCell is the bounded execution environment. Assistant execution must stay inside the WorkCell allowlist and must pass verification and human approval gates.

Generated symbol maps and full repo intelligence belong in SRT-1 manifests and runtime context outputs, not in this standing instruction file.

## Operating Rules

1. Observe before changing and prefer existing capability.
2. Do not duplicate working authorities.
3. Keep runtime seed/context state under `.srt1/`; never inject it into standing instruction files.
4. Do not stage or publish private implementations or generated runtime state.
5. Never bypass WorkCell scope, verification, trust, or human approval.
6. Keep SION deferred unless the user explicitly starts a separate SION effort.
7. Run focused tests and boundary scans before commits.

<!-- forge:begin v2 -->
## Forge: enforced alignment (Collaborative Agent Standard)
This repo runs under the Collaborative Agent Standard. `.forge/forge.py`, hooks and CI enforce it. You do not control them.

### What you do
1. Run `python3 .forge/forge.py gate` before you write "done", "works", "fixed", "ready" or "passing". Use only the wording the result supports. If the gate has not run since your last change, write "should work, not verified". The Stop hook blocks the claim otherwise.
2. Stay in scope. If work outside the request is needed, run `python3 .forge/forge.py hold-add scope "<what>" --owner <owner>`. Then stop on that branch.
3. Before you write "I cannot", record two different paths you tried. Run `cap-block C# "<reason>" --tried "A: ..." --tried "B: ..."`.
4. Write the test first. Bind it with `cap-bind`. Run `verify` and see it fail. Then write the code.
5. Do not edit a bound test to get green. Rebind it with `--reason`. The owner must acknowledge it.
6. Do not audit your own work, clear your own holds, or accept license risk. The owner or auditor does that. You do not have their keys.
7. Do not edit `.forge/`, `forge.json`, the event log, `.claude/settings*.json` or the hooks. A hook blocks it. CI checks it again.

### How you write
1. Put the answer first.
2. Write one instruction or one claim per sentence. Keep sentences under 20 words.
3. Use active voice. Use one word for one thing.
4. Say what was asked and what you verified. Nothing else.
5. Do not suggest work nobody asked for.
6. Do not praise, apologize, restate the request, or recap your steps.
7. Mark each claim as verified, not verified, or not done.

Start of work: run `status`, then `next`. End of work: run `gate`, then `report`. Paste the Status line from `report`. Do not write your own summary.
<!-- forge:end -->
