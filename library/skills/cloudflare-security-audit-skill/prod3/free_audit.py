#!/usr/bin/env python3
"""Deterministic, zero-cost audit mode for security-audit-skill.

Runs the skill's own offline scripts (advise + scan-deps) inside bwrap with no
network and a read-only repo bind, plus a redacted secret-pattern scan.
No model call, no token spend, no repo code execution, no secret values printed.
Full model-driven audit remains a separate, costed step.
Usage: free_audit.py --repo DIR --skill-dir DIR --out DIR
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safe_defaults import scan_text_redacted

SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv"}

def secret_scan(repo):
    hits = []
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for f in files:
            p = os.path.join(root, f)
            try:
                if os.path.getsize(p) > 2_000_000: continue
                text = open(p, encoding="utf-8", errors="ignore").read()
            except OSError: continue
            pats = scan_text_redacted(text)
            if pats: hits.append({"file": os.path.relpath(p, repo), "patterns": pats})
    return hits

def sandboxed_node(script, args, repo, skill_dir, out):
    cmd = ["bwrap", "--die-with-parent", "--new-session", "--unshare-user","--unshare-ipc","--unshare-net","--unshare-uts","--unshare-cgroup","--uid",str(os.getuid()),"--gid",str(os.getgid()), "--cap-drop", "ALL",
           "--clearenv", "--setenv", "HOME", "/out", "--setenv", "PATH", "/usr/bin:/bin",
           "--dev", "/dev", "--ro-bind", "/proc", "/proc", "--symlink", "/proc/self/fd", "/dev/fd",
           "--tmpfs", "/tmp", "--ro-bind", "/usr", "/usr"]  # /proc ro: host git wrapper needs /dev/fd; audited repo code is never executed
    for p in ("/lib", "/lib64", "/bin", "/sbin"):
        if os.path.islink(p): cmd += ["--symlink", os.path.realpath(p), p]
        elif os.path.exists(p): cmd += ["--ro-bind", p, p]
    cmd += ["--ro-bind", os.path.realpath(repo), "/repo",
            "--ro-bind", os.path.realpath(skill_dir), "/skill",
            "--bind", os.path.realpath(out), "/out", "--chdir", "/out", "--",
            "/usr/bin/node", f"/skill/{script}"] + args
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    return p.returncode, p.stdout, p.stderr

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True)
    ap.add_argument("--skill-dir", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    rc1, adv, err1 = sandboxed_node("advise.cjs", ["--repo", "/repo", "--json"], a.repo, a.skill_dir, a.out)
    rc2, _, err2 = sandboxed_node("deps/scan-deps.cjs", ["--repo", "/repo", "--out", "/out/deps"], a.repo, a.skill_dir, a.out)
    report = {"mode": "deterministic-free", "model_calls": 0, "network": "unshared (bwrap)",
              "advise_exit": rc1, "scan_deps_exit": rc2,
              "advise_json_parseable": _parseable(adv),
              "secret_pattern_hits": secret_scan(a.repo),
              "stderr_tail": (err1 + err2)[-300:]}
    with open(os.path.join(a.out, "free-audit-report.json"), "w") as f: json.dump(report, f, indent=1)
    print(json.dumps({k: report[k] for k in ("mode","model_calls","advise_exit","scan_deps_exit",
                                              "advise_json_parseable","secret_pattern_hits")}))
    return 0 if rc1 == 0 and rc2 == 0 else 1

def _parseable(s):
    try: json.loads(s); return True
    except Exception: return False

if __name__ == "__main__": raise SystemExit(main())
