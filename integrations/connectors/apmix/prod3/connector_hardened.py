#!/usr/bin/env python3
"""Hardened AnyModel/Apmix helpers (prod3). Zero-cost by default:

- check: read-only GETs only, whitelisted output, account status is part of
  the verdict, bool balance rejected, HTTP classes mapped to exit codes
  (2=rejected/no-credit, 3=unknown/network, 5=rate-limited: stop, no retry).
- chat: refuses to spend without an explicit approval env set for this run,
  preflights the read-only check first, caps max_tokens, whitelists the
  response (never dumps raw body), nonzero exit on HTTP error.
Secrets are never printed; error text is redacted for secret-shaped strings.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")

SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{8,}|ghp_[A-Za-z0-9]{8,}|Bearer\s+\S+|AKIA[0-9A-Z]{8,})")

PROVIDERS = {
    "anymodel": {"connector": "custom.anymodel", "host": "anymodel.org",
                 "model": "cc/claude-opus-5-6", "balance_path": "/v1/balance",
                 "approval_env": "ANYMODEL_SPEND_APPROVED"},
    "apmix": {"connector": "custom.apmix", "host": "api.apmix.ai",
              "model": "hy4-flash-free", "balance_path": None,
              "approval_env": "APMIX_QUOTA_APPROVED"},
}
MAX_TOKENS_CAP = 16


def redact(text):
    return SECRET_RE.sub("[REDACTED]", str(text))[:200]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused")


def _opener():
    return urllib.request.build_opener(NoRedirect())


def _request(provider, method, path, payload=None, opener=None):
    """One authenticated request. opener injectable for offline unit tests."""
    from dynamic_credentials import add_surrogate_to_request, read_json_response
    cfg = PROVIDERS[provider]
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        f"https://{cfg['host']}{path}", data=data, method=method,
        headers={"Accept": "application/json", "User-Agent": "Mozilla/5.0",
                 **({"Content-Type": "application/json"} if data else {})})
    add_surrogate_to_request(req, cfg["connector"], allowed_hosts=[cfg["host"]])
    with (opener or _opener()).open(req, timeout=30) as resp:
        return resp.status, read_json_response(resp)


def evaluate_models(payload, wanted):
    data = payload.get("data") if isinstance(payload, dict) else None
    ids = [m["id"] for m in data if isinstance(m, dict) and m.get("id")] \
        if isinstance(data, list) else []
    return {"model_count": len(set(ids)), "wanted_model": wanted,
            "wanted_present": wanted in ids}


def evaluate_balance(payload):
    bal = payload.get("balance") if isinstance(payload, dict) else None
    # bool is a subclass of int: True must not count as positive balance.
    positive = isinstance(bal, (int, float)) and not isinstance(bal, bool) \
        and bal > 0
    status = payload.get("status") if isinstance(payload, dict) else None
    return {"balance_positive": positive, "account_status": status,
            "account_active": status == "active"}


def classify_http(code, body=""):
    if code == 429:
        return {"ok": False, "http": code, "verdict": "RATE_LIMITED_STOP",
                "exit": 5}
    if code in (401, 403):
        return {"ok": False, "http": code, "verdict": "KEY_REJECTED",
                "key_rejected": "invalid_api_key" in body or code == 401,
                "exit": 2}
    if code == 402:
        return {"ok": False, "http": code, "verdict": "NO_CREDIT", "exit": 2}
    return {"ok": False, "http": code, "verdict": "HTTP_ERROR", "exit": 2}


def check(provider, opener=None):
    """Read-only. Returns (result_dict, exit_code)."""
    cfg = PROVIDERS[provider]
    result = {"provider": cfg["connector"], "check": "read-only"}
    try:
        status, models = _request(provider, "GET", "/v1/models", opener=opener)
        result.update(models_http=status,
                      **evaluate_models(models, cfg["model"]))
        if cfg["balance_path"]:
            status, balance = _request(provider, "GET", cfg["balance_path"],
                                       opener=opener)
            result.update(balance_http=status, **evaluate_balance(balance))
            result["ok"] = bool(result["wanted_present"]
                                and result["balance_positive"]
                                and result["account_active"])
        else:
            result["ok"] = bool(result["wanted_present"])
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")[:500]
        result.update(classify_http(exc.code, body))
        return result, result.pop("exit")
    except Exception as exc:  # network/timeout: unknown, not a key verdict
        result.update(ok=False, verdict="UNKNOWN_NETWORK",
                      error=redact(f"{type(exc).__name__}: {exc}"))
        return result, 3
    result["verdict"] = "OK" if result["ok"] else "NOT_READY"
    return result, 0 if result["ok"] else 2


def chat(provider, max_tokens=16, opener=None, env=None, preflight=None):
    """Spends credit/quota: hard-refuses without explicit per-run approval."""
    cfg = PROVIDERS[provider]
    env = os.environ if env is None else env
    if env.get(cfg["approval_env"]) != "1":
        return ({"provider": cfg["connector"], "ok": False,
                 "verdict": "REFUSED_NO_SPEND_APPROVAL",
                 "hint": f"set {cfg['approval_env']}=1 only with explicit "
                         "separate approval for this one request"}, 4)
    if not isinstance(max_tokens, int) or isinstance(max_tokens, bool) \
            or not (1 <= max_tokens <= MAX_TOKENS_CAP):
        return ({"ok": False, "verdict": "REFUSED_TOKEN_CAP"}, 4)
    pre, pre_exit = (preflight or (lambda: check(provider, opener=opener)))()
    if not pre.get("ok"):
        return ({"provider": cfg["connector"], "ok": False,
                 "verdict": "REFUSED_PREFLIGHT_FAILED", "preflight": pre},
                pre_exit or 2)
    payload = {"model": cfg["model"], "max_tokens": max_tokens,
               "temperature": 0,
               "messages": [{"role": "user",
                             "content": "Reply with exactly: OK"}]}
    try:
        status, data = _request(provider, "POST", "/v1/chat/completions",
                                payload, opener=opener)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="replace")[:500]
        out = classify_http(exc.code, body)
        return out, out.pop("exit")
    except Exception as exc:
        return ({"ok": False, "verdict": "UNKNOWN_NETWORK",
                 "error": redact(f"{type(exc).__name__}: {exc}")}, 3)
    # Whitelist: never dump the raw body.
    choice = (data.get("choices") or [{}])[0] if isinstance(data, dict) else {}
    content = (choice.get("message") or {}).get("content", "")
    usage = data.get("usage") or {} if isinstance(data, dict) else {}
    ok = content.strip() == "OK"
    return ({"provider": cfg["connector"], "ok": ok, "http": status,
             "model": data.get("model") if isinstance(data, dict) else None,
             "finish_reason": choice.get("finish_reason"),
             "content_is_exactly_ok": ok,
             "usage_tokens": {k: usage.get(k) for k in
                              ("prompt_tokens", "completion_tokens",
                               "total_tokens")}}, 0 if ok else 2)


def main(argv):
    if len(argv) != 3 or argv[1] not in PROVIDERS or argv[2] not in ("check", "chat"):
        print("usage: connector_hardened.py <anymodel|apmix> <check|chat>",
              file=sys.stderr)
        return 2
    result, code = (check if argv[2] == "check" else chat)(argv[1])
    print(json.dumps(result, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv))
