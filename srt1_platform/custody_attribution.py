"""Recoverable attribution for accepted Custody commits."""
import hashlib
import json
import os
import re
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from uuid import UUID
from .custody import external_signer


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def statement(session, body):
    return canonical(dict(format="custody-core.attestation.v1", authority_id=body["authority_id"],
                          work_session_id=session, claim=body["claim"], subject_commit=body["subject_commit"],
                          payload_sha256=hashlib.sha256(canonical(body["payload"])).hexdigest(), issued_at=body["issued_at"]))


def check_receipt(session, body, posted, readback):
    receipt = posted["receipt"]
    expected = dict(contract="commit-attribution-submission/1", attestation_id=str(UUID(posted["id"])),
                    work_session_id=session, authority_id=body["authority_id"], claim="commit.attribution",
                    subject_commit=body["subject_commit"], recorded_at=posted["recorded_at"],
                    statement_sha256=hashlib.sha256(statement(session, body)).hexdigest())
    if any(receipt.get(k) != v for k,v in expected.items()) or readback["session_id"] != session:
        raise ValueError("Custody receipt mismatch")
    row = next((r for r in readback["attestations"] if r["id"] == expected["attestation_id"]), {})
    for item in (posted, row):
        if (item.get("authority", {}).get("id") != body["authority_id"]
                or item.get("recorded_at") != expected["recorded_at"]
                or item.get("payload_sha256") != hashlib.sha256(canonical(body["payload"])).hexdigest()
                or any(item.get(k) != body[k] for k in ("claim","subject_commit","issued_at","payload","signature"))):
            raise ValueError("Custody readback mismatch")
    return receipt


def publish_record(client, record, save):
    if not client.supports_attribution():
        return False
    accepted = record["accepted"]
    if record.get("signature", {}).get("receipt", {}).get("kind") == "delegated_service_attestation":
        from .custody_bridge import submission
        body = submission(accepted, record["signature"])
        if "submission" in record and record["submission"] != body:
            raise ValueError("Stored Custody submission differs from verified receipt")
        record["submission"] = body
        save(record)
        return client.publish_attribution(accepted["session_id"], body)
    if "submission" not in record:
        signer = external_signer("SRT1_ATTRIBUTION_SIGNER", "custody-core.attestation.v1")
        if not signer:
            raise ValueError("Detached authority signer unavailable")
        signature = record["signature"]
        body = dict(authority_id=str(UUID(os.environ["SRT1_ATTRIBUTION_AUTHORITY_ID"])), claim="commit.attribution",
                    subject_commit=accepted["commit"], issued_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    payload={"seed_record_sha256": hashlib.sha256(canonical(signature)).hexdigest(),
                             "seed_signature_id": signature["seed_signature"]["signature_id"]})
        value = signer(statement(accepted["session_id"], body))
        body["signature"] = {"algorithm": "Ed25519", "value": value}
        record["submission"] = body
        save(record)
    return client.publish_attribution(accepted["session_id"], record["submission"])


def reconcile_commit(accepted, previous, sign, verify, save, publish, *, publish_record_callback=None):
    record = dict(previous or {"accepted": accepted})
    if record.get("accepted") != accepted:
        return {"status": "identity_mismatch"}
    stage = "signing"
    try:
        if not record.get("signature"):
            record["signature"] = sign(accepted)
            if not record["signature"]:
                raise ValueError("Missing signature")
            stage = "storage"
            record["status"] = "awaiting_verification"
            save(record)
        stage = "verification"
        if not verify(accepted, record["signature"]):
            raise ValueError("Unverified signature")
        if record.get("status") == "verified":
            return record
        stage = "submission"
        receipt = publish_record_callback(record, save) if publish_record_callback else publish(accepted, record["signature"])
        if not receipt:
            raise ValueError("Publication pending")
        if isinstance(receipt, dict):
            record["receipt"] = receipt
        record["status"] = "verified"
        stage = "storage"
        save(record)
    except Exception:
        record["status"] = stage + "_pending"
        if stage != "storage":
            try:
                save(record)
            except Exception:
                record["status"] = "storage_pending"
    return record


def scan_execution(repo, client, authority, execution, report):
    session = execution.custody_authorization["authorization_id"]
    seed = execution.queue_seed_id
    decision = client.read_decision(session, seed, execution.workcell_id)
    if decision.get("session_id") != session:
        report("discovery_pending", {})
        return
    entries = client.session_resource(session, "commits")
    if entries.get("session_id") != session or not isinstance(entries.get("commits"), list):
        raise ValueError("Custody commit list unavailable")
    path = Path(repo) / ".srt1" / "attribution.sqlite3"
    statuses = {}
    def sign(accepted):
        if os.environ.get("SRT1_ATTRIBUTION_BRIDGE_ORIGIN"):
            from .custody_bridge import request_signature
            return request_signature(accepted)
        issued = authority.sign(accepted, operation_type="commit.attribution", require_authority=True)
        if not issued.authority_issued or issued.status != "signed":
            raise ValueError("Authority unavailable")
        return issued.to_dict()
    def verify(accepted, record):
        if record.get("receipt", {}).get("kind") == "delegated_service_attestation":
            from .custody_bridge import submission
            submission(accepted, record)
            return True
        import base64
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        envelope = record.get("seed_signature") or {}
        fields = ("signature_id", "operation_type", "timestamp", "content_hash", "previous_signature",
                  "chain_position", "creator_id", "content_type", "perceptual_hash", "semantic_hash",
                  "parent_signature", "wallet_id")
        digest = hashlib.sha256(json.dumps(accepted, sort_keys=True).encode()).hexdigest()
        if envelope.get("content_hash") != digest or envelope.get("operation_type") != "commit.attribution":
            return False
        pub = base64.b64decode(os.environ["SRT1_ATTRIBUTION_PUBLIC_KEY_B64"], validate=True)
        message = json.dumps({k: envelope.get(k) for k in fields}, sort_keys=True).encode()
        Ed25519PublicKey.from_public_bytes(pub).verify(base64.b64decode(envelope["digital_signature"], validate=True), message)
        return True
    for entry in entries["commits"]:
        commit = entry["real_sha"]
        if not re.fullmatch("[a-f0-9]{40}", commit):
            raise ValueError("Invalid accepted commit")
        accepted = dict(session_id=session, commit=commit, workcell_id=execution.workcell_id,
                        queue_seed_id=seed, project_id=os.environ["SRT1_CUSTODY_PROJECT_ID"],
                        repository_id=os.environ["SRT1_CUSTODY_REPOSITORY_ID"],
                        sponsor_id=os.environ["SRT1_CUSTODY_SPONSOR_ID"],
                        principal_id=os.environ["SRT1_CUSTODY_PRINCIPAL_ID"])
        try:
            from contextlib import closing
            with closing(sqlite3.connect(path, timeout=20)) as db:
                db.execute("CREATE TABLE IF NOT EXISTS attribution(session TEXT, commit_sha TEXT, record TEXT NOT NULL, PRIMARY KEY(session,commit_sha))")
                db.execute("BEGIN IMMEDIATE")
                row = db.execute("SELECT record FROM attribution WHERE session=? AND commit_sha=?", (session,commit)).fetchone()
                def save(record):
                    db.execute("INSERT OR REPLACE INTO attribution VALUES(?,?,?)",(session,commit,json.dumps(record)))
                    db.commit()
                result = reconcile_commit(accepted, json.loads(row[0]) if row else None,
                                          sign, verify, save, None,
                                          publish_record_callback=lambda record, persist: publish_record(client, record, persist))
                statuses[commit] = result["status"]
        except (sqlite3.Error, OSError, ValueError):
            statuses[commit] = "storage_pending"
        report("checked", dict(statuses))
    report("checked", statuses)
