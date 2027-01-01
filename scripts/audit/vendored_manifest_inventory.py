#!/usr/bin/env python3
"""Inventory the vendored third-party skill manifests and prove nothing installs them.

Why this exists (audit 2027-01-01, finding F10):

    GitHub reports ~478 open Dependabot alerts on `main` (22 critical) while `npm audit` on the six
    first-party lockfiles reports zero. Both numbers are true: the alerts are filed against the
    vendored third-party skill assets under `library/github-skills/**` and their mirror under
    `plugins/mega-skills-router/skills/**/references/**`. Those trees are pinned by
    `library/github-skills/PROVENANCE.json`, are never installed by this repository's CI, and are
    never executed by first-party code.

A finding of that shape is only worth something if the claim "never installed, never executed" is
checkable rather than asserted. So this script does two things:

  1. inventories every vendored manifest (so the number is measurable, not a guess), and
  2. fails (`--check`) when any pipeline or first-party manifest starts pointing at one of them —
     because that is the day the alerts stop being academic.

    python3 scripts/audit/vendored_manifest_inventory.py            # human report
    python3 scripts/audit/vendored_manifest_inventory.py --json      # machine report
    python3 scripts/audit/vendored_manifest_inventory.py --check     # exit 1 on a wiring leak

The script never installs anything and never reaches the network.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VENDORED_ROOTS = ("library/github-skills", "plugins/mega-skills-router/skills")
MANIFEST_NAMES = ("package.json", "package-lock.json", "requirements.txt", "requirements-live.txt",
                  "requirements-optional.txt", "pyproject.toml")
# Where a wiring leak could hide: CI pipelines, the local health check, and the first-party
# manifests/scripts that decide what actually gets installed.
WIRING_FILES = (".github/workflows", "scripts", "orchestrator/.github")
FIRST_PARTY_MANIFESTS = ("package.json", "psk/package.json", "lithos/package.json",
                         "fjcod/package.json", "hermes/package.json", "bison-brand-book/package.json",
                         "infinity-mega-skill/package.json", "viking-team/motion/package.json")
SKIP_PARTS = {"node_modules", ".git", "__pycache__", ".venv"}
# The detector names the trees it guards (and the provenance builder legitimately reads them), so
# both are excluded from the leak scan the same way `scan_secrets.py` is excluded from its own rule.
DETECTORS = {"scripts/audit/vendored_manifest_inventory.py", "scripts/audit/skill_provenance.py",
             "scripts/build_claudeai_skill.py"}


def vendored_manifests() -> list[Path]:
    found: list[Path] = []
    for root in VENDORED_ROOTS:
        base = ROOT / root
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.name not in MANIFEST_NAMES:
                continue
            if any(part in SKIP_PARTS for part in path.relative_to(ROOT).parts):
                continue
            found.append(path)
    return sorted(found)


def _candidate_text_files() -> list[Path]:
    files: list[Path] = []
    for entry in WIRING_FILES:
        target = ROOT / entry
        if target.is_file():
            files.append(target)
        elif target.is_dir():
            for path in target.rglob("*"):
                if path.is_file() and path.suffix in {".yml", ".yaml", ".sh", ".mjs", ".js", ".py"}:
                    files.append(path)
    for relative in FIRST_PARTY_MANIFESTS:
        target = ROOT / relative
        if target.is_file():
            files.append(target)
    return [path for path in files if str(path.relative_to(ROOT)) not in DETECTORS]


def wiring_leaks(manifests: list[Path]) -> list[str]:
    """Any reference from a pipeline/first-party manifest to a vendored tree is a leak.

    A reference is a path such as `library/github-skills/archify` — not the bare tree name, which
    appears legitimately in prose (`README`, notices, provenance generation).
    """
    directories = {str(path.parent.relative_to(ROOT)) for path in manifests}
    leaks: list[str] = []
    for path in _candidate_text_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("#") and "npm ci" not in line and "pip install" not in line:
                continue
            for directory in directories:
                if directory in line:
                    leaks.append(f"{path.relative_to(ROOT)}:{number} references {directory}")
    return sorted(set(leaks))


def report() -> dict:
    manifests = vendored_manifests()
    ecosystems = {"npm": 0, "python": 0}
    for path in manifests:
        ecosystems["npm" if path.name.startswith("package") else "python"] += 1
    installs = [f"{path.relative_to(ROOT)}:{number}"
                for path in _candidate_text_files()
                for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1)
                if re.search(r"(?:npm (?:ci|install)|pip install).*\b(?:library/github-skills|plugins/mega-skills-router/skills)", line)]
    return {
        "roots": list(VENDORED_ROOTS),
        "manifests": len(manifests),
        "by_ecosystem": ecosystems,
        "lockfiles": sum(1 for path in manifests if path.name == "package-lock.json"),
        "directories": len({str(path.parent.relative_to(ROOT)) for path in manifests}),
        "first_party_manifests": [name for name in FIRST_PARTY_MANIFESTS if (ROOT / name).is_file()],
        "wiring_leaks": wiring_leaks(manifests),
        "install_sites": installs,
        "installed_by_ci": bool(installs),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    parser.add_argument("--check", action="store_true", help="exit 1 if a pipeline installs a vendored tree")
    args = parser.parse_args()
    data = report()
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print("vendored third-party skill manifests (never installed by this repo's pipelines)")
        print(f"  trees            : {', '.join(data['roots'])}")
        print(f"  manifests        : {data['manifests']} in {data['directories']} directories")
        print(f"  by ecosystem     : {data['by_ecosystem']}")
        print(f"  npm lockfiles    : {data['lockfiles']}")
        print(f"  first-party apps : {len(data['first_party_manifests'])} manifests, none of them vendored")
        print(f"  installed by CI  : {'YES' if data['installed_by_ci'] else 'no'}")
        if data["wiring_leaks"]:
            print("  WIRING LEAKS")
            for leak in data["wiring_leaks"]:
                print(f"    - {leak}")
        else:
            print("  wiring leaks     : none (no pipeline or first-party manifest points into a vendored tree)")
    if args.check:
        if data["wiring_leaks"]:
            print("\nFAIL: a pipeline or first-party manifest now installs a vendored skill tree", file=sys.stderr)
            return 1
        if data["installed_by_ci"]:
            print("\nFAIL: CI installs a vendored skill tree", file=sys.stderr)
            return 1
        if not data["manifests"]:
            print("\nFAIL: no vendored manifest found — the inventory went blind, fix it", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
