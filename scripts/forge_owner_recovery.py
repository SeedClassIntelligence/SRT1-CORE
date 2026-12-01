"""Controlled Forge owner-key recovery with an explicit trust-epoch break.

This is deliberately outside ``.forge/forge.py``.  Recovery must not weaken or
silently rewrite the enforcement program it is recovering access to.
"""

from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import os
import re
import sys
from pathlib import Path


KEY_ENV = "FORGE_RECOVERY_NEW_OWNER_KEY"


def load_forge(project: Path):
    path = project / ".forge" / "forge.py"
    spec = importlib.util.spec_from_file_location("srt1_recovery_forge", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load Forge from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def recover(project: Path, expected_fingerprint: str, reason: str) -> dict:
    forge = load_forge(project)
    problems = forge.tamper_problems(project)
    if problems:
        raise RuntimeError("Recovery refused: " + problems[0])

    state = forge.load(project)
    if not state.get("strict"):
        raise RuntimeError("Recovery is only valid for a strict Forge project.")

    current_fingerprint = (state.get("keys") or {}).get("owner")
    if current_fingerprint != expected_fingerprint:
        raise RuntimeError(
            f"Recovery refused: registered owner fingerprint is {current_fingerprint!r}, "
            f"not the expected {expected_fingerprint!r}."
        )

    new_key = os.environ.get(KEY_ENV, "").strip()
    if not re.fullmatch(r"[0-9a-fA-F]{64}", new_key):
        raise RuntimeError(f"{KEY_ENV} must contain a newly generated 64-hex key.")
    new_key = new_key.lower()
    new_fingerprint = forge.fingerprint(new_key)
    if new_fingerprint == current_fingerprint:
        raise RuntimeError("Recovery refused: the new key has the same fingerprint as the lost key.")

    previous_registration = copy.deepcopy((state.get("key_regs") or {}).get("owner"))
    previous_acks = copy.deepcopy(state.get("acks") or [])
    prior_state_sha = forge.state_sha(state)
    recovered_at = forge.now()
    epochs = state.setdefault("owner_trust_epochs", [])
    epoch_number = len(epochs) + 1
    record = {
        "epoch": epoch_number,
        "at": recovered_at,
        "prior_owner_fingerprint": current_fingerprint,
        "new_owner_fingerprint": new_fingerprint,
        "reason": reason,
        "continuity": "broken-lost-owner-key",
        "prior_key_signature_available": False,
        "authority": "founder-authorized-local-recovery",
        "prior_state_sha": prior_state_sha,
        "retired_ack_count": len(previous_acks),
    }
    payload = {
        "p": state["name"],
        "kind": "owner-key-recovery",
        **record,
    }
    record["new_key_self_attestation"] = forge.sign(new_key, payload)
    epochs.append(record)

    state.setdefault("retired_owner_keys", []).append(
        {
            "fp": current_fingerprint,
            "registration": previous_registration,
            "retired_at": recovered_at,
            "reason": reason,
            "status": "lost-key-invalid-for-future-decisions",
        }
    )
    if previous_acks:
        state.setdefault("retired_owner_acks", []).append(
            {
                "epoch": epoch_number,
                "retired_at": recovered_at,
                "acks": previous_acks,
            }
        )
    state["acks"] = []
    forge.register_owner(state, new_key)
    forge.save(
        project,
        state,
        cmd="owner-key-recovery",
        detail=(
            f"trust epoch {epoch_number}; lost owner {current_fingerprint} retired; "
            f"new owner {new_fingerprint}; cryptographic continuity explicitly broken"
        ),
    )
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=".")
    parser.add_argument("--expected-fingerprint", required=True)
    parser.add_argument("--reason", required=True)
    args = parser.parse_args()
    try:
        record = recover(
            Path(args.project).resolve(),
            args.expected_fingerprint.strip().lower(),
            args.reason.strip(),
        )
    except Exception as exc:
        print(f"recovery failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({k: v for k, v in record.items() if k != "new_key_self_attestation"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
