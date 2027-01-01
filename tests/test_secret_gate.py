"""The secret gate's one exclusion must be provably narrow.

`run_scans.sh` used to fail on `main` itself: detect-secrets flagged 45 lines in
`integrations/`, all of them generated `pinned_commit` / `doc_sha256` fields. The tempting
fixes are per-file baselines or per-line regexes; both hide anything a later edit puts in
the same file or line. `scripts/audit/secret_gate.py` excludes a finding only when the
whole line is a single generated field with a pure-hex value.

The tests below prove both halves of that contract: the generated lines are dropped, and
everything else — including a token smuggled onto the same line as a pin — is reported.
"""
import importlib.util
import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    'secret_gate', pathlib.Path(__file__).resolve().parents[1] / 'scripts/audit/secret_gate.py')
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)

SHA1 = '59e4f2ae85de7e7318a5e6bdcf3a34584c4b7582'  # pragma: allowlist secret — a git commit id fixture
SHA256 = 'a' * 64
has_hook = shutil.which('detect-secrets-hook') is not None


class StructuredPinRules(unittest.TestCase):
    def test_generated_pin_lines_are_recognised(self):
        for line in (
            f'      "pinned_commit": "{SHA1}",\n',
            f'    "doc_sha256": "{SHA256}"\n',
            f'"pinned_commit": "{SHA1}"',
        ):
            with self.subTest(line=line):
                self.assertTrue(GATE.is_structured_git_pin(line))

    def test_nothing_else_is_recognised(self):
        """Every case here is a line the gate must keep reporting."""
        cases = {
            'token alone': '      "token": "ghp_' + 'z' * 36 + '",\n',
            'pin plus token': f'      "pinned_commit": "{SHA1}", "token": "ghp_' + 'z' * 36 + '",\n',
            'pin plus comment': f'      "pinned_commit": "{SHA1}",  // added by hand\n',
            'non-hex value in the pin field': '      "pinned_commit": "AKIA' + 'Z' * 16 + '",\n',
            'short hex': '      "pinned_commit": "abc123",\n',
            'prefixed hex': '      "pinned_commit": "x' + SHA1 + '",\n',
            'different field name': f'      "commit": "{SHA1}",\n',
            'pin as a substring of a longer line': f'{{"pinned_commit": "{SHA1}"}} trailing\n',
        }
        for name, line in cases.items():
            with self.subTest(name):
                self.assertFalse(GATE.is_structured_git_pin(line), line)


class SelectionRules(unittest.TestCase):
    def finding(self, filename, line_number=1, kind='Base64 High Entropy String'):
        return {'file': filename, 'line_number': line_number, 'type': kind, 'hashed_secret': 'h'}

    def test_unreadable_line_is_kept(self):
        """Fail closed: a finding we cannot inspect must never be silently dropped."""
        kept = GATE.select([self.finding('gone.json')], lambda name, number: None)
        self.assertEqual(len(kept), 1)

    def test_baselined_findings_stay_baselined(self):
        finding = self.finding('known.json')
        key = (finding['file'], finding['line_number'], finding['type'], finding['hashed_secret'])
        self.assertEqual(GATE.select([finding], lambda name, number: '"x": "y"', {key}), [])

    def test_flat_scan_shape(self):
        payload = {'results': {'a.json': [{'type': 'T', 'line_number': 3, 'hashed_secret': 'h'}]}}
        self.assertEqual(GATE.flatten(payload), [
            {'file': 'a.json', 'line_number': 3, 'type': 'T', 'hashed_secret': 'h'}])


@unittest.skipUnless(has_hook, 'detect-secrets-hook is not installed')
class AdversarialFixtures(unittest.TestCase):
    """End to end: the real detector, a throwaway repository, four fixtures."""

    FIXTURES = {
        # generated metadata exactly as integrations/global-registry writes it
        'pins.json': '{\n  "entry": {\n    "pinned_commit": "' + SHA1 + '"\n  }\n}\n',
        # the attack this whole design is about: a real token on the pin's line
        'pin_and_token.json': '{\n  "pinned_commit": "' + SHA1 + '", "token": "ghp_' + 'z' * 36 + '"\n}\n',
        'token.json': '{\n  "token": "ghp_' + 'z' * 36 + '"\n}\n',
        'aws.json': '{\n  "aws_access_key_id": "AKIA' + 'Z' * 16 + '"\n}\n',
    }

    def test_only_the_generated_line_is_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            (root / '.secrets.baseline').write_text(json.dumps({
                'version': '1.5.0',
                'plugins_used': [{'name': 'Base64HighEntropyString', 'limit': 4.5},
                                 {'name': 'HexHighEntropyString', 'limit': 3.0},
                                 {'name': 'AWSKeyDetector'},
                                 {'name': 'GitHubTokenDetector'}],
                'results': {},
            }), encoding='utf-8')
            for name, content in self.FIXTURES.items():
                (root / name).write_text(content, encoding='utf-8')
            subprocess.run(['git', 'add', '--'] + sorted(self.FIXTURES), cwd=root, check=True)

            findings = GATE.flatten(GATE.scan_hook(sorted(self.FIXTURES), root=root))
            self.assertTrue(findings, 'the fixtures must trip the detector at all')
            kept = {finding['file'] for finding in GATE.select(findings, GATE.read_line_factory(root))}

            self.assertNotIn('pins.json', kept, 'generated pins must not be reported')
            self.assertIn('pin_and_token.json', kept, 'a token sharing a pin line must still be reported')
            self.assertIn('token.json', kept)
            self.assertIn('aws.json', kept)


if __name__ == '__main__':
    unittest.main()
