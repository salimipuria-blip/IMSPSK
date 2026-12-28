#!/usr/bin/env python3
"""Production healthcheck for the IMSPSK global capability registry.

Usage: python3 healthcheck.py [repo-root] [registry-path]

Verifies, without executing capability code or reading secrets:
- registry passes validate.py rules (imported by subprocess on the same file)
- every adapter directory contains capability.json with matching id/target
- every evidence artifact referenced by the registry exists in the repo
- production-ready capabilities have PASS evidence and zero blockers
Exit code 0 only when all structural checks pass. PARTIAL/BLOCKED capability
gates are reported, not hidden, and do not fail the structural healthcheck.
"""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    registry_path = Path(sys.argv[2]) if len(sys.argv) > 2 else root / "integrations/global-registry/registry.json"
    if not registry_path.is_absolute():
        registry_path = (Path.cwd() / registry_path).resolve()
    validator = registry_path.parent / "validate.py"
    errors = []
    if validator.is_file():
        run = subprocess.run([sys.executable, str(validator), str(registry_path)], capture_output=True, text=True)
        print(run.stdout.strip())
        if run.returncode != 0:
            errors.append("registry validation failed")
            if run.stderr.strip():
                print(run.stderr.strip())
    else:
        errors.append(f"validator missing: {validator}")

    reg = json.loads(registry_path.read_text(encoding="utf-8"))
    gates = Counter()
    statuses = Counter()
    for cap in reg.get("capabilities", []):
        cid = cap["id"]
        gates[cap["production"]["gate"]] += 1
        statuses[cap["status"]] += 1
        adapter = root / cap["imspsk_target"] / "capability.json"
        if cap["connection"].get("adapter_present"):
            if not adapter.is_file():
                errors.append(f"{cid}: adapter capability.json missing at {cap['imspsk_target']}")
            else:
                try:
                    meta = json.loads(adapter.read_text(encoding="utf-8"))
                except Exception as exc:
                    errors.append(f"{cid}: adapter capability.json invalid JSON ({exc.__class__.__name__})")
                    continue
                if meta.get("id") != cid:
                    errors.append(f"{cid}: adapter id mismatch")
                if meta.get("imspsk_target") != cap["imspsk_target"]:
                    errors.append(f"{cid}: adapter target mismatch")
                if meta.get("scope") != "global" or meta.get("owner") != "imspsk-global":
                    errors.append(f"{cid}: adapter is not global/imspsk-global")
        artifact = cap["evidence"].get("artifact", "")
        if artifact and not (root / artifact).is_file():
            errors.append(f"{cid}: evidence artifact missing: {artifact}")
        if cap["production"].get("ready"):
            if cap["evidence"].get("result") != "PASS" or cap["production"].get("blockers_fa"):
                errors.append(f"{cid}: marked ready without PASS evidence / with blockers")

    print("statuses:", dict(sorted(statuses.items())))
    print("production gates:", dict(sorted(gates.items())))
    print("production-ready:", sum(1 for c in reg["capabilities"] if c["production"].get("ready")), "/", len(reg["capabilities"]))
    if errors:
        print("FAIL")
        for err in errors:
            print("-", err)
        return 1
    print("PASS: registry, adapters and evidence artifacts are structurally healthy")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
