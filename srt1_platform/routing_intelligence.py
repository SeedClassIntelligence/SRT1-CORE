"""Core-safe routing intelligence derived during Repository Understanding.

Stable repository instruction files remain source-owned. This module reads and
fingerprints them, then stores SRT-1-owned operational routing intelligence
under .srt1 so assistants can ask SRT-1 before rereading broad repo areas.
"""

import hashlib
import json
import os
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional


INSTRUCTION_FILENAMES = {
    "AGENTS.md",
    "CLAUDE.md",
    ".cursorrules",
    "README.md",
    "CONTRIBUTING.md",
    "BUILD.md",
}

SKIP_DIRS = {
    ".git",
    ".srt1",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "memory",
    "scia_memory",
    "scia_security",
    "sion_output",
    "SRT1-CORE",
}


def _now() -> str:
    return datetime.now().isoformat()


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _safe_relpath(path: str, root: str) -> str:
    return os.path.relpath(path, root).replace("\\", "/")


def _iter_instruction_files(repo_path: str) -> Iterable[str]:
    for dirpath, dirnames, filenames in os.walk(repo_path):
        dirnames[:] = [
            name for name in dirnames
            if name not in SKIP_DIRS and not name.endswith(".egg-info")
        ]
        for filename in filenames:
            if filename in INSTRUCTION_FILENAMES or filename.endswith("AGENTS.md"):
                yield os.path.join(dirpath, filename)


def _instruction_scope(rel_path: str) -> str:
    parent = os.path.dirname(rel_path)
    return parent.replace("\\", "/") if parent else "repository"


def build_instruction_registry(repo_path: str) -> List[Dict[str, Any]]:
    """Return source-owned instruction files with fingerprints and scope."""
    real_root = os.path.realpath(repo_path)
    sources: List[Dict[str, Any]] = []
    for path in sorted(_iter_instruction_files(real_root)):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as handle:
                content = handle.read()
        except OSError as exc:
            rel_path = _safe_relpath(path, real_root)
            sources.append({
                "path": rel_path,
                "scope": _instruction_scope(rel_path),
                "status": "unreadable",
                "freshness_state": "unknown",
                "mutation_policy": "read_only_unless_authorized",
                "error": type(exc).__name__,
            })
            continue
        rel_path = _safe_relpath(path, real_root)
        sources.append({
            "path": rel_path,
            "scope": _instruction_scope(rel_path),
            "status": "active",
            "fingerprint": _hash_text(content),
            "size_bytes": len(content.encode("utf-8", errors="replace")),
            "freshness_state": "fresh",
            "mutation_policy": "read_only_unless_authorized",
        })
    return sources


def _manifest_files(manifest: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not manifest:
        return []
    return list(manifest.get("file_manifest", []) or [])


def _symbols_by_file(manifest: Optional[Dict[str, Any]]) -> Dict[str, List[str]]:
    if not manifest:
        return {}
    symbols: Dict[str, List[str]] = {}
    table = manifest.get("symbol_table", {}) or {}
    for file_path, entries in table.items():
        names: List[str] = []
        for entry in entries or []:
            name = entry.get("qualified_name") or entry.get("name")
            if name:
                names.append(str(name))
        if names:
            symbols[file_path.replace("\\", "/")] = names[:20]
    return symbols


def _matching_instruction_sources(file_path: str, sources: List[Dict[str, Any]]) -> List[str]:
    matches: List[str] = []
    normalized = file_path.replace("\\", "/")
    for source in sources:
        scope = source.get("scope") or "repository"
        if scope == "repository" or normalized.startswith(f"{scope}/"):
            matches.append(source.get("path", ""))
    return [item for item in matches if item]


def build_route_index(
    manifest: Optional[Dict[str, Any]],
    instruction_sources: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Build task routes from manifest file evidence and instruction scope."""
    routes: Dict[str, Dict[str, Any]] = {}
    symbols = _symbols_by_file(manifest)
    for entry in _manifest_files(manifest):
        file_path = str(entry.get("file_path") or "").replace("\\", "/")
        if not file_path:
            continue
        top = file_path.split("/", 1)[0]
        route_id = top or "repository"
        route = routes.setdefault(route_id, {
            "route_id": route_id,
            "scope": route_id,
            "files": [],
            "tests": [],
            "instructions": [],
            "symbols": [],
            "freshness_state": "fresh",
        })
        if file_path.lower().startswith(("test", "tests")) or "/test" in file_path.lower():
            route["tests"].append(file_path)
        else:
            route["files"].append(file_path)
        route["instructions"] = sorted(set(
            route["instructions"] + _matching_instruction_sources(file_path, instruction_sources)
        ))
        route["symbols"] = sorted(set(route["symbols"] + symbols.get(file_path, [])[:10]))[:30]

    result = list(routes.values())
    for route in result:
        route["files"] = route["files"][:50]
        route["tests"] = route["tests"][:30]
    return sorted(result, key=lambda item: item["route_id"])


def build_routing_intelligence(
    repo_path: str,
    manifest: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Build SRT-1-owned routing intelligence from current repo evidence."""
    instruction_sources = build_instruction_registry(repo_path)
    manifest_hash = ((manifest or {}).get("integrity", {}) or {}).get("manifest_hash")
    routes = build_route_index(manifest, instruction_sources)
    files = _manifest_files(manifest)
    return {
        "version": 1,
        "generated_at": _now(),
        "repo_path": os.path.realpath(repo_path),
        "manifest_hash": manifest_hash,
        "freshness_state": "fresh" if manifest_hash else "unknown",
        "standing_instruction_policy": "source_owned_read_only_unless_authorized",
        "context_policy": "assistants_query_srt1_before_broad_repo_rereads",
        "instruction_sources": instruction_sources,
        "route_index": routes,
        "coverage": {
            "manifest_files": len(files),
            "instruction_sources": len(instruction_sources),
            "routes": len(routes),
        },
        "private_exclusions": [
            "private Seed Signature implementation",
            "private keys",
            "SCIA memory implementation",
            "SCIA security implementation",
            "SION internals",
            "Enterprise backend implementation",
        ],
    }


def write_routing_intelligence(
    repo_path: str,
    manifest: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Write routing intelligence under .srt1/context and return status."""
    intelligence = build_routing_intelligence(repo_path, manifest)
    out_dir = os.path.join(os.path.realpath(repo_path), ".srt1", "context")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "routing_intelligence.json")
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(intelligence, handle, indent=2, sort_keys=True)
    return {
        "status": "ready",
        "path": out_path,
        "freshness_state": intelligence["freshness_state"],
        "instruction_sources": intelligence["coverage"]["instruction_sources"],
        "routes": intelligence["coverage"]["routes"],
        "manifest_hash": intelligence.get("manifest_hash"),
    }
