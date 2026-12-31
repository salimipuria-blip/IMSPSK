#!/usr/bin/env python3
"""Read-only Vercel scope gate: 'connected' is not deployable scope.

Runs only `status` and `list_teams` (no deploy, no change, no
disconnect/reconnect). Exit 0 only when at least one team is visible;
exit 2 = BLOCKED zero teams (account owner must make a team visible);
exit 3 = unknown. Never promises a public link on zero scope.
"""
import json
import subprocess
import sys

CLI = "managed-runtime"


def parse_teams(stdout):
    """Extract team count from list_teams tool output; None if unparseable."""
    try:
        outer = json.loads(stdout)
        text = outer["content"][0]["text"]
        inner = json.loads(text)
        teams = inner.get("result", inner).get("teams")
        return len(teams) if isinstance(teams, list) else None
    except Exception:
        return None


def verdict(status_connected, team_count):
    if team_count is None:
        return {"ok": False, "verdict": "UNKNOWN_UNPARSEABLE", "exit": 3}
    if not status_connected:
        return {"ok": False, "verdict": "BLOCKED_DISCONNECTED", "exit": 2}
    if team_count == 0:
        return {"ok": False, "verdict": "BLOCKED_ZERO_TEAMS",
                "hint": "owner must make a team visible to the connection; "
                        "disconnect/reconnect is not the fix", "exit": 2}
    return {"ok": True, "verdict": "SCOPE_PROVEN", "exit": 0}


def main(runner=subprocess.run):
    out = {"provider": "vercel-public-link", "check": "read-only"}
    try:
        st = runner([CLI, "status"], capture_output=True, text=True, timeout=30)
        status = json.loads(st.stdout)
        out["status"] = status.get("status")
        lt = runner([CLI, "call-tool", "--name", "list_teams",
                     "--arguments-json", "{}"],
                    capture_output=True, text=True, timeout=60)
        out["team_count"] = parse_teams(lt.stdout)
    except Exception as exc:
        out.update(ok=False, verdict="UNKNOWN_NETWORK",
                   error=f"{type(exc).__name__}")
        print(json.dumps(out, ensure_ascii=False))
        return 3
    out.update(verdict(out["status"] == "connected", out["team_count"]))
    code = out.pop("exit")
    print(json.dumps(out, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
