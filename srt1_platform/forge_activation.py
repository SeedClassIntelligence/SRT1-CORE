"""Activate a Project Foundry draft through Forge's local owner-key boundary."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable


class ForgeActivationError(RuntimeError):
    """Activation failed without weakening the Forge boundary."""


class ForgeProjectActivator:
    SECRET_FIELDS = {"key", "owner_key", "forge_owner_key", "FORGE_OWNER_KEY"}

    def __init__(self, trusted_forge_path: Path):
        self.trusted_forge_path = Path(trusted_forge_path).resolve()

    @classmethod
    def reject_http_secrets(cls, payload: Dict[str, Any]) -> None:
        names = {str(name) for name in (payload or {})}
        if names & cls.SECRET_FIELDS or {name.lower() for name in names} & {
            "key", "owner_key", "forge_owner_key"
        }:
            raise ForgeActivationError(
                "Forge owner keys must never be sent in an HTTP request; start the local engine with the key instead"
            )

    @staticmethod
    def _read_object(path: Path) -> Dict[str, Any]:
        if not path.is_file() or path.stat().st_size > 1024 * 1024:
            raise ForgeActivationError(f"Required governance artifact is missing or invalid: {path.name}")
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ForgeActivationError(f"Invalid governance artifact: {path.name}") from exc
        if not isinstance(value, dict):
            raise ForgeActivationError(f"Governance artifact must be an object: {path.name}")
        return value

    @staticmethod
    def _run(forge_path: Path, project: Path, args: Iterable[str]) -> str:
        result = subprocess.run(
            [sys.executable, str(forge_path), *args, "-p", str(project)],
            cwd=str(project),
            env=os.environ.copy(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            check=False,
        )
        if result.returncode:
            detail = (result.stderr or result.stdout or "Forge command failed").strip()
            raise ForgeActivationError(detail)
        return result.stdout

    def activate(self, project_path: Path) -> Dict[str, Any]:
        if not os.environ.get("FORGE_OWNER_KEY", "").strip():
            raise ForgeActivationError(
                "Signed activation requires a local owner key in the SRT-1 engine environment"
            )
        if not self.trusted_forge_path.is_file():
            raise ForgeActivationError("The trusted SRT-1 Forge executable is unavailable")

        project = Path(project_path).resolve()
        draft_path = project / ".srt1" / "foundry" / "forge_specification.draft.json"
        brief_path = project / ".srt1" / "project_brief.json"
        draft = self._read_object(draft_path)
        brief = self._read_object(brief_path)
        if draft.get("status") == "activated" and (project / ".forge" / "forge.json").is_file():
            return {
                "status": "activated",
                "spec_ref": draft.get("forge_spec_ref"),
                "already_active": True,
            }
        if draft.get("status") != "draft" or draft.get("owner_approved") is not False:
            raise ForgeActivationError("Only an unapproved Project Foundry draft can be activated")
        capabilities = draft.get("capabilities")
        if not isinstance(capabilities, list) or not capabilities:
            raise ForgeActivationError("The Forge draft contains no capabilities to approve")
        if (project / ".forge" / "forge.json").exists():
            raise ForgeActivationError("The project already contains Forge state not created by this activation")

        forge_dir = project / ".forge"
        forge_path = forge_dir / "forge.py"
        try:
            forge_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.trusted_forge_path, forge_path)
            self._run(forge_path, project, [
                "adopt", "--name", project.name,
                "--idea", str(brief.get("idea") or ""),
                "--builder", "SRT-1 Project Foundry", "--strict", "--require-audit",
            ])
            for capability in capabilities:
                if not isinstance(capability, dict) or not str(capability.get("statement") or "").strip():
                    raise ForgeActivationError("The Forge draft contains an invalid capability")
                draft_origin = str(capability.get("origin") or "intent")
                forge_origin = draft_origin if draft_origin in {"intent", "claimed", "observed"} else "intent"
                args = [
                    "cap-add", str(capability["statement"]),
                    "--origin", forge_origin,
                    "--evidence", "Owner reviewed and activated this Project Foundry draft.",
                ]
                if capability.get("required", True):
                    args.append("--required")
                self._run(forge_path, project, args)

            status_output = self._run(forge_path, project, ["status"])
            match = re.search(r"spec ref:\s*([0-9a-f]{12})", status_output, re.IGNORECASE)
            if not match:
                raise ForgeActivationError("Forge did not return the specification reference")
            spec_ref = match.group(1).lower()
            self._run(forge_path, project, [
                "ack", "spec", spec_ref,
                "--note", "Founder reviewed and activated the Project Foundry specification.",
                "--by", "project_owner",
            ])
            self._run(forge_path, project, ["install", "--ci", "none"])
        except Exception:
            shutil.rmtree(forge_dir, ignore_errors=True)
            raise

        draft.update({
            "status": "activated",
            "owner_approved": True,
            "requires_owner_approval": False,
            "forge_spec_ref": spec_ref,
            "activated_at": datetime.now(timezone.utc).isoformat(),
        })
        temporary = draft_path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(draft, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        os.replace(temporary, draft_path)
        return {
            "status": "activated",
            "spec_ref": spec_ref,
            "owner_approved": True,
            "already_active": False,
        }


__all__ = ["ForgeActivationError", "ForgeProjectActivator"]
