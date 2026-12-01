# SRT-1 Core Developer Instructions

You are working inside the SRT-1 Core repository.

SRT-1 preserves project understanding and continuity while constraining AI coding assistants to approved WorkCells. Runtime context is generated under `.srt1/context/` and must not overwrite this standing file.

## Architecture

- `srt1_code_indexer`: repository scanning, AST parsing, hashing, symbols, dependencies, and manifests.
- `srt1_platform`: continuity, WorkCells, bounded assistant execution, verification, trust metadata, and human-loop runtime surfaces.
- `srt1_pro`: context bundling, reinjection, and constellation-aware public/Pro capabilities.
- `srt1_platform/pwa`: consumer workspace and technical control room.

Generated symbol maps and full repo intelligence belong in SRT-1 manifests/context outputs, not in this standing instruction file.

## Strict Operational Rules

1. Do not introduce private implementation into Core.
2. Do not expose private Seed Signature authority, keys, SCIA memory/security, SION internals, private audit chains, or Enterprise backend implementation.
3. Core understands trust states; configured private signing remains external and must fail closed.
4. FileCell intelligence is persistent. WorkCell execution is temporary and bounded by allowed paths.
5. Assistant proposals require scoped execution, authority signing when configured, backend verification, and human acceptance.
6. Keep runtime seed/context state under `.srt1/`; never inject it into this file.
7. Follow PONYTAIL: Prefer Existing Capability, Observe Before Changing, No Duplicate Systems, Yield To Existing Working Code, Trim Before Building, Align To Original Intent, Inject Continuity, Leave Simpler Than Found.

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
