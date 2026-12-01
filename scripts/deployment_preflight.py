#!/usr/bin/env python3
"""Fail-fast deployment contract for the SRT-1 runtime."""

import argparse
import json
import os
from pathlib import Path
from urllib.parse import urlparse


STRIPE_KEYS = (
    "SRT1_STRIPE_SECRET_KEY",
    "SRT1_STRIPE_WEBHOOK_SECRET",
    "SRT1_STRIPE_PRO_PRICE_ID",
    "SRT1_STRIPE_ENTERPRISE_PRICE_ID",
)


def evaluate_environment(environment=None):
    env = dict(os.environ if environment is None else environment)
    errors = []
    warnings = []
    mode = str(env.get("SRT1_DEPLOYMENT_MODE") or "development").lower()
    repo_path = Path(env.get("SRT1_REPO_PATH") or ".").expanduser()
    data_path = Path(env.get("SRT1_DATA_DIR") or (repo_path / ".srt1")).expanduser()

    if not repo_path.is_dir():
        errors.append("SRT1_REPO_PATH must identify the mounted repository directory")
    elif not os.access(repo_path, os.R_OK | os.W_OK):
        errors.append("SRT1_REPO_PATH must be readable and writable for manifest and WorkCell state")
    if not data_path.is_dir():
        errors.append("SRT1_DATA_DIR must exist on a persistent mounted volume")
    elif not os.access(data_path, os.R_OK | os.W_OK):
        errors.append("SRT1_DATA_DIR must be readable and writable")

    try:
        port = int(env.get("PORT") or "7486")
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        port = None
        errors.append("PORT must be an integer from 1 through 65535")

    public_url = str(env.get("SRT1_PUBLIC_URL") or "").strip()
    parsed_public_url = urlparse(public_url)
    auth_secret = str(env.get("SRT1_AUTH_SECRET") or "")
    if mode == "production":
        if len(auth_secret) < 32:
            errors.append("SRT1_AUTH_SECRET must be a durable secret of at least 32 characters")
        if parsed_public_url.scheme != "https" or not parsed_public_url.netloc:
            errors.append("SRT1_PUBLIC_URL must use HTTPS in production")

    configured_stripe = [key for key in STRIPE_KEYS if env.get(key)]
    if configured_stripe and len(configured_stripe) != len(STRIPE_KEYS):
        missing = [key for key in STRIPE_KEYS if not env.get(key)]
        errors.append("Stripe configuration is partial; missing " + ", ".join(missing))
    elif not configured_stripe:
        warnings.append("Stripe billing is disabled; the deployment remains fail-closed to Core")

    authority_values = [env.get("SRT1_AUTHORITY_ENDPOINT"), env.get("SRT1_AUTHORITY_API_KEY")]
    if any(authority_values) and not all(authority_values):
        errors.append("Seed Signature authority configuration is partial")
    elif not any(authority_values):
        warnings.append("External Seed Signature authority is not configured")

    return {
        "ready": not errors,
        "mode": mode,
        "repo_path": str(repo_path.resolve()) if repo_path.exists() else str(repo_path),
        "data_path": str(data_path.resolve()) if data_path.exists() else str(data_path),
        "port": port,
        "stripe_enabled": len(configured_stripe) == len(STRIPE_KEYS),
        "errors": errors,
        "warnings": warnings,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate SRT-1 deployment configuration")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()
    result = evaluate_environment()
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("SRT-1 deployment preflight: " + ("READY" if result["ready"] else "BLOCKED"))
        for warning in result["warnings"]:
            print("WARNING: " + warning)
        for error in result["errors"]:
            print("ERROR: " + error)
    raise SystemExit(0 if result["ready"] else 1)


if __name__ == "__main__":
    main()
