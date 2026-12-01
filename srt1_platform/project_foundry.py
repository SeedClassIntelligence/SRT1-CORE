"""Project creation through replaceable repository providers.

SRT-1 owns project intent and registration. A provider owns repository
materialization. The local provider is the first implementation; Custody can
implement the same contract without becoming hardcoded into the Foundry.
"""

from __future__ import annotations

import json
import hashlib
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Mapping, Protocol

from srt1_platform.repository_activation import RepositoryActivationRegistry
from srt1_platform.seed_queue import SCIASeedQueue


@dataclass(frozen=True)
class ProjectCreationRequest:
    name: str
    parent_directory: str
    provider: str = "local"
    default_branch: str = "main"
    brief: Dict[str, Any] = field(default_factory=dict)


class RepositoryProvider(Protocol):
    name: str

    def create(self, request: ProjectCreationRequest, target_path: Path) -> Dict[str, Any]:
        """Materialize a repository at the prevalidated target path."""


def _project_slug(name: str) -> str:
    raw = str(name or "").strip()
    if not raw or raw in {".", ".."} or "/" in raw or "\\" in raw:
        raise ValueError("Project name must be a name, not a filesystem path")
    slug = re.sub(r"[^a-z0-9]+", "-", raw.lower()).strip("-")
    if not slug:
        raise ValueError("Project name must contain a letter or number")
    return slug


class LocalRepositoryProvider:
    name = "local"

    def create(self, request: ProjectCreationRequest, target_path: Path) -> Dict[str, Any]:
        if target_path.exists():
            raise FileExistsError(f"Project path already exists: {target_path}")
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.mkdir()
        try:
            result = subprocess.run(
                ["git", "init", "-b", request.default_branch, str(target_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
                check=False,
            )
            if result.returncode != 0:
                detail = (result.stderr or result.stdout or "git init failed").strip()
                raise RuntimeError(detail)

            brief = {
                "schema_version": 1,
                "idea": str(request.brief.get("idea") or "").strip(),
                "product_type": str(request.brief.get("product_type") or "").strip(),
                "preferred_stack": str(request.brief.get("preferred_stack") or "").strip(),
                "storage_mode": str(request.brief.get("storage_mode") or "local").strip(),
                "assistant_preference": str(
                    request.brief.get("assistant_preference") or "unassigned"
                ).strip(),
            }
            brief_directory = target_path / ".srt1"
            brief_directory.mkdir(parents=True, exist_ok=True)
            (brief_directory / "project_brief.json").write_text(
                json.dumps(brief, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )

            bootstrap: Dict[str, Any] = {}
            idea = brief["idea"]
            if idea:
                queue = SCIASeedQueue(queue_dir=str(brief_directory / "seeds"))
                seed = queue.plant(
                    intent=idea,
                    source="project_foundry",
                    priority=5,
                    tags=["project-foundry", brief["product_type"] or "unspecified-product"],
                )
                brief_bytes = (brief_directory / "project_brief.json").read_bytes()
                forge_draft = {
                    "schema_version": 1,
                    "status": "draft",
                    "owner_approved": False,
                    "requires_owner_approval": True,
                    "seed_id": seed.seed_id,
                    "project_brief_sha256": hashlib.sha256(brief_bytes).hexdigest(),
                    "capabilities": [
                        {
                            "id": "C1",
                            "statement": idea,
                            "required": True,
                            "origin": "founder_brief",
                        }
                    ],
                }
                foundry_directory = brief_directory / "foundry"
                foundry_directory.mkdir(parents=True, exist_ok=True)
                (foundry_directory / "forge_specification.draft.json").write_text(
                    json.dumps(forge_draft, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
                bootstrap = {
                    "seed_id": seed.seed_id,
                    "seed_stage": "planted",
                    "forge_specification_status": "draft",
                    "requires_owner_approval": True,
                }
        except Exception:
            shutil.rmtree(target_path, ignore_errors=True)
            raise
        return {
            "provider": self.name,
            "path": str(target_path),
            "default_branch": request.default_branch,
            "storage_mode": "local_workspace",
            "bootstrap": bootstrap,
        }


class ProjectFoundry:
    """Create repositories through a provider, then register them with SRT-1."""

    def __init__(
        self,
        registry: RepositoryActivationRegistry,
        providers: Mapping[str, RepositoryProvider],
    ):
        self.registry = registry
        self.providers = dict(providers)

    def create(self, request: ProjectCreationRequest) -> Dict[str, Any]:
        provider_name = str(request.provider or "local").strip().lower()
        provider = self.providers.get(provider_name)
        if provider is None:
            raise ValueError(f"Unknown repository provider: {provider_name}")

        parent = Path(request.parent_directory).expanduser().resolve()
        target = (parent / _project_slug(request.name)).resolve()
        try:
            target.relative_to(parent)
        except ValueError as exc:
            raise ValueError("Project path escapes its parent directory") from exc

        self.registry.assert_registration_allowed(str(target))
        provisioned = provider.create(request, target)
        try:
            record = self.registry.register_path(str(target), activate=True)
        except Exception:
            # Only remove the exact repository created during this request.
            if target.exists() and provisioned.get("path") == str(target):
                shutil.rmtree(target, ignore_errors=True)
            raise

        return {
            "status": "created",
            "provider": provider_name,
            "repository": record.to_dict(),
            "provisioning": provisioned,
            "bootstrap": provisioned.get("bootstrap", {}),
        }


__all__ = [
    "LocalRepositoryProvider",
    "ProjectCreationRequest",
    "ProjectFoundry",
    "RepositoryProvider",
]
