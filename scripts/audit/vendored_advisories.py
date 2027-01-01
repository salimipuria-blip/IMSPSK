#!/usr/bin/env python3
"""Inventory the `npm audit` findings of the *vendored* lockfiles and gate new ones.

Why: the 478 Dependabot alerts all resolve to manifests under `library/github-skills/**`
and `plugins/mega-skills-router/skills/**` — third-party skill snapshots, never installed by
any pipeline (`scripts/audit/vendored_manifest_inventory.py` proves that). Counting them as
478 separate risks is wrong; deleting the skills to silence the counter is also wrong. What
is right is a finite, reviewed list of advisories with a real reachability note each, and a
gate that refuses to let a *new* high or critical advisory in unnoticed.

The snapshot is committed at `docs/audit/vendored-advisories.json`. `--check` recomputes it
and fails when the finding set changed, so a re-vendored skill that drags in a critical
advisory cannot land silently.

    python3 scripts/audit/vendored_advisories.py            # print the table
    python3 scripts/audit/vendored_advisories.py --write    # refresh the snapshot
    python3 scripts/audit/vendored_advisories.py --check    # exit 1 on drift

Requires network access (`npm audit` talks to the registry) and npm; both are present in the
`security` CI job that runs this.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "docs/audit/vendored-advisories.json"
VENDORED_ROOTS = ("library/github-skills", "plugins/mega-skills-router/skills")


def vendored_lockfiles(root=ROOT):
    """Every directory holding a committed package-lock.json in a vendored tree, deduped by content.

    The mega-skills router keeps a byte-identical mirror of the library, so the same
    lockfile normally appears twice; counting it twice would inflate the risk and make the
    snapshot churn on every mirror sync.
    """
    seen = {}
    for area in VENDORED_ROOTS:
        for path in sorted((root / area).rglob("package-lock.json")):
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            seen.setdefault(digest, []).append(path.parent.relative_to(root).as_posix())
    return [(sorted(paths)[0], digest, paths) for digest, paths in seen.items()]


def audit(directory, root=ROOT):
    completed = subprocess.run(  # nosec B603 B607 - fixed argv, committed lockfile
        ["npm", "audit", "--json", "--audit-level=low"],
        cwd=root / directory, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False,
    )
    try:
        payload = json.loads(completed.stdout.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return payload.get("vulnerabilities", {})


def patched_version(ranges):
    """The first version that is outside every vulnerable range, e.g. `>=3.1.3 <3.1.9` -> 3.1.9.

    Used by `tests/test_audit_contract.py` to prove that a first-party lockfile resolving one of
    these packages picked a *patched* version — the difference between "the vulnerable copy is
    only in a vendored snapshot" and "the vulnerable copy is on the runtime path".
    """
    import re

    def key(version):
        return tuple(int(part) for part in version.split(".") if part.isdigit())

    bounds = []
    for expression in ranges:
        # `<=X.Y.Z` is inclusive: the first safe version is the next patch, not X.Y.Z itself.
        for match in re.finditer(r"<=\s*(\d+)\.(\d+)\.(\d+)", expression):
            bounds.append(f"{match.group(1)}.{match.group(2)}.{int(match.group(3)) + 1}")
        for match in re.finditer(r"(?<!<=\s)<\s*(\d+\.\d+\.\d+)", expression):
            trimmed = expression[:match.start()]
            if trimmed.endswith('<='):
                continue
            bounds.append(match.group(1))
    return max(bounds, key=key) if bounds else None


def collect(root=ROOT):
    rows = []
    for directory, digest, mirrors in vendored_lockfiles(root):
        vulnerabilities = audit(directory, root)
        if vulnerabilities is None:
            print(f"WARN {directory}: npm audit produced no JSON", file=sys.stderr)
            continue
        lock = json.loads((root / directory / "package-lock.json").read_text(encoding="utf-8"))
        packages = lock.get("packages", {})
        for name, info in sorted(vulnerabilities.items()):
            location = packages.get(f"node_modules/{name}", {})
            advisories = [via["url"].rsplit("/", 1)[-1]
                          for via in info.get("via", []) if isinstance(via, dict)]
            ranges = [via["range"] for via in info.get("via", []) if isinstance(via, dict) and via.get("range")]
            rows.append({
                "ranges": ranges,
                "fixed_at": patched_version(ranges),
                "package": name,
                "installed": location.get("version"),
                "severity": info.get("severity"),
                "dev_only": bool(location.get("dev")),
                "direct": bool(info.get("isDirect")),
                "advisories": sorted(advisories),
                "via": [via for via in info.get("via", []) if isinstance(via, str)],
                "lockfile": directory,
                "mirrors": mirrors,
                "lockfile_sha256": digest,
            })
    return sorted(rows, key=lambda row: (row["severity"], row["package"]))


def summarize(rows):
    by_severity = {}
    for row in rows:
        by_severity[row["severity"]] = by_severity.get(row["severity"], 0) + 1
    return {
        "lockfiles": len({row["lockfile"] for row in rows}),
        "advisory_rows": len(rows),
        "unique_advisories": len({a for row in rows for a in row["advisories"]}),
        "by_severity": by_severity,
    }


def main(argv):
    rows = collect()
    payload = {"summary": summarize(rows), "findings": rows}
    if "--write" in argv:
        SNAPSHOT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"wrote {SNAPSHOT.relative_to(ROOT)}: {payload['summary']}")
        return 0
    if "--json" in argv:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    if "--check" in argv:
        if not SNAPSHOT.is_file():
            print(f"ERROR missing snapshot {SNAPSHOT.relative_to(ROOT)}", file=sys.stderr)
            return 2
        committed = json.loads(SNAPSHOT.read_text(encoding="utf-8"))

        def key(row):
            return (row["package"], row["lockfile"], tuple(row["advisories"]))

        before = {key(row) for row in committed.get("findings", [])}
        after = {key(row) for row in rows}
        added, removed = sorted(after - before), sorted(before - after)
        for row in added:
            print(f"NEW  {row[0]} in {row[1]}: {', '.join(row[2])}", file=sys.stderr)
        for row in removed:
            print(f"GONE {row[0]} in {row[1]}: {', '.join(row[2])}", file=sys.stderr)
        if added:
            print("FAIL unreviewed vendored advisory appeared; refresh with --write and update "
                  "docs/SECURITY_VENDORED_ADVISORIES.md", file=sys.stderr)
            return 1
        if removed:
            print("NOTE advisories disappeared; refresh the snapshot with --write", file=sys.stderr)
            return 1
        print(f"vendored advisories unchanged: {payload['summary']}")
        return 0
    if "--json" not in argv:
        for row in rows:
            print(f"{row['severity']:9} {row['package']:16} {str(row['installed']):10} "
                  f"dev={row['dev_only']!s:5} {row['lockfile']}  {', '.join(row['advisories'])}")
        print(payload["summary"])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, subprocess.SubprocessError):
        print("ERROR unable to run npm audit", file=sys.stderr)
        sys.exit(2)
