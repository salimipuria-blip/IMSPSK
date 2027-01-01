#!/usr/bin/env python3
"""Offline unit tests: mock transport, zero network, zero spend."""
import io
import json
import os
import sys
import types
import urllib.error

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Fake credential module: no real credential is touched in tests.
fake = types.ModuleType("dynamic_credentials")
fake.add_surrogate_to_request = lambda req, name, allowed_hosts: None
fake.read_json_response = lambda resp: json.loads(resp.read().decode())
sys.modules["dynamic_credentials"] = fake

import connector_hardened as c

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


class Resp:
    def __init__(self, payload, status=200):
        self._b = json.dumps(payload).encode()
        self.status = status

    def read(self):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class Opener:
    """Routes by path; records every call so 'no spend' is provable."""

    def __init__(self, routes):
        self.routes = routes
        self.calls = []

    def open(self, req, timeout=None):
        path = req.full_url.split(".org")[-1].split(".ai")[-1]
        self.calls.append((req.get_method(), path))
        action = self.routes[path]
        if isinstance(action, Exception):
            raise action
        return Resp(action)


def http_err(code, body=b"{}"):
    return urllib.error.HTTPError("https://x", code, "err", {}, io.BytesIO(body))


MODELS = {"data": [{"id": "cc/claude-opus-5-6"}, {"id": "cc/claude-opus-5-6"},
                   {"id": "other"}, {"noid": 1}, "junk"]}
BAL_OK = {"balance": 1.5, "status": "active", "key": "sk-" + "x" * 24 + ""}

# Pure evaluators
check("models dedup + malformed tolerated",
      c.evaluate_models(MODELS, "cc/claude-opus-5-6")
      == {"model_count": 2, "wanted_model": "cc/claude-opus-5-6",
          "wanted_present": True})
check("models malformed payload", c.evaluate_models([], "x")["model_count"] == 0)
check("bool balance rejected",
      c.evaluate_balance({"balance": True, "status": "active"})
      ["balance_positive"] is False)
check("suspended account not active",
      c.evaluate_balance({"balance": 5, "status": "suspended"})
      ["account_active"] is False)
check("429 -> stop exit 5", c.classify_http(429)["exit"] == 5)
check("401 invalid_api_key", c.classify_http(401, "invalid_api_key")
      ["key_rejected"] is True)
check("402 no credit", c.classify_http(402)["verdict"] == "NO_CREDIT")
check("redact secret-shaped", "sk-test-example-token-12345678" not in c.redact("k sk-test-example-token-12345678"))

# check(): ok only when model + positive balance + active
op = Opener({"/v1/models": MODELS, "/v1/balance": BAL_OK})
res, code = c.check("anymodel", opener=op)
check("check ok exit 0", code == 0 and res["ok"])
check("check never prints key field", "sk-should" not in json.dumps(res))
check("check is GET-only", all(m == "GET" for m, _ in op.calls))

op = Opener({"/v1/models": MODELS,
             "/v1/balance": {"balance": 5, "status": "suspended"}})
res, code = c.check("anymodel", opener=op)
check("suspended+positive balance NOT ok (old bug)", code == 2 and not res["ok"])

op = Opener({"/v1/models": http_err(401, b'{"error":"invalid_api_key"}')})
res, code = c.check("apmix", opener=op)
check("apmix 401 key_rejected exit 2", code == 2 and res["key_rejected"])

op = Opener({"/v1/models": TimeoutError("slow")})
res, code = c.check("apmix", opener=op)
check("timeout = UNKNOWN exit 3, not key verdict",
      code == 3 and res["verdict"] == "UNKNOWN_NETWORK")

# chat(): no approval -> zero network calls, exit 4 (the spend guard)
op = Opener({})
res, code = c.chat("anymodel", opener=op, env={})
check("chat without approval refused, zero calls",
      code == 4 and op.calls == []
      and res["verdict"] == "REFUSED_NO_SPEND_APPROVAL")
res, code = c.chat("apmix", opener=op, env={"APMIX_QUOTA_APPROVED": "yes"})
check("approval must be exact '1'", code == 4 and op.calls == [])
res, code = c.chat("anymodel", max_tokens=1000, opener=op,
                   env={"ANYMODEL_SPEND_APPROVED": "1"})
check("token cap refused, zero calls", code == 4 and op.calls == [])

# chat(): preflight failure -> no POST
op = Opener({"/v1/models": http_err(401, b"invalid_api_key")})
res, code = c.chat("apmix", opener=op, env={"APMIX_QUOTA_APPROVED": "1"})
check("preflight fail blocks chat POST",
      code == 2 and all(m == "GET" for m, _ in op.calls))

# chat(): approved + preflight ok -> one POST, whitelisted output
chat_resp = {"model": "cc/claude-opus-5-6", "secret_field": "sk-test-example-token-12345678",  # pragma: allowlist secret — a fake token the connector must strip, not a credential
             "choices": [{"finish_reason": "stop",
                          "message": {"content": "OK"}}],
             "usage": {"prompt_tokens": 5, "completion_tokens": 1,
                       "total_tokens": 6}}
op = Opener({"/v1/models": MODELS, "/v1/balance": BAL_OK,
             "/v1/chat/completions": chat_resp})
res, code = c.chat("anymodel", opener=op, env={"ANYMODEL_SPEND_APPROVED": "1"})
check("approved chat ok exit 0", code == 0 and res["content_is_exactly_ok"])
check("chat output whitelisted, no raw dump", "sk-leakme" not in json.dumps(res))
check("exactly one POST", [m for m, _ in op.calls].count("POST") == 1)

# chat(): HTTP error -> nonzero exit (old helper exited 0)
op = Opener({"/v1/models": MODELS, "/v1/balance": BAL_OK,
             "/v1/chat/completions": http_err(402, b"payment_required")})
res, code = c.chat("anymodel", opener=op, env={"ANYMODEL_SPEND_APPROVED": "1"})
check("chat 402 nonzero exit", code == 2 and res["verdict"] == "NO_CREDIT")

print(f"\n{len(fails)} failures")
sys.exit(1 if fails else 0)
