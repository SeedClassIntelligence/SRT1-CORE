"""Seed Signature bridge for Custody Core's detached attestation contract.

This module constructs signing inputs and verifies the authority response.  It
never owns, imports, or handles a Seed Signature private key.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re
from typing import Any, Callable, Dict


ATTESTATION_FORMAT = "custody-core.attestation.v1"
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
CLAIM = re.compile(r"^[a-z][a-z0-9_.-]{0,63}$")
ISSUED_AT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


@dataclass(frozen=True)
class CustodyAttestationStatement:
    authority_id: str
    work_session_id: str
    claim: str
    subject_commit: str
    payload: Dict[str, Any]
    issued_at: str

    def __post_init__(self) -> None:
        if not UUID.fullmatch(self.authority_id) or not UUID.fullmatch(self.work_session_id):
            raise ValueError("authority_id and work_session_id must be lowercase UUIDs")
        if not CLAIM.fullmatch(self.claim):
            raise ValueError("claim is not valid for Custody Core")
        if not COMMIT.fullmatch(self.subject_commit):
            raise ValueError("subject_commit must be a full lowercase Git commit id")
        if not isinstance(self.payload, dict):
            raise ValueError("payload must be a JSON object")
        if not ISSUED_AT.fullmatch(self.issued_at):
            raise ValueError("issued_at must be UTC with whole seconds")

    def payload_json(self) -> str:
        return canonical_json(self.payload)

    def payload_sha256(self) -> str:
        return hashlib.sha256(self.payload_json().encode("utf-8")).hexdigest()

    def signing_input(self) -> str:
        return canonical_json({
            "format": ATTESTATION_FORMAT,
            "authority_id": self.authority_id,
            "work_session_id": self.work_session_id,
            "claim": self.claim,
            "subject_commit": self.subject_commit,
            "payload_sha256": self.payload_sha256(),
            "issued_at": self.issued_at,
        })

    def custody_submission(self, algorithm: str, signature: str) -> Dict[str, Any]:
        return {
            "authority_id": self.authority_id,
            "claim": self.claim,
            "subject_commit": self.subject_commit,
            "payload": self.payload,
            "issued_at": self.issued_at,
            "signature": {"algorithm": algorithm, "value": signature},
        }


AuthoritySigner = Callable[[Dict[str, Any]], Dict[str, Any]]


class SeedSignatureCustodyBridge:
    """Request a detached signature and produce a Custody-ready submission."""

    def __init__(self, authority_signer: AuthoritySigner):
        self._authority_signer = authority_signer

    def create_attestation(self, statement: CustodyAttestationStatement) -> Dict[str, Any]:
        signing_input = statement.signing_input()
        digest = hashlib.sha256(signing_input.encode("utf-8")).hexdigest()
        request = {
            "purpose": ATTESTATION_FORMAT,
            "authority_id": statement.authority_id,
            "signing_input": signing_input,
            "signing_input_sha256": digest,
            "encoding": "utf-8",
            "accepted_algorithms": ["Ed25519", "ES256"],
        }
        try:
            response = self._authority_signer(request)
        except Exception as exc:
            return {"status": "signing_failed", "error_type": type(exc).__name__}
        if not isinstance(response, dict):
            return {"status": "signing_failed", "reason": "invalid_authority_response"}
        algorithm = response.get("algorithm")
        signature = response.get("signature")
        signature_id = response.get("signature_id")
        if (
            algorithm not in {"Ed25519", "ES256"}
            or not isinstance(signature, str) or not signature
            or not isinstance(signature_id, str) or not signature_id
            or response.get("authority_id") != statement.authority_id
            or response.get("signed_input_sha256") != digest
            or not HEX64.fullmatch(str(response.get("signed_input_sha256", "")))
        ):
            return {"status": "signing_failed", "reason": "authority_response_mismatch"}
        return {
            "status": "signed",
            "custody_submission": statement.custody_submission(algorithm, signature),
            "seed_signature_receipt": {
                "signature_id": signature_id,
                "authority_id": statement.authority_id,
                "algorithm": algorithm,
                "signed_input_sha256": digest,
            },
        }
