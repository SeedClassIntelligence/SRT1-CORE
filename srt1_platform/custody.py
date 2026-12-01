"""Public SRT-1 boundary for an independently deployed Custody Core service.

This module does not own GitHub credentials, Custody sessions, doors, or
agreements. It translates WorkCell requests into Custody v2 sessions and
uses an external machine signer for short-lived assertions.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import base64
import json
import os
import re
import time
import subprocess
import tempfile
from urllib.parse import urlsplit
from typing import Any, Callable, Dict, List, Optional
from uuid import UUID, uuid4
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, "Redirect refused", headers, fp)


Transport = Callable[[str, float], Dict[str, Any]]
PostTransport = Callable[[str, bytes, Dict[str, str], float], Dict[str, Any]]
SystemSigner = Callable[[bytes], str]


def custody_system_signer_from_environment() -> Optional[SystemSigner]:
    """Return the external system-attestation signer; never load a private key."""
    return external_signer("SRT1_CUSTODY_SIGNER", "srt1_custody_system_attestation_v1")


def external_signer(prefix, purpose):
    endpoint = os.getenv(prefix + "_ENDPOINT", "").strip()
    api_key = os.getenv(prefix + "_API_KEY", "").strip()
    if not endpoint or not api_key or not (endpoint.startswith("https://") or endpoint.startswith("http://127.0.0.1:")):
        return None

    def sign(message: bytes) -> str:
        payload = json.dumps({
            "purpose": purpose,
            "message_base64": base64.b64encode(message).decode("ascii"),
        }, separators=(",", ":")).encode("utf-8")
        request = Request(endpoint, data=payload, method="POST", headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "SRT-1-Custody-Signer/1",
        })
        with build_opener(_NoRedirect).open(request, timeout=5.0) as response:
            result = json.loads(response.read().decode("utf-8"))
        signature = result.get("signature") if isinstance(result, dict) else None
        if not isinstance(signature, str) or not signature.strip():
            raise ValueError("Signer returned no signature")
        return signature

    return sign


@dataclass(frozen=True)
class CustodyAuthorizationContract:
    project_id: str
    queue_seed_id: str
    workcell_id: str
    repository: str
    base_commit: str
    allowed_paths: List[str]
    prohibited_paths: List[str]
    branch_prefix: str
    executor_identity: str
    access: str
    expires_at: str
    forge_specification_hash: str
    acceptance_criteria_hash: str
    creator_authorization_checkpoint: str
    repository_id: str = ""
    sponsor_id: str = ""
    objective: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class CustodyClient:
    """Fail-closed bridge to Custody's signed, creator-approved access flow.

    The injected signer attests that SRT-1 emitted the request. It is never a
    creator signature and cannot approve or open a Custody door.
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: float = 45.0,
        transport: Optional[Transport] = None,
        post_transport: Optional[PostTransport] = None,
        system_signer: Optional[SystemSigner] = None,
    ):
        self.base_url = (base_url or "").strip().rstrip("/")
        self.timeout = timeout
        self._transport = transport or self._get_json
        self._post_transport = post_transport or self._post_json
        self._system_signer = system_signer

    @classmethod
    def from_environment(cls) -> "CustodyClient":
        return cls(
            base_url=os.getenv("SRT1_CUSTODY_URL", ""),
            system_signer=custody_system_signer_from_environment(),
        )

    @staticmethod
    def _get_json(url: str, timeout: float) -> Dict[str, Any]:
        request = Request(url, headers={"Accept": "application/json", "User-Agent": "SRT-1-Custody-Bridge/1"})
        with build_opener(_NoRedirect).open(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    @staticmethod
    def _post_json(url: str, body: bytes, headers: Dict[str, str], timeout: float) -> Dict[str, Any]:
        request = Request(url, data=body, method="POST", headers=headers)
        with build_opener(_NoRedirect).open(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    @staticmethod
    def _canonical_body(contract: CustodyAuthorizationContract) -> bytes:
        return json.dumps(
            contract.to_dict(), sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")

    @staticmethod
    def _uuid(value: str) -> str:
        return str(UUID(value))

    @staticmethod
    def _safe_url(value: str) -> bool:
        parsed = urlsplit(value)
        return bool(parsed.hostname and not parsed.username and not parsed.password
                    and not parsed.query and not parsed.fragment
                    and (parsed.scheme == "https" or
                         (parsed.scheme == "http" and parsed.hostname in {"127.0.0.1", "localhost", "::1"})))

    @staticmethod
    def _scope(paths: List[str]) -> List[str]:
        result = []
        for path in paths:
            # WorkCell paths are literal. Reject glob syntax rather than widening it.
            path = path.replace("\\", "/")
            if (not path or path.startswith("/") or any(c in path for c in "*?[]{}!:") or any(ord(c) < 32 for c in path)
                    or any(p in {".", "..", ""} for p in path.rstrip("/").split("/"))):
                raise ValueError("Unsupported WorkCell path")
            result.append(path + "**" if path.endswith("/") else path)
        return result

    def _assertion(self, principal, kid, algorithm):
        now = int(time.time())
        encode = lambda value: base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode()).rstrip(b"=").decode()
        message = (encode({"alg": algorithm, "typ": "JWT", "kid": kid}) + "." +
                   encode({"iss": principal, "sub": principal, "aud": "custody-core",
                           "iat": now, "exp": now + 60, "jti": str(uuid4())})).encode()
        signature = self._system_signer(message)
        if not isinstance(signature, str) or not re.fullmatch(r"[A-Za-z0-9_-]{86}", signature):
            raise ValueError("Invalid detached machine signature")
        if len(base64.urlsafe_b64decode(signature + "==")) != 64:
            raise ValueError("Invalid detached machine signature size")
        return message.decode() + "." + signature

    @staticmethod
    def _read_json(url, headers, timeout):
        with build_opener(_NoRedirect).open(Request(url, headers=headers), timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))

    def publish_attribution(self, session, body):
        from .custody_attribution import canonical, check_receipt
        if not self._safe_url(self.base_url):
            raise ValueError("Invalid Custody URL")
        resource = self.base_url + "/api/v2/work-sessions/" + self._uuid(session) + "/attestations"
        def headers():
            algorithm = os.environ["SRT1_CUSTODY_ALGORITHM"]
            if algorithm not in {"EdDSA", "ES256"}:
                raise ValueError("Invalid principal algorithm")
            assertion = self._assertion(self._uuid(os.environ["SRT1_CUSTODY_PRINCIPAL_ID"]),
                                        self._uuid(os.environ["SRT1_CUSTODY_KEY_ID"]), algorithm)
            return {"Authorization": "Bearer " + assertion, "Content-Type": "application/json"}
        posted = self._post_transport(resource, canonical(body), headers(), self.timeout)
        readback = self._read_json(resource + "?commit=" + body["subject_commit"], headers(), self.timeout)
        return check_receipt(session, body, posted, readback)

    def supports_attribution(self):
        if not self._safe_url(self.base_url):
            return False
        spec = self._transport(self.base_url + "/api/v2/openapi.json", self.timeout)
        route = "/api/v2/work-sessions/{id}/attestations"
        contract = spec.get("info", {}).get("x-custody-contracts", {}).get("commit-attribution-submission", {})
        return (contract.get("version") == "1" and contract.get("scope") == "attestations:submit"
                and contract.get("claim") == "commit.attribution" and contract.get("route") == "POST " + route
                and "post" in spec.get("paths", {}).get(route, {}))

    def session_resource(self, session, name):
        if name != "commits" or not self._safe_url(self.base_url):
            raise ValueError("Invalid Custody resource")
        algorithm = os.environ["SRT1_CUSTODY_ALGORITHM"]
        if algorithm not in {"EdDSA", "ES256"}:
            raise ValueError("Invalid machine algorithm")
        assertion = self._assertion(self._uuid(os.environ["SRT1_CUSTODY_PRINCIPAL_ID"]),
                                    self._uuid(os.environ["SRT1_CUSTODY_KEY_ID"]), algorithm)
        return self._read_json(self.base_url + "/api/v2/work-sessions/" + self._uuid(session) + "/" + name,
                               {"Authorization": "Bearer " + assertion, "Accept": "application/json"}, self.timeout)

    def read_decision(self, session_id, seed_id, workcell_id, *, include_access=False):
        unavailable = {"status": "unavailable"}
        try:
            if not self._safe_url(self.base_url) or not seed_id or not workcell_id:
                return unavailable
            session_id = self._uuid(session_id)
            def mapped(name):
                return self._uuid(os.environ["SRT1_CUSTODY_" + name])
            principal = mapped("PRINCIPAL_ID")
            algorithm = os.environ["SRT1_CUSTODY_ALGORITHM"]
            if algorithm not in {"EdDSA", "ES256"}:
                return unavailable
            assertion = self._assertion(principal, mapped("KEY_ID"), algorithm)
            row = self._read_json(self.base_url + "/api/v2/work-sessions/" + session_id,
                                  {"Authorization": "Bearer " + assertion, "Accept": "application/json"},
                                  self.timeout)["work_session"]
            context = row["external_context"]
            sponsor = mapped("SPONSOR_ID")
            if (row["id"] != session_id or row["project_id"] != mapped("PROJECT_ID")
                    or row["repository_id"] != mapped("REPOSITORY_ID") or row["sponsor_id"] != sponsor
                    or row["requested_by"]["principal_id"] != principal
                    or context["namespace"] != "com.seedclass.srt1"
                    or context["context"]["queue_seed_id"] != seed_id
                    or context["context"]["workcell_id"] != workcell_id):
                return unavailable
            status = {"requested": "pending", "rejected": "denied", "closed": "revoked",
                      "approved": "approved", "active": "active", "provisioning": "provisioning",
                      "awaiting_evidence": "awaiting_evidence", "completed": "completed",
                      "expired": "expired"}[row["status"]]
            if status in {"approved", "provisioning", "active", "awaiting_evidence"}:
                if row["approved_by"] != "creator:" + sponsor or not row["approved_at"]:
                    return unavailable
            expiry = datetime.fromisoformat(row["expires_at"].replace("Z", "+00:00"))
            if status not in {"denied", "revoked", "completed"} and expiry <= datetime.now(timezone.utc):
                status = "expired"
            decision = {"status": status, "session_id": session_id}
            if include_access:
                decision["access"] = row["access"]
            return decision
        except Exception:
            # A failed signer, transport or contract check supplies no decision.
            return unavailable

    def workspace_action(self, session_id, seed_id, workcell_id, action, git):
        """Read the scoped gateway view without retaining a checkout or credential."""
        unavailable = {"status": "blocked", "error": "Custody could not verify workspace access."}
        try:
            decision = self.read_decision(session_id, seed_id, workcell_id, include_access=True)
            status = decision["status"]
            closing = action == "end-access"
            if closing and status == "revoked":
                return {"status": "revoked"}
            if status not in ({"approved", "active", "provisioning", "awaiting_evidence", "pending"}
                              if closing else {"approved", "active"}):
                return unavailable
            access = decision["access"]
            if access["repository"] != "read" or access["allowed_write_paths"] != []:
                return unavailable
            if not closing and (action != "open-readonly" or not git):
                return unavailable
            assertion = self._assertion(self._uuid(os.environ["SRT1_CUSTODY_PRINCIPAL_ID"]),
                                        self._uuid(os.environ["SRT1_CUSTODY_KEY_ID"]),
                                        os.environ["SRT1_CUSTODY_ALGORITHM"])
            endpoint = self.base_url + "/api/v2/work-sessions/" + self._uuid(session_id)
            receipt = self._post_transport(endpoint + ("/close" if closing else "/credential"), b"{}",
                                          {"Authorization": "Bearer " + assertion,
                                           "Content-Type": "application/json"}, self.timeout)
            if closing:
                result = self.read_decision(session_id, seed_id, workcell_id)
                return result if result["status"] == "revoked" else unavailable
            if receipt["session_id"] != session_id or receipt["read_only"] is not True:
                return unavailable
            url = receipt["git_url"]
            prefix = self.base_url + "/git/sessions/" + session_id + "/"
            if not url.startswith(prefix) or not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*[.]git", url[len(prefix):]):
                return unavailable
            token = receipt["credential"]["token"]
            header = base64.b64encode(("session:" + token).encode()).decode()
            with tempfile.TemporaryDirectory(prefix="srt1-custody-") as folder:
                env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
                env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0",
                           GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="http.extraHeader",
                           GIT_CONFIG_VALUE_0="Authorization: Basic " + header)
                def run(*args):
                    return subprocess.check_output([git, *args], cwd=folder, env=env,
                                                   stderr=subprocess.DEVNULL, timeout=self.timeout)
                run("-c", "http.followRedirects=false", "clone", "--bare", "--depth=1", "--", url, "view")
                if run("-C", "view", "rev-parse", "HEAD").decode().strip() != receipt["view"]["commit"]:
                    return unavailable
                entries = run("-C", "view", "ls-tree", "-rlz", "HEAD").split(b"\x00")
                files = []
                remaining = 1024 * 1024
                for entry in filter(None, entries):
                    meta, name = entry.split(b"\t", 1)
                    mode, kind, oid, size = meta.split()
                    if kind != b"blob" or mode not in {b"100644", b"100755"}:
                        continue
                    path = name.decode("utf8")
                    content = None
                    if int(size) <= min(remaining, 128 * 1024):
                        data = run("-C", "view", "cat-file", "blob", oid.decode("ascii"))
                        remaining -= len(data)
                        if b"\x00" not in data:
                            content = data.decode("utf8", errors="replace")
                    files.append({"path": path, "text": content})
            if self.read_decision(session_id, seed_id, workcell_id)["status"] != "active":
                return unavailable
            return {"status": "active", "files": files}
        except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
            return unavailable

    def request_authorization(self, contract: CustodyAuthorizationContract, *,
                              request_id: Optional[str] = None,
                              issued_at: Optional[str] = None) -> Dict[str, Any]:
        """Request a v2 session using a short-lived machine assertion."""
        result = {"submitted": False, "creator_approval_required": True}
        if not self.base_url:
            return {**result, "status": "not_configured"}
        if self._system_signer is None:
            return {**result, "status": "signer_not_configured"}
        try:
            if not self._safe_url(self.base_url):
                raise ValueError("Unsafe Custody URL")
            principal = self._uuid(os.environ.get("SRT1_CUSTODY_PRINCIPAL_ID", ""))
            kid = self._uuid(os.environ.get("SRT1_CUSTODY_KEY_ID", ""))
            algorithm = os.environ.get("SRT1_CUSTODY_ALGORITHM", "")
            if algorithm not in {"EdDSA", "ES256"}:
                raise ValueError("Unsupported machine algorithm")
            project = self._uuid(contract.project_id)
            repository = self._uuid(contract.repository_id)
            sponsor = self._uuid(contract.sponsor_id)
            expires = datetime.fromisoformat(contract.expires_at.replace("Z", "+00:00"))
            ttl = int((expires - datetime.now(timezone.utc)).total_seconds())
            if not 60 <= ttl <= 86400 or not re.fullmatch(r"[0-9a-f]{40}", contract.base_commit):
                raise ValueError("Invalid commit or expiry")
            if contract.access not in {"read", "write"} or not contract.objective.strip():
                raise ValueError("Invalid access or objective")
            reads = self._scope(contract.allowed_paths)
            if not reads:
                raise ValueError("Empty scope")
            payload = {
                "project_id": project, "repository_id": repository,
                "executor": {"type": "ai_assistant", "display_name": contract.executor_identity},
                "sponsor": {"type": "creator", "id": sponsor},
                "objective": contract.objective, "base_commit": contract.base_commit,
                "access": {"repository": "read_and_push" if contract.access == "write" else "read",
                           "allowed_read_paths": reads,
                           "allowed_write_paths": reads if contract.access == "write" else [],
                           "prohibited_paths": self._scope(contract.prohibited_paths)},
                "expires_in_seconds": ttl,
                "external_context": {"namespace": "com.seedclass.srt1", "context": {
                    "queue_seed_id": contract.queue_seed_id, "workcell_id": contract.workcell_id,
                    "forge_specification_hash": contract.forge_specification_hash,
                    "acceptance_criteria_hash": contract.acceptance_criteria_hash}},
            }
        except (ValueError, TypeError, AttributeError):
            return {**result, "status": "blocked", "error": "Custody identity, mapping, scope, or expiry is invalid."}
        try:
            assertion = self._assertion(principal, kid, algorithm)
        except Exception as exc:
            return {**result, "status": "signing_failed", "error_type": type(exc).__name__}
        # Custody starts its TTL on receipt. Reserve the transport timeout so
        # the requested deadline still bounds the resulting session.
        remaining = int((expires - datetime.now(timezone.utc)).total_seconds())
        payload["expires_in_seconds"] = min(ttl, remaining - int(self.timeout) - 1)
        if payload["expires_in_seconds"] < 60:
            return {**result, "status": "blocked",
                    "error": "Choose an expiry at least one minute beyond the request timeout."}
        request_id = request_id or str(uuid4())
        try:
            response = self._post_transport(self.base_url + "/api/v2/work-sessions",
                json.dumps(payload, separators=(",", ":")).encode(),
                {"Content-Type": "application/json", "Accept": "application/json",
                 "Authorization": "Bearer " + assertion}, self.timeout)
        except (HTTPError, URLError, OSError, ValueError, TimeoutError) as exc:
            return {**result, "status": "unavailable", "request_id": request_id,
                    "submission_uncertain": True, "error_type": type(exc).__name__}
        try:
            session = self._uuid(response["session_id"])
            response_expiry = datetime.fromisoformat(response["expires_at"].replace("Z", "+00:00"))
            pending = (datetime.now(timezone.utc) < response_expiry <= expires
                       and response["status"] == "requested" and response["requires_approval"] is True
                       and response["sponsor_id"] == sponsor
                       and response["branch_prefix"] == "session/" + session + "/"
                       and bool(re.fullmatch(r"[0-9a-f]{64}", response["event_hash"])))
        except (KeyError, ValueError, TypeError, AttributeError):
            pending = False
        if not pending:
            return {**result, "status": "invalid_response", "request_id": request_id,
                    "submission_uncertain": True}
        return {**result, "status": "pending_creator_approval", "submitted": True,
                "request_id": request_id, "authorization_id": session, "session_id": session}

    def status(self) -> Dict[str, Any]:
        if not self.base_url:
            return {
                "status": "not_configured",
                "connected": False,
                "operational_integration": False,
                "headline": "Custody is not connected",
                "detail": "Private local work does not require Custody. Enterprise external contributor access requires a configured Custody Core service.",
            }
        if not self._safe_url(self.base_url):
            return {"status": "invalid_service", "connected": False, "operational_integration": False}
        try:
            payload = self._transport(f"{self.base_url}/api/v1/health", min(self.timeout, 3.0))
        except (HTTPError, URLError, OSError, ValueError, TimeoutError) as exc:
            return {
                "status": "unavailable",
                "connected": False,
                "operational_integration": False,
                "headline": "Custody service is unavailable",
                "detail": "SRT-1 failed closed and will not create or represent contributor access.",
                "error_type": type(exc).__name__,
            }

        payload = payload if isinstance(payload, dict) else {}
        service_ok = payload.get("status") == "ok" and payload.get("service") == "Custody Core Server"
        return {
            "status": "reachable" if service_ok else "invalid_service",
            "connected": service_ok,
            "operational_integration": False,
            "authorization_ready": False,
            "headline": "Custody service is reachable" if service_ok else "Configured service is not Custody Core",
            "detail": (
                "Custody is reachable. Session requests require a configured machine identity and project mapping."
                if service_ok
                else "SRT-1 will not send repository or WorkCell information to an unverified service."
            ),
            "service": payload.get("service"),
            "database": (payload.get("database") or {}).get("status"),
            "github_app_configured": (payload.get("gateway") or {}).get("github_app_configured"),
            "secret_scanner": (payload.get("gateway") or {}).get("secret_scanner"),
        }
