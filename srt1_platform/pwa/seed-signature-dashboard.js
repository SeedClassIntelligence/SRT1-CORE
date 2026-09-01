(function () {
  window.srt1SeedSignatureDashboardScriptLoaded = true;
  const apiBase = window.SRT1_API_BASE || window.location.origin;

  function setActionStatus(message) {
    const el = document.getElementById("seedSignatureActionStatus");
    if (el) el.textContent = message;
  }

  async function sessionHeaders() {
    try {
      const response = await fetch(apiBase + "/api/v1/runtime/session", {
        headers: { Accept: "application/json" },
      });
      if (!response.ok) return {};
      const data = await response.json();
      return data.session_token
        ? { "X-SRT1-Session": data.session_token, "X-SRT1-Request": "dashboard" }
        : {};
    } catch (error) {
      return {};
    }
  }

  async function postJson(path, body) {
    const headers = await sessionHeaders();
    const response = await fetch(apiBase + path, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        ...headers,
      },
      body: JSON.stringify(body || {}),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(data.error || data.detail || "Seed Signature request failed.");
    }
    return data;
  }

  async function refreshStatus() {
    if (typeof window.loadSeedSignatureStatus === "function") {
      return window.loadSeedSignatureStatus();
    }
    return null;
  }

  async function createSeedSignatureSession(kind) {
    setActionStatus("Requesting external Seed Signature widget session...");
    const data = await postJson("/api/v1/seed-signature/session", {
      artifact_type: kind || "srt1_repository",
      title: kind === "creator_identity"
        ? "Create or link Seed Signature identity from SRT-1"
        : "Attach Seed Signature to SRT-1 repository work",
    });
    await refreshStatus();
    setActionStatus("Seed Signature widget session ready. Complete the signing flow in the opened window.");
    if (data.widget_url) {
      window.open(data.widget_url, "_blank", "noopener,noreferrer");
    }
    return data;
  }

  async function probeSeedSignature() {
    setActionStatus("Requesting a non-mutating Seed Signature authority probe...");
    const data = await postJson("/api/v1/seed-signature/probe", {
      actor: "dashboard_human",
    });
    await refreshStatus();
    const signatureId = data.signature && data.signature.signature_id;
    setActionStatus(signatureId ? "Authority probe signed: " + signatureId : "Authority probe completed.");
    return data;
  }

  function bind(id, handler) {
    const button = document.getElementById(id);
    if (!button) return;
    button.onclick = function (event) {
      event.preventDefault();
      handler().catch((error) => setActionStatus(error.message || "Seed Signature action failed."));
    };
  }

  window.openSeedSignatureSignup = function () {
    return createSeedSignatureSession("creator_identity");
  };
  window.probeSeedSignature = probeSeedSignature;
  window.createSeedSignatureSession = function () {
    return createSeedSignatureSession("srt1_repository");
  };

  function init() {
    bind("seedSignatureSignupButton", window.openSeedSignatureSignup);
    bind("seedSignatureProbeButton", window.probeSeedSignature);
    bind("seedSignatureSessionButton", window.createSeedSignatureSession);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
