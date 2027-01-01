#!/usr/bin/env python3
"""Run detect-secrets over tracked files and apply exactly one, auditable exclusion.

Why this exists instead of a plain `detect-secrets-hook` call
-------------------------------------------------------------
`integrations/global-registry/{registry.json,evidence/*}` are machine-generated and every
entry carries a `pinned_commit` (40-hex SHA-1 of the upstream repository) and a
`doc_sha256`. detect-secrets' Base64-hex heuristic flags both as high-entropy strings, so
the gate was red on `main` itself (45 findings, all of this shape).

The two ways to silence that are not equal:

* adding the 13 files to `.secrets.baseline` — an allowlist per *file*: anything later
  added to those files is invisible to the scanner forever;
* skipping lines that mention `pinned_commit` — an allowlist per *line*: a real token on
  the same line is invisible too.

Both are too blunt. This module excludes a finding only when **the whole line is nothing
but one of those two generated fields whose value is pure hex**:

    "pinned_commit": "59e4f2ae85de7e7318a5e6bdcf3a34584c4b7582",

Anything else on the line — a second field, a comment, a token — makes `fullmatch` fail,
so the finding is reported. `tests/test_secret_gate.py` pins that behaviour with
adversarial fixtures, including a `ghp_…` token appended to a pin line.

Usage:
    python3 scripts/audit/secret_gate.py            # tracked files, exit 1 on findings
    python3 scripts/audit/secret_gate.py --json     # machine-readable summary
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# The only string this gate will ever hide. `fullmatch` on the whole line is the point:
# a value that merely starts like a pin, or shares a line with something else, is kept.
PIN_LINE = re.compile(r'\s*"(?:pinned_commit|doc_sha256)":\s*"([0-9a-f]{40}|[0-9a-f]{64})"\s*,?\s*')


def is_structured_git_pin(line: str) -> bool:
    """True only when the entire line is a single generated pin/digest field."""
    return bool(PIN_LINE.fullmatch(line))


def select(findings, read_line, baseline_keys=frozenset()):
    """Keep the findings that are not already baselined and not a generated pin line.

    `findings` are dicts with ``file``, ``line_number``, ``type`` and ``hashed_secret``.
    `read_line(file, line_number)` returns the source line, or None when unreadable — an
    unreadable line is *kept* (fail closed) rather than assumed innocent.
    """
    kept = []
    for finding in findings:
        key = (finding["file"], finding["line_number"], finding["type"], finding["hashed_secret"])
        if key in baseline_keys:
            continue
        line = read_line(finding["file"], finding["line_number"])
        if line is not None and is_structured_git_pin(line):
            continue
        kept.append(finding)
    return kept


def flatten(scan_json):
    """detect-secrets baseline JSON -> flat list of findings."""
    out = []
    for filename, items in (scan_json.get("results") or {}).items():
        for item in items:
            out.append({
                "file": filename,
                "line_number": item.get("line_number"),
                "type": item.get("type"),
                "hashed_secret": item.get("hashed_secret"),
            })
    return out


def read_line_factory(root):
    cache = {}

    def read_line(filename, line_number):
        if filename not in cache:
            try:
                cache[filename] = (root / filename).read_text(encoding="utf-8", errors="replace").splitlines()
            except OSError:
                cache[filename] = None
        lines = cache[filename]
        if lines is None or not isinstance(line_number, int) or not 1 <= line_number <= len(lines):
            return None
        return lines[line_number - 1]

    return read_line


def tracked_files(root=ROOT):
    # Fixed argv, no shell; `root` is the repository root constant. Same annotation style
    # as scripts/scan_secrets.py (bandit B603/B607 reviewed).
    raw = subprocess.run(['git', 'ls-files', '-z', '--', '*.js', '*.mjs', '*.cjs', '*.ts',
                          '*.tsx', '*.jsx', '*.py', '*.sh', '*.json', '*.yml', '*.yaml',
                          '*.sql', '*.html', '*.css'], cwd=root, check=True,  # nosec B603 B607
                         stdout=subprocess.PIPE).stdout
    return [name for name in raw.decode('utf-8', errors='surrogateescape').split('\0') if name]


def scan_hook(files, root=ROOT):
    """Run the hook in JSON mode. It exits 1 when it finds something; that is expected."""
    if not files:
        return {"results": {}}
    command = ['detect-secrets-hook', '--json', '--baseline', '.secrets.baseline', '--'] + files
    completed = subprocess.run(command, cwd=root, stdout=subprocess.PIPE,  # nosec B603 B607
                               stderr=subprocess.PIPE, check=False)
    try:
        return json.loads(completed.stdout.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        print('ERROR detect-secrets produced unreadable output', file=sys.stderr)
        print(completed.stderr.decode('utf-8', errors='replace')[-800:], file=sys.stderr)
        raise SystemExit(2)


def main(argv):
    as_json = '--json' in argv
    findings = flatten(scan_hook(tracked_files()))
    kept = select(findings, read_line_factory(ROOT))
    excluded = len(findings) - len(kept)
    if as_json:
        print(json.dumps({"scanned_findings": len(findings), "excluded_pin_lines": excluded,
                          "reported": kept}, ensure_ascii=False, indent=2))
    else:
        for finding in kept:
            # Path and detector only: never echo the value itself.
            print(f'FAIL {finding["file"]}:{finding["line_number"]} {finding["type"]}', file=sys.stderr)
        print(f'Secret gate: {len(kept)} finding(s), {excluded} generated pin/digest line(s) excluded.')
    return 1 if kept else 0


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except (OSError, subprocess.CalledProcessError, FileNotFoundError):
        print('ERROR detect-secrets is not available', file=sys.stderr)
        sys.exit(2)
