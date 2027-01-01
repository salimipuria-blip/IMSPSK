#!/usr/bin/env python3
"""Safe-default launchers / gates for claude-mem, jCodeMunch, OpenMausBot, Qwen-Ollama,
context-mode licensing. Pure checks: no secret values are read out or printed."""
import json, os, re

CLAUDE_MEM_OFF = ["CLAUDE_MEM_TELEMETRY","CLAUDE_MEM_TELEMETRY_ERRORS","CLAUDE_MEM_AUTO_UPDATE",
 "CLAUDE_MEM_ANNOUNCEMENTS","CLAUDE_MEM_OBSERVER_ENABLED","CLAUDE_MEM_CONVERSATION_OBSERVER_ENABLED",
 "CLAUDE_MEM_MEDIA_CAPTURE_ENABLED","CLAUDE_MEM_MEDIA_INFERENCE_ENABLED",
 "CLAUDE_MEM_REVIEW_STACK_IMAGE_PREVIEWS","CLAUDE_MEM_CAPTURE_ADVISOR_CALLS",
 "CLAUDE_MEM_CLOUD_SYNC_KEEP_PULLING"]
CLAUDE_MEM_EMPTY = ["CLAUDE_MEM_CLOUD_SYNC_TOKEN","CLAUDE_MEM_CLOUD_SYNC_USER_ID","CLAUDE_MEM_CLOUD_SYNC_HUB_URL"]

def claude_mem_audit(settings: dict) -> dict:
    bad = [k for k in CLAUDE_MEM_OFF if str(settings.get(k, "true")).lower() != "false"]
    nonempty = [k for k in CLAUDE_MEM_EMPTY if settings.get(k)]
    return {"ok": not bad and not nonempty, "not_off": bad, "cloud_fields_nonempty": nonempty,
            "observer_token_cost": 0 if str(settings.get("CLAUDE_MEM_OBSERVER_ENABLED")).lower()=="false" else "UNKNOWN"}

class TokenLedger:
    """Zero-cost gate: any observer spend above cap (default 0) is refused before the call."""
    def __init__(self, cap=0): self.cap, self.spent = cap, 0
    def authorize(self, est_tokens):
        if self.spent + est_tokens > self.cap: raise PermissionError(f"token cap {self.cap} would be exceeded")
        self.spent += est_tokens; return True

JCODEMUNCH_SAFE_ENV = {"JCODEMUNCH_SHARE_SAVINGS":"0","JCODEMUNCH_TOKENIZER_DOWNLOAD":"0",
                       "JCODEMUNCH_PERF_TELEMETRY":"0","JCODEMUNCH_USE_AI_SUMMARIES":"false",
                       "JCODEMUNCH_SUMMARIZER_PROVIDER":"none","JCODEMUNCH_ALLOW_PAID_SUMMARIES":"0",
                       "JCODEMUNCH_ALLOW_REMOTE_SUMMARIZER":"0","DO_NOT_TRACK":"1"}
def jcodemunch_gate(env: dict, *, commercial: bool, paid_license: bool, home_isolated: bool) -> dict:
    bad = [k for k,v in JCODEMUNCH_SAFE_ENV.items() if env.get(k) != v]
    blockers = []
    if bad: blockers.append(f"unsafe env: {bad}")
    if not home_isolated: blockers.append("HOME not isolated")
    if commercial and not paid_license:
        blockers.append("NO-GO: commercial/revenue use needs paid jCodeMunch license (Dual-Use 1.3)")
    return {"ok": not blockers, "blockers": blockers}

def context_mode_gate(*, hosted_competing_service: bool, internal_use: bool) -> dict:
    blockers = []
    if hosted_competing_service:
        blockers.append("NO-GO: Elastic License 2.0 bars offering context-mode as a hosted competing service")
    if not internal_use and not hosted_competing_service:
        blockers.append("use mode unspecified")
    return {"ok": not blockers, "blockers": blockers,
            "note": "internal use only; ctx_execute must go through sandbox_exec.py, ctx_upgrade/ctx_purge stay approval-gated"}

def openmausbot_audit(data_dir: str) -> dict:
    bots = json.load(open(os.path.join(data_dir, "bots.json")))
    items = bots if isinstance(bots, list) else bots.get("bots", [])
    modes = sorted({str(b.get("approvalMode")) for b in items})
    auto = [bool(b.get("autoApprove")) for b in items]
    always = [bool(b.get("alwaysAllow")) for b in items]
    mode = oct(os.stat(os.path.join(data_dir, "bots.json")).st_mode & 0o777)
    ok = modes == ["ask"] and not any(auto) and not any(always) and mode == "0o600"
    return {"ok": ok, "bots": len(items), "approvalModes": modes, "any_autoApprove": any(auto),
            "any_alwaysAllow": any(always), "bots_json_mode": mode,
            "plaintext_settings_risk": "provider/MCP settings still plaintext upstream; use vault.py"}

# --- Qwen/Ollama: honest RAM math + reliability verifier (constrained output) ---
def model_ram_gb(params_b: float, bits=4.5, ctx=4096, kv_gb_per_1k_ctx_per_b=0.02):
    weights = params_b * bits / 8 * 1.08          # quant + overhead
    kv = ctx / 1024 * params_b * kv_gb_per_1k_ctx_per_b
    return round(weights + kv + 0.35, 2)          # runtime overhead

def verify_structured(text: str, required_keys) -> dict:
    """Deterministic verifier: model output is accepted only as strict JSON with required keys.
    Anything else is rejected (retry/escalate), never silently trusted — the 1.5B reliability fix."""
    try: obj = json.loads(text)
    except Exception: return {"ok": False, "reason": "not-json"}
    if not isinstance(obj, dict): return {"ok": False, "reason": "not-object"}
    missing = [k for k in required_keys if k not in obj]
    return {"ok": not missing, "reason": f"missing {missing}" if missing else "ok", "obj": obj if not missing else None}

SECRET_PATTERNS = [r"sk-[A-Za-z0-9]{20,}", r"gh[pousr]_[A-Za-z0-9]{30,}", r"AKIA[0-9A-Z]{16}",
                   r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"xox[baprs]-[A-Za-z0-9-]{10,}"]
def scan_text_redacted(text: str):
    return [p for p in SECRET_PATTERNS if re.search(p, text)]  # pattern names only, never the match
