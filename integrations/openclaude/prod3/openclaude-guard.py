#!/usr/bin/env python3
"""نگهبان مجوز و شل openclaude — کد اجرا نمی‌شود، فقط سیاست اعمال می‌شود.
LICENSE: کد مشتق از Claude Code اختصاصی Anthropic است و پروژه مجوز توزیع آن را ندارد.
حکم: بازنشر/تجاری/اتکای پروداکشنی NO-GO تا بررسی حقوقی جدا.
تنها حالت مجاز محلی: خصوصی، داخل سندباکس bwrap، شل با allowlist و تأیید هر اقدام،
مدل رایگان فقط برای داده غیرحساس (نگهبان راز gateway.mjs)."""
import hashlib
import os
import sys

LICENSE_PATH = os.path.expanduser("~/managed-runtime")
PIN = "b785c09e3e5d1623eaba7fa2bd70e4423e0b5892"  # pragma: allowlist secret — upstream commit pin, published on GitHub

SHELL_ALLOWLIST = {"ls", "cat", "grep", "git status", "git diff", "node --version", "python3 --version"}


def license_verdict():
    text = open(LICENSE_PATH, encoding="utf-8").read()
    digest = hashlib.sha256(text.encode()).hexdigest()
    proprietary = "proprietary software" in text and "does not have Anthropic's authorization" in text
    return digest, proprietary


def check_mode(mode):
    digest, proprietary = license_verdict()
    print(f"license-sha256={digest} proprietary-derived={proprietary} pin={PIN}")
    if mode in ("production", "redistribute", "commercial", "hosted"):
        print(f"mode={mode}: NO-GO (proprietary derived code; legal review required)")
        return 3
    if mode == "local-private-sandbox":
        print("mode=local-private-sandbox: allowed only inside bwrap sandbox, "
              "shell allowlist + per-action approval, non-sensitive data only")
        return 0
    print(f"mode={mode}: unknown, refused (deny by default)")
    return 2


def check_shell(cmd):
    base = " ".join(cmd.strip().split()[:2])
    if cmd.strip() in SHELL_ALLOWLIST or base in SHELL_ALLOWLIST:
        print(f"shell-allow: {cmd!r}")
        return 0
    print(f"shell-deny (not in allowlist, needs explicit approval): {cmd!r}")
    return 4


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "mode":
        sys.exit(check_mode(sys.argv[2]))
    if len(sys.argv) >= 3 and sys.argv[1] == "shell":
        sys.exit(check_shell(" ".join(sys.argv[2:])))
    sys.exit("usage: openclaude-guard.py mode <mode> | shell <cmd>")
