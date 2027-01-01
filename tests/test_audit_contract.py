"""Executable audit contract for this repository (stdlib only, no network).

Every check here maps to a finding from docs/REPO_DEEP_ANALYSIS_2026-11-03.md or
docs/STARRED_REPOS_AUDIT_2026-11.md. If a check fails, the finding is back.
The point is that "we fixed the audit" is not a claim in a document, it is a
test that runs on every push.

    python3 -m unittest tests.test_audit_contract -v
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_DIRS = [ROOT / ".github" / "workflows", ROOT / "orchestrator" / ".github" / "workflows"]
SHA_PIN = re.compile(r"^\s*(?:-\s+)?uses:\s*(?P<action>[\w.-]+/[\w.-]+)@(?P<ref>\S+)(?P<rest>.*)$")
HEX40 = re.compile(r"^[0-9a-f]{40}$")
FIRST_PARTY_SKIP = {
    "library", "docs", "brand", "brands", "node_modules", ".git", "psk/data",
    # Vendored third-party skill references (Azure/Terraform instructions) that
    # are prose we never execute; they are catalogued in THIRD-PARTY-NOTICES.md.
    "plugins/mega-skills-router/skills",
}
# Directory names skipped at ANY depth, not just at the repo root. The prefix-based
# FIRST_PARTY_SKIP above only caught a root-level `node_modules`; nested installs such
# as `viking-team/motion/node_modules/dotenv/README.md` (which ships example private
# keys) leaked into the secret scan and turned `doctor` red on every developer machine
# that had run `npm ci`. Vendored dependency trees are never first-party code.
SKIP_PARTS = {"node_modules", ".git", ".venv", "__pycache__"}


def workflow_files() -> list[Path]:
    files: list[Path] = []
    for folder in WORKFLOW_DIRS:
        if folder.is_dir():
            files.extend(sorted(folder.glob("*.yml")))
            files.extend(sorted(folder.glob("*.yaml")))
    return files


def rel_parts_test(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    return bool(rel.parts) and rel.parts[0] in {"tests", "plugins"}


def first_party_text_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in SKIP_PARTS for part in rel.parts):
            continue
        if any(str(rel).startswith(prefix) for prefix in FIRST_PARTY_SKIP):
            continue
        if path.suffix.lower() in {
            ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2",
            ".ttf", ".pdf", ".zip", ".mp4", ".mov", ".mp3", ".bin", ".tgz",
        }:
            continue
        try:
            if path.stat().st_size > 2_000_000:
                continue
        except OSError:
            continue
        files.append(path)
    return files


class WorkflowPinning(unittest.TestCase):
    def test_no_duplicate_keys_in_any_with_block(self):
        """GitHub rejects a workflow with a duplicate mapping key before any job starts
        (`total_count: 0, conclusion: failure` — observed 2026-11-04 when a hardening pass
        inserted a second `persist-credentials` into checkout steps). PyYAML silently eats
        duplicates, so local YAML lint never caught it; this guard scans with-blocks."""
        offenders = []
        for path in workflow_files():
            block_indent = None
            seen: set[str] = set()
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                head = re.match(r"^(\s+)with:\s*$", line)
                if head:
                    block_indent = len(head.group(1))
                    seen = set()
                    continue
                if block_indent is None or not line.strip():
                    continue
                indent = len(line) - len(line.lstrip())
                if indent <= block_indent:
                    block_indent = None
                    continue
                key = re.match(r"^\s*([\w.-]+):", line)
                if key:
                    if key.group(1) in seen:
                        offenders.append(f"{path.relative_to(ROOT)}:{number} duplicate `{key.group(1)}`")
                    seen.add(key.group(1))
        self.assertEqual(offenders, [])

    def test_every_action_is_pinned_to_a_commit_sha(self):
        unpinned = []
        for path in workflow_files():
            for line in path.read_text(encoding="utf-8").splitlines():
                m = SHA_PIN.match(line)
                if not m:
                    continue
                if not HEX40.match(m.group("ref")):
                    unpinned.append(f"{path.relative_to(ROOT)}: {line.strip()}")
                elif "#" not in m.group("rest"):
                    unpinned.append(f"{path.relative_to(ROOT)}: missing version comment: {line.strip()}")
        self.assertEqual(unpinned, [], "every `uses:` must be owner/repo@<40-hex-sha> # vX")

    def test_checkout_never_persists_credentials(self):
        offenders = []
        for path in workflow_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                if "uses: actions/checkout@" not in line:
                    continue
                block = "\n".join(lines[i:i + 4])
                if "persist-credentials: false" not in block:
                    offenders.append(f"{path.relative_to(ROOT)}:{i + 1}")
        self.assertEqual(offenders, [], "checkout steps must set persist-credentials: false")

    def test_workflows_declare_least_privilege_permissions(self):
        offenders = []
        for path in workflow_files():
            text = path.read_text(encoding="utf-8")
            if not re.search(r"^permissions:", text, re.MULTILINE):
                offenders.append(f"{path.relative_to(ROOT)}: no top-level permissions")
            if re.search(r"permissions:\s*write-all", text):
                offenders.append(f"{path.relative_to(ROOT)}: write-all")
            if re.search(r"^\s+contents:\s*write\s*$", text, re.MULTILINE):
                offenders.append(f"{path.relative_to(ROOT)}: contents: write")
        self.assertEqual(offenders, [])

    def test_every_job_has_a_timeout(self):
        offenders = []
        for path in workflow_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            for i, line in enumerate(lines):
                if not line.startswith("    runs-on:"):
                    continue
                job_head = line
                tail = lines[i + 1:i + 8]
                if not any(l.startswith("    timeout-minutes:") for l in tail):
                    offenders.append(f"{path.relative_to(ROOT)}:{i + 1} {job_head.strip()}")
        self.assertEqual(offenders, [])


class RequiredFiles(unittest.TestCase):
    def test_security_baseline_files_exist_and_are_not_empty(self):
        required = [
            "LICENSE", "SECURITY.md", "CHANGELOG.md", "THIRD-PARTY-NOTICES.md",
            ".gitleaks.toml", ".semgrepignore", ".semgrep/rules.yml",
            "psk/vercel.json", "psk/api/_limits.mjs", "psk/tests/limits.test.mjs",
            "library/github-skills/PROVENANCE.json",
            "docs/audit/starred-repos-2026-11.csv",
            "docs/STARRED_REPOS_AUDIT_2026-11.md", "docs/AUDIT_TOOLKIT_2026-11.md",
        ]
        missing = [f for f in required if not (ROOT / f).is_file() or (ROOT / f).stat().st_size == 0]
        self.assertEqual(missing, [])

    def test_license_is_a_real_license(self):
        text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("MIT License", text)
        self.assertIn("WITHOUT WARRANTY OF ANY KIND", text.upper())
        self.assertIn("library/", text, "scope note must exclude vendored material")


class ProductionHeaders(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "psk" / "vercel.json").read_text(encoding="utf-8"))

    def headers_for(self, source: str) -> dict[str, str]:
        out: dict[str, str] = {}
        for entry in self.config.get("headers", []):
            if entry.get("source") == source:
                for pair in entry.get("headers", []):
                    out[pair["key"].lower()] = pair["value"]
        return out

    def test_global_headers_are_hardened(self):
        global_headers = {}
        for entry in self.config.get("headers", []):
            if entry.get("source") == "/(.*)":
                for pair in entry.get("headers", []):
                    global_headers[pair["key"].lower()] = pair["value"]
        for header in (
            "x-content-type-options", "referrer-policy", "strict-transport-security",
            "x-frame-options", "permissions-policy", "cross-origin-opener-policy",
        ):
            self.assertIn(header, global_headers, f"missing {header}")
        self.assertEqual(global_headers["x-frame-options"], "DENY")
        self.assertGreaterEqual(
            int(re.search(r"max-age=(\d+)", global_headers["strict-transport-security"]).group(1)),
            31_536_000,
        )

    def test_pages_get_a_content_security_policy_and_api_does_not(self):
        # The catch-all block also carries a bare `frame-ancestors 'none'` CSP (defence in
        # depth alongside X-Frame-Options), so pick the full page policy, not just any CSP.
        page_csp = [h["value"] for e in self.config["headers"]
                    if e["source"] != "/api/(.*)"
                    for h in e["headers"]
                    if h["key"] == "Content-Security-Policy" and "default-src" in h["value"]]
        self.assertTrue(page_csp, "the static site needs a CSP")
        csp = page_csp[0]
        self.assertIn("default-src 'self'", csp)
        self.assertIn("object-src 'none'", csp)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertNotIn("https://fonts.googleapis.com", csp, "fonts must be self-hosted")

    def test_no_wildcard_cors_and_bounded_duration(self):
        raw = json.dumps(self.config).lower()
        self.assertNotIn("access-control-allow-origin\", \"value\": \"*", raw)
        for cfg in self.config.get("functions", {}).values():
            self.assertLessEqual(cfg.get("maxDuration", 0), 60)


class SecretHygiene(unittest.TestCase):
    PRIVATE_KEY = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")
    CLOUD_KEY = re.compile(
        r"\b(?:AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}|"
        r"sk-live-[A-Za-z0-9]{16,}|sk_live_[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{35})\b"
    )
    JWT = re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")

    def test_no_private_keys_or_cloud_credentials_in_first_party_code(self):
        hits = []
        for path in first_party_text_files():
            rel = path.relative_to(ROOT)
            if rel.parts and rel.parts[0] == "tests":
                continue
            # Detector definitions embed the very key shapes they search for.
            if path.name in {"scan_secrets.py", "scan_third_party_skills.py"}:
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if self.PRIVATE_KEY.search(text) or self.CLOUD_KEY.search(text):
                hits.append(str(rel))
        self.assertEqual(hits, [])

    def test_supabase_jwts_are_anon_only_and_never_service_role(self):
        """A Supabase anon key is public by design; a service_role key is a full bypass."""
        import base64
        roles = {}
        for path in first_party_text_files():
            if path.suffix not in {".js", ".mjs", ".ts", ".py", ".json", ".html"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for token in self.JWT.findall(text):
                payload = token.split(".")[1]
                payload += "=" * (-len(payload) % 4)
                try:
                    claims = json.loads(base64.urlsafe_b64decode(payload))
                except Exception:  # noqa: BLE001 - not a JWT we can read
                    continue
                roles.setdefault(str(rel := claims.get("role")), set()).add(str(path.relative_to(ROOT)))
                self.assertNotEqual(claims.get("role"), "service_role",
                                    f"service_role key in {path.relative_to(ROOT)}")
        for role in roles:
            self.assertIn(role, {"anon", "authenticated", "None"},
                          f"unexpected JWT role {role}: {sorted(roles[role])}")

    def test_no_shell_pipe_from_network(self):
        pattern = re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:bash|sh|zsh)\b")
        hits = []
        for path in first_party_text_files():
            if path.suffix not in {".sh", ".bash", ".zsh", ".yml", ".yaml", ".mjs", ".js", ".py"}:
                continue
            # Documentation and detector tests quote the pattern they forbid.
            if path.suffix == ".md" or rel_parts_test(path):
                continue
            # Detector scripts embed the pattern they are looking for.
            if path.name in {"scan_secrets.py", "scan_third_party_skills.py"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for i, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    hits.append(f"{path.relative_to(ROOT)}:{i}")
        self.assertEqual(hits, [])

    def test_no_tracked_dotenv_files(self):
        try:
            out = subprocess.run(
                ["git", "ls-files", "--", ".env", ".env.*", "**/.env", "**/.env.*"],
                cwd=ROOT, capture_output=True, text=True, timeout=60, check=True,
            ).stdout
        except (subprocess.SubprocessError, OSError):
            self.skipTest("git is not available")
        offenders = [f for f in out.split() if not f.endswith(".example")]
        self.assertEqual(offenders, [])


def strip_comments(text: str) -> str:
    """Drop // and /* */ comments so a comment may describe the pattern it forbids."""
    without_block = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return "\n".join(line.split("//", 1)[0] for line in without_block.splitlines())


class RandomnessHygiene(unittest.TestCase):
    """Salts and ids that a caller could guess must come from a CSPRNG.

    The 2027-01-01 audit found three `Math.random()` fallbacks that all "worked": the fjcod
    password salt (48 bits of predictability on any browser without WebCrypto), the Hermes
    reminder id (the only handle a reminder can be deleted by), and the Viking client's record
    id. Silent degradation is what let them survive review, so each fix is pinned here and a
    regression turns this red instead of quietly weakening the data.
    """

    SECURITY_VALUE = re.compile(
        r"salt|token|secret|nonce|password|session|otp|csrf|uuid|\bkey\b|\bid\b", re.I)
    CODE_SUFFIXES = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".html"}
    GENERATED = {"node_modules", ".git", ".venv", "__pycache__", "dist", "build", "coverage"}

    def test_no_math_random_for_salts_ids_or_tokens(self):
        hits: list[str] = []
        for path in first_party_text_files():
            if path.suffix.lower() not in self.CODE_SUFFIXES:
                continue
            rel = path.relative_to(ROOT)
            if any(part in self.GENERATED for part in rel.parts):
                continue
            # A test may quote the pattern to prove it is gone; it is not a runtime path.
            if rel_parts_test(path) or "tests" in rel.parts or ".test." in path.name or ".spec." in path.name:
                continue
            text = strip_comments(path.read_text(encoding="utf-8", errors="ignore"))
            for number, line in enumerate(text.splitlines(), 1):
                if "Math.random" in line and self.SECURITY_VALUE.search(line):
                    hits.append(f"{rel}:{number}")
        self.assertEqual(hits, [], "Math.random() used for a security-relevant value")

    def test_the_salt_helper_refuses_to_invent_entropy(self):
        """No CSPRNG must be a hard failure, not a predictable fallback."""
        source = strip_comments((ROOT / "fjcod/src/lib/crypto.ts").read_text(encoding="utf-8"))
        self.assertNotIn("Math.random", source)
        self.assertIn("getRandomValues", source)
        self.assertIn("CSPRNG", source, "randomSalt must name the requirement it is enforcing")

    def test_hermes_reminder_ids_are_unpredictable_and_delete_is_scoped(self):
        source = strip_comments((ROOT / "hermes/reminders.mjs").read_text(encoding="utf-8"))
        self.assertNotIn("Math.random", source)
        self.assertIn("getRandomValues", source)
        # An id alone must never be enough to delete another chat's reminder.
        self.assertIn("deleteReminder(env, id, chatId)", source)
        self.assertIn('String(r.chatId) === String(chatId)', source)

    def test_viking_client_ids_do_not_fall_back_to_math_random(self):
        client = strip_comments((ROOT / "viking-team/index.html").read_text(encoding="utf-8"))
        self.assertNotIn("Math.random", client)
        self.assertIn("getRandomValues", client)

    def test_password_hashing_is_argon2id_with_a_legacy_verification_path(self):
        """The migration's invariants, asserted from the source so they cannot quietly regress.

        Round three recorded this as debt: 2 000 iterations of salted SHA-256, with the login
        verifying every account on every attempt. Both halves are now fixed, and the fix has three
        properties worth locking down:

          * new passwords are Argon2id with parameters carried in a PHC string;
          * the legacy scheme survives **only** for verification and is upgraded on sign-in, so no
            existing user is locked out;
          * `SECURITY.md` describes the current state, and the store never mints a legacy hash from
            a human-chosen password.
        """
        crypto = (ROOT / "fjcod/src/lib/crypto.ts").read_text(encoding="utf-8")
        store = (ROOT / "fjcod/src/core/store.ts").read_text(encoding="utf-8")
        security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")

        self.assertIn("argon2id", crypto.lower())
        self.assertIn("ARGON2_PARAMS", crypto)
        self.assertIn("memorySize: 65536", crypto, "the measured 64 MiB setting must stay explicit")
        self.assertIn("ARGON2_FLOOR", crypto, "a downgraded hash must be refused, not honoured")
        # the legacy scheme must be reachable only through the verification dispatcher
        self.assertIn("verifyPasswordAny", store)
        self.assertNotIn("hashPassword(next", store, "a human-chosen password must never be minted with SHA-256")
        self.assertIn("hashPasswordStrong", store)
        # and the document must describe what the code does
        self.assertIn("Argon2id", security)
        self.assertIn("docs/AUTH_HARDENING_ARGO2ID.md", security)
        self.assertNotIn("still hashes with 2 000 iterations", security)

    def test_doctor_installs_jsdom_so_the_dom_suite_cannot_skip_silently(self):
        """29 of the 110 Infinity tests self-skip without jsdom; the doctor must require it."""
        doctor = (ROOT / "scripts/doctor.mjs").read_text(encoding="utf-8")
        self.assertIn("needs: ['infinity-mega-skill/node_modules']", doctor)
        self.assertIn("infinity: 'npm ci --prefix infinity-mega-skill", doctor)


class SupplyChain(unittest.TestCase):
    def setUp(self):
        self.prov = json.loads(
            (ROOT / "library" / "github-skills" / "PROVENANCE.json").read_text(encoding="utf-8")
        )

    def test_every_indexed_skill_is_hashed(self):
        totals = self.prov["totals"]
        self.assertEqual(totals["present"], totals["indexed"])
        self.assertEqual(totals["missing"], 0)
        index = json.loads((ROOT / "library" / "github-skills" / "INDEX.json").read_text(encoding="utf-8"))
        self.assertEqual(totals["indexed"], len(index))
        bad = [s["local"] for s in self.prov["skills"]
               if not re.fullmatch(r"[0-9a-f]{64}", s.get("sha256") or "")]
        self.assertEqual(bad, [])

    def test_every_repository_is_pinned_to_an_upstream_commit(self):
        unpinned = [repo for repo, info in self.prov["repos"].items() if not info.get("upstream_commit")]
        self.assertEqual(unpinned, [])

    def test_sbom_is_current(self):
        sbom_path = ROOT / "docs" / "audit" / "sbom.cdx.json"
        self.assertTrue(sbom_path.is_file(), "run node scripts/audit/make_sbom.mjs")
        sbom = json.loads(sbom_path.read_text(encoding="utf-8"))
        self.assertEqual(sbom["bomFormat"], "CycloneDX")
        self.assertGreater(len(sbom["components"]), 0)
        before = sbom_path.read_text(encoding="utf-8")
        subprocess.run(
            ["node", "scripts/audit/make_sbom.mjs"],
            cwd=ROOT, check=True, capture_output=True, timeout=120,
        )
        self.assertEqual(before, sbom_path.read_text(encoding="utf-8"), "SBOM is stale; regenerate it")


class VendoredSkillSupplyChain(unittest.TestCase):
    """The 478 Dependabot alerts are only harmless while nothing installs those trees.

    Audit 2027-01-01 (F10): GitHub files ~478 alerts on `main` against the vendored third-party
    skill assets, while `npm audit` on the six first-party lockfiles is clean. Both numbers are
    true, and the difference is only defensible if "never installed, never executed" stays true.
    This test is that condition, checked against the pipelines and first-party manifests rather
    than promised in a document.
    """

    def test_vendored_manifests_are_inventoried_and_never_installed(self):
        result = subprocess.run(
            [sys.executable, "scripts/audit/vendored_manifest_inventory.py", "--check", "--json"],
            cwd=ROOT, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = json.loads(result.stdout)
        self.assertGreater(data["manifests"], 50,
                           "the inventory went blind: too few vendored manifests found")
        self.assertEqual(data["install_sites"], [],
                         f"a pipeline or first-party manifest now installs a vendored skill tree: {data['install_sites']}")
        self.assertFalse(data["installed_by_ci"])
        # The first-party apps must stay first-party: their manifests are outside the vendored trees.
        for name in data["first_party_manifests"]:
            self.assertFalse(name.startswith(("library/", "plugins/")), name)

    def test_first_party_lockfiles_have_no_known_vulnerabilities(self):
        """`npm audit` needs the real tree, so this guard pins the *shape* that keeps it clean.

        Six manifests, six lockfiles, one ecosystem — a first-party manifest without a lockfile
        would silently drop out of the audit job in `.github/workflows/security.yml`.
        """
        missing = [name for name in ("lithos", "fjcod", "bison-brand-book", "hermes",
                                     "infinity-mega-skill", "viking-team/motion")
                   if not (ROOT / name / "package-lock.json").is_file()]
        self.assertEqual(missing, [], f"first-party projects without a committed lockfile: {missing}")

    def test_vendored_advisories_are_reviewed_not_ignored(self):
        """A frozen finding set is only honest while the review document covers all of it.

        `docs/audit/vendored-advisories.json` freezes the 9 rows so a re-vendored skill cannot
        smuggle in a new advisory; this test ties that snapshot to the written analysis, so a
        row cannot be frozen without a reachability verdict next to it.
        """
        snapshot = json.loads((ROOT / "docs/audit/vendored-advisories.json").read_text(encoding="utf-8"))
        rows = snapshot["findings"]
        self.assertGreaterEqual(len(rows), 9, "the reviewed snapshot must keep the known rows")
        review = (ROOT / "docs/SECURITY_VENDORED_ADVISORIES.md").read_text(encoding="utf-8")
        missing = sorted({row["package"] for row in rows if f"`{row['package']}`" not in review})
        self.assertEqual(missing, [], f"advisories frozen without a written review: {missing}")
        for row in rows:
            if row["severity"] in ("critical", "high"):
                self.assertIn(row["advisories"][0] if row["advisories"] else row["package"], review,
                              f"{row['package']} is {row['severity']} but its advisory id is not cited")

    def test_first_party_lockfiles_resolve_patched_versions(self):
        """The runtime-chain check: manifests are not enough, the *resolved* version decides.

        Round three only compared `package.json` dependency names, and that was too weak: two of
        the nine vulnerable packages do appear in first-party lockfiles as transitive
        dependencies — `parse5` in `infinity-mega-skill` and `fast-uri` in `viking-team/motion`.
        Both resolve to the patched release (`8.1.1` and `3.1.9`), which is what makes the
        "inventory risk, not execution risk" claim true. This test keeps it true: if a first-party
        lockfile ever resolves one of these packages below its `fixed_at`, it fails.
        """
        def version_tuple(text):
            return tuple(int(part) for part in text.split(".") if part.isdigit())

        rows = json.loads((ROOT / "docs/audit/vendored-advisories.json").read_text(encoding="utf-8"))["findings"]
        watch = {row["package"]: row["fixed_at"] for row in rows if row.get("fixed_at")}
        self.assertIn("parse5", watch, "parse5 must stay in the reviewed snapshot")
        apps = ("fjcod", "bison-brand-book", "hermes", "lithos", "infinity-mega-skill",
                "viking-team/motion")
        resolved = []
        for app in apps:
            lockfile = ROOT / app / "package-lock.json"
            if not lockfile.is_file():
                continue
            packages = json.loads(lockfile.read_text(encoding="utf-8")).get("packages", {})
            for name, fixed_at in watch.items():
                installed = (packages.get(f"node_modules/{name}") or {}).get("version")
                if installed:
                    resolved.append((app, name, installed))
                    self.assertGreaterEqual(
                        version_tuple(installed), version_tuple(fixed_at),
                        f"{app} resolves {name} {installed}, below the patched {fixed_at}")
        self.assertIn(("infinity-mega-skill", "parse5"), [row[:2] for row in resolved],
                      "infinity-mega-skill is expected to carry parse5; if that changed, revisit this test")
        self.assertIn(("viking-team/motion", "fast-uri"), [row[:2] for row in resolved],
                      "viking-team/motion is expected to carry fast-uri; if that changed, revisit this test")

    def test_no_first_party_app_depends_on_a_vendored_package(self):
        """Keeps "not reachable" a fact: the advisories must stay outside the shipped apps.

        `docs/SECURITY_VENDORED_ADVISORIES.md` argues the nine rows are inventory risk, not
        execution risk. That argument only holds while no first-party manifest depends on the
        same package names; if one ever does, this fails and the reachability verdicts have to
        be re-done rather than quietly inherited.
        """
        rows = json.loads((ROOT / "docs/audit/vendored-advisories.json").read_text(encoding="utf-8"))
        vulnerable = {row["package"] for row in rows["findings"]}
        apps = ("fjcod", "bison-brand-book", "hermes", "lithos", "infinity-mega-skill",
                "viking-team/motion", "psk")
        offenders = []
        for app in apps:
            manifest = ROOT / app / "package.json"
            if not manifest.is_file():
                continue
            declared = json.loads(manifest.read_text(encoding="utf-8"))
            for section in ("dependencies", "devDependencies", "optionalDependencies"):
                offenders += [f"{app}: {name}" for name in declared.get(section, {}) if name in vulnerable]
        self.assertEqual(offenders, [], f"first-party code now depends on a vulnerable vendored package: {offenders}")

    def test_every_lockfile_is_actually_audited_by_ci(self):
        """A committed lockfile that no job audits is worse than no lockfile: it looks covered.

        `infinity-mega-skill` shipped a lockfile (jsdom) while both the dependency matrix in
        `.github/workflows/security.yml` and the local `scripts/audit/run_scans.sh` loop listed
        only the other five apps — so the app whose DOM suite we just made mandatory had no
        dependency audit anywhere. Both lists are compared against the lockfiles on disk here.
        """
        projects = ("lithos", "fjcod", "bison-brand-book", "hermes", "infinity-mega-skill",
                    "viking-team/motion")
        locked = [name for name in projects if (ROOT / name / "package-lock.json").is_file()]

        workflow = (ROOT / ".github/workflows/security.yml").read_text(encoding="utf-8")
        matrix = re.search(r"^\s*app:\s*\[([^\]]+)\]", workflow, re.M)
        self.assertIsNotNone(matrix, "security.yml must declare the dependency matrix")
        in_ci = [item.strip() for item in matrix.group(1).split(",")]

        scans = (ROOT / "scripts/audit/run_scans.sh").read_text(encoding="utf-8")
        loop = re.search(r"^for app in ([^;]+); do", scans, re.M)
        self.assertIsNotNone(loop, "run_scans.sh must keep its dependency loop")
        in_local = loop.group(1).split()

        for label, listed in (("security.yml", in_ci), ("run_scans.sh", in_local)):
            self.assertEqual(sorted(listed), sorted(locked),
                             f"{label} audits {sorted(listed)} but the lockfiles are {sorted(locked)}")


class RuntimeContract(unittest.TestCase):
    def test_every_api_handler_applies_the_rate_limiter(self):
        for name in ("tasks.js", "skills.js", "health.js"):
            text = (ROOT / "psk" / "api" / name).read_text(encoding="utf-8")
            self.assertIn("limit(req,res,", text, f"{name} must call limit(req,res,...)")

    def test_api_handlers_fail_closed_on_method_and_token(self):
        core = (ROOT / "psk" / "api" / "_core.mjs").read_text(encoding="utf-8")
        self.assertIn("timingSafeEqual", core)
        self.assertIn("503", core)

    def test_fonts_are_self_hosted(self):
        for css in (ROOT / "psk" / "public").rglob("*.css"):
            text = css.read_text(encoding="utf-8", errors="ignore")
            self.assertNotIn("fonts.googleapis.com/css", text, f"{css} must not import Google Fonts")
        self.assertTrue((ROOT / "psk" / "public" / "puria" / "fonts" / "fonts.css").is_file())


if __name__ == "__main__":
    unittest.main()
