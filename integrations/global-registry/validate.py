#!/usr/bin/env python3
"""Validate the IMSPSK global capability registry and production gate.

Stdlib only. Never prints secret-like values. A capability may be marked
production-ready only with fresh PASS evidence, a pinned version, an explicit
license, a registered adapter, security controls, and zero blockers.
"""
import json
import re
import sys
from pathlib import Path

SECRET_RE = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{16,}|github_pat_[A-Za-z0-9_]{20,}|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|"
    r"(?i:api[_-]?key|access[_-]?token|password)\s*[:=]\s*[\"'][^\"']{12,}[\"'])"
)
ID_RE = re.compile(r"^[a-z0-9]+(\.[a-z0-9-]+)+$")
TARGET_RE = re.compile(r"^(integrations|library|plugins|psk)/[a-z0-9][a-z0-9/_-]*$")
STATUSES = {"connected", "partial", "isolated", "blocked", "reference-only"}
KINDS = {"skill", "connector", "runtime", "tool", "project", "skillpack", "mcp", "api", "plugin", "library"}
GATES = {"PASS", "PARTIAL", "BLOCKED"}


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "registry.json")
    reg = json.loads(path.read_text(encoding="utf-8"))
    errors = []
    if reg.get("canonical_repo") != "salimipuria-blip/IMSPSK":
        errors.append("canonical_repo must be IMSPSK")
    pol = reg.get("policy", {})
    if pol.get("scope") != "global":
        errors.append("policy.scope must be global")
    if pol.get("owner") != "imspsk-global":
        errors.append("policy.owner must be imspsk-global")
    if "*" not in pol.get("consumers", []):
        errors.append("policy.consumers must contain *")
    for key in ("project_exclusive_capabilities", "secrets_in_registry", "consumer_data_in_registry"):
        if pol.get(key) is not False:
            errors.append(f"policy.{key} must be false")

    caps = reg.get("capabilities")
    if not isinstance(caps, list) or not caps:
        errors.append("capabilities must be a non-empty array")
        caps = []
    ids = set()
    targets = {}
    ready = 0
    for cap in caps:
        cid = cap.get("id", "?")
        if cid in ids:
            errors.append(f"duplicate id: {cid}")
        ids.add(cid)
        if not ID_RE.match(str(cid)):
            errors.append(f"{cid}: bad id")
        if cap.get("kind") not in KINDS:
            errors.append(f"{cid}: bad kind")
        if cap.get("scope") != "global":
            errors.append(f"{cid}: scope not global")
        if cap.get("owner") != "imspsk-global":
            errors.append(f"{cid}: owner not imspsk-global")
        if "*" not in cap.get("consumers", []):
            errors.append(f"{cid}: consumers must contain *")
        target = cap.get("imspsk_target", "")
        if not TARGET_RE.match(str(target)):
            errors.append(f"{cid}: imspsk_target outside allowed global dirs")
        if target in targets:
            errors.append(f"{cid}: duplicate imspsk_target also used by {targets[target]}")
        targets[target] = cid
        if cap.get("status") not in STATUSES:
            errors.append(f"{cid}: bad status")
        for key in ("secrets_in_registry", "consumer_data_in_registry"):
            if cap.get(key) is not False:
                errors.append(f"{cid}: {key} must be false")
        if SECRET_RE.search(json.dumps(cap, ensure_ascii=False)):
            errors.append(f"{cid}: secret-like value present (value withheld)")

        conn = cap.get("connection") or {}
        prod = cap.get("production") or {}
        ev = cap.get("evidence") or {}
        if conn.get("adapter_path") != target:
            errors.append(f"{cid}: connection.adapter_path must equal imspsk_target")
        if not isinstance(conn.get("adapter_present"), bool):
            errors.append(f"{cid}: connection.adapter_present must be boolean")
        if not isinstance(conn.get("registry_registered"), bool):
            errors.append(f"{cid}: connection.registry_registered must be boolean")
        if prod.get("gate") not in GATES:
            errors.append(f"{cid}: production.gate must be PASS/PARTIAL/BLOCKED")
        if not isinstance(prod.get("ready"), bool):
            errors.append(f"{cid}: production.ready must be boolean")
        if not isinstance(prod.get("blockers_fa"), list):
            errors.append(f"{cid}: production.blockers_fa must be an array")
        if not isinstance(prod.get("security_controls"), list) or not prod.get("security_controls"):
            errors.append(f"{cid}: production.security_controls must be non-empty")
        if ev.get("result") not in GATES:
            errors.append(f"{cid}: evidence.result must be PASS/PARTIAL/BLOCKED")
        if not ev.get("checked_at") or not ev.get("summary_fa") or not ev.get("artifact"):
            errors.append(f"{cid}: evidence checked_at/summary_fa/artifact are required")
        if cap.get("status") == "connected" and not (conn.get("adapter_present") and conn.get("registry_registered")):
            errors.append(f"{cid}: connected requires adapter_present and registry_registered")
        if prod.get("ready"):
            ready += 1
            if cap.get("status") != "connected":
                errors.append(f"{cid}: production-ready requires connected status")
            if prod.get("gate") != "PASS" or ev.get("result") != "PASS":
                errors.append(f"{cid}: production-ready requires PASS gate and PASS evidence")
            if not cap.get("version"):
                errors.append(f"{cid}: production-ready requires pinned version")
            if not cap.get("license"):
                errors.append(f"{cid}: production-ready requires explicit license")
            if prod.get("blockers_fa"):
                errors.append(f"{cid}: production-ready cannot have blockers")
        if prod.get("gate") == "BLOCKED" and cap.get("status") not in ("blocked", "partial"):
            errors.append(f"{cid}: BLOCKED gate must be blocked or partial status")

    if errors:
        print("FAIL")
        for err in errors:
            print("-", err)
        return 1
    print(
        f"PASS: {len(ids)} global capabilities, {ready} production-ready, "
        "no project-exclusive owner, no secret-like values"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
