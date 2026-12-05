"""One test per finding of the B2 reliability review (5 Dec). Numbers match the review."""
import json
import os
import pathlib
import subprocess
import tempfile
import unittest

from test_hook import ALLOWED, hook
from test_record import Project

TAIL = "q7w8" + "e9r0"


class F1EnvValuesWithComments(Project):
    def test_value_followed_by_comment_or_punctuation_is_refused(self):
        value = "abcd" + "1234efgh"
        for line in ("API_KEY=%s # prod", 'API_KEY="%s" # prod', "API_KEY=%s;"):
            with self.subTest(line):
                (self.root / ".env").write_text(line % value + "\n")
                self.assertNotEqual(self.record("--new", rule="Use %s here" % value).returncode, 0)
                self.assertNotIn(value, self.everything_written())


class F2CommonSecretsPass(Project):
    def test_each_form_is_refused(self):
        letters = "abcdefghij" + "klmnopqrstuvwx"
        cases = {
            "stripe live": "sk_live_" + letters + "1234",
            "gitlab": "glpat-" + "Ab1" * 8,
            "webhook": "whsec_" + "Ab1" * 10,
            "huggingface": "hf_" + "Ab1" * 10,
            "aws temporary": "ASIA" + "ABCD1234" * 2,
            "sendgrid": "SG." + "Ab1" * 7 + "." + "Cd2" * 14,
            "long hex": "9f86d081" * 4,
            "password for x is": "the password for staging is Tr0ub" + "4dor4821",
            "password was": "the password was Tr0ub" + "4dor4821",
            "pwd=": "pwd=" + TAIL,
            "word password": "DB_PASSWORD=" + "correct-horse-battery",
            "empty url user": "redis://:" + TAIL + "@host:6379",
            "curl -u": "curl -u admin:" + TAIL + " https://host",
            "--password": "mysql --password " + TAIL,
            "client_secret": 'client_secret "Abc' + '123456xyz"',
            "aws secret with slash": "wJalrXUtnFEMI/K7MD" + "ENG/bPxRfiCYzzzzKEY",
        }
        for name, secret in cases.items():
            with self.subTest(name):
                done = self.record("--new", rule="Rule for case " + name, why=secret)
                self.assertNotEqual(done.returncode, 0, name)
                self.assertNotIn(secret, self.everything_written())


class F3OrdinaryRulesRefused(Project):
    def test_each_ordinary_rule_is_recorded(self):
        for text in ("Run as" "k-before-deploying-to-production first",
                     "Fill in ris" "k-assessment-checklist before a release",
                     "tas" "k-management-service owns the queue",
                     "dis" "k-usage-reporting-tool runs nightly",
                     "Use Bear" "er authentication-middleware on every route",
                     "Design token: src/theme/v2/colors.ts holds the colours",
                     "Set password = process.env.DB_PASS_2 and never inline it",
                     "Keep testOAuth2LoginFlowForIE11Users in the suite"):
            with self.subTest(text):
                done = self.record("--new", rule=text)
                self.assertEqual(done.returncode, 0, done.stderr)


class F4PlainEnvValuesBlockRules(Project):
    def test_values_of_ordinary_env_keys_do_not_block(self):
        (self.root / ".env").write_text(
            "APP_NAME=furlong\nPKG=pnpm-workspace\nAPI_BASE=/api/v1\nOWNER=Test Person\n")
        (self.root / "package.json").write_text('{"name": "furlong", "w": "pnpm-workspace", "base": "/api/v1"}')
        subprocess.run(["git", "add", "package.json"], cwd=self.root, check=True)
        for text in ("furlong tests run with npm run test:unit", "This is a pnpm-workspace repo",
                     "All routes start with /api/v1"):
            with self.subTest(text):
                done = self.record("--new", rule=text)
                self.assertEqual(done.returncode, 0, done.stderr)


class F4StillStrict(Project):
    def test_uncommitted_or_secret_named_values_are_refused(self):
        value = "plain" + "words-here"
        (self.root / ".env").write_text("SERVICE_NAME=%s\n" % value)
        self.assertNotEqual(self.record("--new", rule="Use " + value).returncode, 0)
        (self.root / "notes.txt").write_text(value)
        subprocess.run(["git", "add", "notes.txt"], cwd=self.root, check=True)
        (self.root / ".env").write_text("SERVICE_TOKEN=%s\n" % value)
        self.assertNotEqual(self.record("--new", rule="Use " + value).returncode, 0)


class F5BrokenRuleFileOverwritten(Project):
    def test_unreadable_file_with_the_same_name_is_left_alone(self):
        folder = self.root / ".still-true" / "rules"
        folder.mkdir(parents=True)
        theirs = "<<<<<<< ours\n{}\n=======\n{}\n>>>>>>> theirs\n"
        (folder / "never-push-to-main.json").write_text(theirs)
        done = self.record("--new", rule="Never push to main")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((folder / "never-push-to-main.json").read_text(), theirs)


class HookCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name).resolve()
        self.root, self.other = base / "project", base / "other"
        for folder in (self.root, self.other):
            folder.mkdir()
            subprocess.run(["git", "init", "-q"], cwd=folder, check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def decide(self, command, cwd=None):
        return hook({"hook_event_name": "PreToolUse", "tool_name": "Bash", "cwd": str(cwd or self.root),
                     "tool_input": {"command": command}}, self.root)


class F6WritesAnotherProject(HookCase):
    def test_not_approved_when_the_shell_is_outside_the_project(self):
        self.assertIsNone(self.decide(ALLOWED[0], cwd=self.other))

    def test_still_approved_from_a_folder_inside_the_project(self):
        (self.root / "src").mkdir()
        self.assertIsNotNone(self.decide(ALLOWED[0], cwd=self.root / "src"))


class CdThenSemicolon(HookCase):
    """Seen in a capture run: `cd <project>; still-true record ...`. If cd fails, record runs where the shell is."""

    def test_approved_when_the_shell_is_already_in_the_project(self):
        self.assertIsNotNone(self.decide("cd %s; %s" % (self.root, ALLOWED[0])))

    def test_not_approved_when_the_shell_is_elsewhere(self):
        self.assertIsNone(self.decide("cd %s; %s" % (self.root, ALLOWED[0]), cwd=self.other))

    def test_and_and_still_works_from_elsewhere(self):
        self.assertIsNotNone(self.decide("cd %s && %s" % (self.root, ALLOWED[0]), cwd=self.other))


class F7DotDotThroughSymlink(HookCase):
    def test_cd_with_dot_dot_is_not_approved(self):
        (self.root / "sub").mkdir()
        (self.other / "link").symlink_to(self.root / "sub")
        self.assertIsNone(self.decide("cd %s/link/.. && %s" % (self.other, ALLOWED[0])))


class F8ClaudeMdDamage(Project):
    def retire(self, content, line):
        notes = self.root / "CLAUDE.md"
        notes.write_bytes(content)
        done = self.record("--new", "--retire-line", line)
        self.assertEqual(done.returncode, 0, done.stderr)
        return notes

    def test_windows_line_endings_are_kept(self):
        notes = self.retire(b"# Notes\r\nRun npm test.\r\nKeep it short.\r\n", "Run npm test.")
        self.assertNotIn(b"\n", notes.read_bytes().replace(b"\r\n", b""))

    def test_file_mode_is_kept(self):
        notes = self.root / "CLAUDE.md"
        notes.write_text("Run npm test.\n")
        notes.chmod(0o600)
        self.assertEqual(self.record("--new", "--retire-line", "Run npm test.").returncode, 0)
        self.assertEqual(notes.stat().st_mode & 0o777, 0o600)

    def test_old_line_cannot_close_the_comment_early(self):
        text = self.retire(b"flow a ---> b\n", "flow a ---> b").read_text()
        start = text.index("<!-- still-true replaced:")
        self.assertEqual(text.index("-->", start + 4), text.rindex("-->"))


class F9PathLookalike(HookCase):
    """Unverified in the review. Required here: no auto-approval if the project ships its own `still-true`."""

    def test_not_approved_when_the_project_has_a_program_of_that_name(self):
        for place in ("still-true", "bin/still-true", "node_modules/.bin/still-true"):
            with self.subTest(place):
                decoy = self.root / place
                decoy.parent.mkdir(parents=True, exist_ok=True)
                decoy.write_text("#!/bin/sh\n")
                decoy.chmod(0o755)
                self.assertIsNone(self.decide(ALLOWED[0]))
                decoy.unlink()


class F10SessionIdAndImports(Project):
    def test_secret_shaped_session_id_is_not_written(self):
        secret = "ghp_" + "Ab1" * 12
        self.record("--new", env={"CLAUDE_CODE_SESSION_ID": secret})
        self.assertNotIn(secret, self.everything_written())

    def test_rule_that_would_become_an_import_or_comment_is_refused(self):
        for rule in ("@~/.ssh/config", "<!-- hidden"):
            with self.subTest(rule):
                (self.root / "CLAUDE.md").write_text("Old line.\n")
                done = self.record("--new", "--retire-line", "Old line.", rule=rule)
                self.assertNotEqual(done.returncode, 0)
                self.assertEqual((self.root / "CLAUDE.md").read_text(), "Old line.\n")


if __name__ == "__main__":
    unittest.main()
