"""The record command: what it writes, what it refuses. Run: /usr/bin/python3 -m unittest discover -s tests"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

CLI = pathlib.Path(__file__).resolve().parents[1] / "solution" / "bin" / "still-true"
# Built at run time so no secret-shaped text sits in the repository.
FAKE_KEY = "sk-" + "a1B2c3D4" * 4
ENV_VALUE = "plain" + "words-here"


class Project(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name).resolve()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test Person"], cwd=self.root, check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def record(self, *args, rule="Run unit tests with npm run test:unit", why="same as CI", env=None):
        return subprocess.run(
            [sys.executable, str(CLI), "record", "--rule", rule, "--why", why, "--quote", "use test:unit"] + list(args),
            cwd=self.root, capture_output=True, text=True, env=dict(os.environ, **(env or {})))

    def rules(self):
        return [json.loads(p.read_text()) for p in sorted(self.root.glob(".still-true/rules/*.json"))]

    def everything_written(self):
        return "".join(p.read_text(errors="replace") for p in self.root.rglob("*")
                       if p.is_file() and ".git" not in p.parts and not p.name.startswith(".env"))


class ScriptCheckAtRecordTime(Project):
    """A blocked `npm run X` gets a script check only if script X exists when the rule is recorded."""

    def scripts(self, where, **scripts):
        folder = self.root / where
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "package.json").write_text(json.dumps({"scripts": scripts}))

    def test_script_that_exists_is_written_as_a_check(self):
        self.scripts(".", fix="eslint --fix", lint="eslint")
        self.assertEqual(self.record("--new", "--not", "npm run fix", "--use", "npm run lint", rule="No fixer").returncode, 0)
        self.assertEqual(self.rules()[0]["check"], [{"script": "fix"}])

    def test_script_in_a_sub_package_counts(self):
        self.scripts(".", lint="eslint")
        self.scripts("packages/web", fix="eslint --fix")
        self.record("--new", "--not", "pnpm run fix", "--use", "pnpm run lint", rule="No fixer")
        self.assertEqual(self.rules()[0]["check"], [{"script": "fix"}])

    def test_script_already_gone_gets_no_check_so_the_rule_applies(self):
        self.scripts(".", **{"check:lint": "eslint"})
        self.record("--new", "--not", "npm run lint", "--use", "npm run check:lint", rule="lint was renamed")
        self.assertEqual(self.rules()[0]["check"], [])
        self.assertEqual(self.rules()[0]["mode"], "block")

    def test_a_check_given_by_hand_is_not_doubled(self):
        self.scripts(".", fix="eslint --fix")
        self.record("--new", "--not", "npm run fix", "--check", "script:fix", rule="No fixer")
        self.assertEqual(self.rules()[0]["check"], [{"script": "fix"}])

    def test_no_package_json_at_all_gets_no_check(self):
        self.record("--new", "--not", "npm run fix", rule="No fixer")
        self.assertEqual(self.rules()[0]["check"], [])


class Writing(Project):
    def test_writes_who_when_why_and_scope(self):
        done = self.record("--new", "--not", "npx vitest", "--use", "npm run test:unit",
                           "--paths", "tests/**,src/**", "--check", "script:test:unit", "--until", "tag:v2")
        self.assertEqual(done.returncode, 0, done.stderr)
        rule = self.rules()[0]
        self.assertEqual(rule["who"], "Test Person")
        self.assertEqual(rule["why"], "same as CI")
        self.assertRegex(rule["when"], r"^\d{4}-\d\d-\d\d$")
        self.assertEqual(rule["scope"]["commands"], [["npx", "vitest"]])
        self.assertEqual(rule["scope"]["paths"], ["tests/**", "src/**"])
        self.assertEqual(rule["mode"], "block")
        self.assertEqual(rule["check"], [{"script": "test:unit"}])
        self.assertEqual(rule["until"], [{"tag": "v2"}])

    def test_contains_check_needs_a_file_and_a_text(self):
        self.assertNotEqual(self.record("--new", "--check", "contains:digits: 2").returncode, 0)
        self.assertEqual(self.rules(), [])
        done = self.record("--new", "--check", "contains:src/a.ts::digits: 2")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.rules()[0]["check"], [{"contains": "src/a.ts::digits: 2"}])

    def test_rule_without_a_banned_command_only_tells(self):
        self.record("--new")
        self.assertEqual(self.rules()[0]["mode"], "tell")

    def test_needs_a_relation_once_rules_exist(self):
        self.record("--new")
        done = self.record(rule="Use fixtures in tests")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(self.rules()[0]["id"], done.stdout)
        self.assertEqual(len(self.rules()), 1)

    def test_replace_keeps_one_rule_and_the_old_text(self):
        self.record("--new")
        old = self.rules()[0]["id"]
        done = self.record("--replaces", old, rule="Run unit tests with npm run unit")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.rules()), 1)
        self.assertEqual(self.rules()[0]["replaced"], ["Run unit tests with npm run test:unit"])

    def test_same_text_twice_is_refused(self):
        self.record("--new")
        self.assertNotEqual(self.record("--new").returncode, 0)
        self.assertEqual(len(self.rules()), 1)

    def test_unknown_replaced_id_writes_nothing(self):
        self.assertNotEqual(self.record("--replaces", "nope").returncode, 0)
        self.assertEqual(self.rules(), [])

    def test_retires_one_exact_claude_md_line(self):
        notes = self.root / "CLAUDE.md"
        notes.write_text("# Notes\n\nRun npm test.\nKeep it short.\n")
        done = self.record("--new", "--retire-line", "Run npm test.")
        self.assertEqual(done.returncode, 0, done.stderr)
        text = notes.read_text()
        self.assertIn("Run unit tests with npm run test:unit. Reason: same as CI.", text)
        self.assertIn("\n<!-- still-true replaced: Run npm test. -->", text)
        self.assertIn("Keep it short.", text)

    def test_retire_line_that_does_not_match_writes_nothing(self):
        (self.root / "CLAUDE.md").write_text("Run npm test.\n")
        self.assertNotEqual(self.record("--new", "--retire-line", "Run npm").returncode, 0)
        self.assertEqual(self.rules(), [])

    def test_symlinked_rule_folder_is_refused(self):
        with tempfile.TemporaryDirectory() as outside:
            (self.root / ".still-true").symlink_to(outside)
            self.assertNotEqual(self.record("--new").returncode, 0)
            self.assertEqual(os.listdir(outside), [])


class WhoWithoutAGitName(Project):
    """Who a rule came from, when git cannot say: plain words, never the bare word "user"."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name).resolve()
        self.root, self.home = base / "project", base / "home"
        self.root.mkdir()
        self.home.mkdir()
        # No git configuration of this machine is read, so git has no user name unless a test sets one.
        self.no_name = {"HOME": str(self.home), "XDG_CONFIG_HOME": str(self.home),
                        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

    def git_init(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True, env=dict(os.environ, **self.no_name))

    def retire(self, *args):
        return subprocess.run([sys.executable, str(CLI), "retire"] + list(args), cwd=self.root,
                              capture_output=True, text=True, env=dict(os.environ, **self.no_name))

    def plain(self, who):
        self.assertNotEqual(who, "user")
        self.assertIn("git", who)
        self.assertIn("user name", who)

    def test_a_project_with_no_git_user_name(self):
        self.git_init()
        done = self.record("--new", env=self.no_name)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.plain(self.rules()[0]["who"])

    def test_a_folder_without_git(self):
        done = self.record("--new", env=self.no_name)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.rules()), 1, "the rule is written in the folder itself")
        self.plain(self.rules()[0]["who"])

    def test_retiring_with_no_git_user_name(self):
        self.git_init()
        self.record("--new", env=self.no_name)
        rule_id = self.rules()[0]["id"]
        done = self.retire(rule_id, "--why", "the person dropped it")
        self.assertEqual(done.returncode, 0, done.stderr)
        kept = json.loads((self.root / ".still-true" / "retired" / (rule_id + ".json")).read_text())
        self.plain(kept["retired"]["who"])

    def test_a_git_user_name_is_still_used_when_there_is_one(self):
        self.git_init()
        subprocess.run(["git", "config", "user.name", "Test Person"], cwd=self.root, check=True)
        self.record("--new", env=self.no_name)
        self.assertEqual(self.rules()[0]["who"], "Test Person")

    def test_the_line_claude_reads_says_it_in_plain_words(self):
        self.git_init()
        self.record("--new", env=self.no_name)
        listed = subprocess.run([sys.executable, str(CLI), "list"], cwd=self.root, capture_output=True, text=True,
                                env=dict(os.environ, **self.no_name)).stdout
        self.assertNotIn("From user,", listed)
        self.assertIn("git has no user name", listed)


class Secrets(Project):
    def refused(self, done, secret):
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn(secret, done.stdout + done.stderr)
        self.assertNotIn(secret, self.everything_written())

    def test_token_shapes_and_assignments(self):
        for secret in (FAKE_KEY, "ghp_" + "Ab1" * 12, "AKIA" + "ABCD1234" * 2,
                       "the password is hunter" + "2345", "API_KEY=" + "q9w8e7r6t5",
                       "postgres://user:pw" + "1234@host/db", "Zk3" + "pQ9vLm2xRt7wYb4n" + "Hs6cJd8f"):
            with self.subTest(secret[:6]):
                self.refused(self.record("--new", why=secret), secret)

    def test_value_from_a_nested_env_file(self):
        (self.root / "app").mkdir()
        (self.root / "app" / ".env.local").write_text('SERVICE_NAME="%s"\n' % ENV_VALUE)
        self.refused(self.record("--new", why="because " + ENV_VALUE), ENV_VALUE)

    def test_value_of_a_secret_named_environment_variable(self):
        self.refused(self.record("--new", why="use " + ENV_VALUE, env={"MY_TOKEN": ENV_VALUE}), ENV_VALUE)

    def test_secret_in_a_retired_line_is_not_copied(self):
        (self.root / "CLAUDE.md").write_text("Deploy with %s\n" % FAKE_KEY)
        done = self.record("--new", "--retire-line", "Deploy with " + FAKE_KEY)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(self.rules(), [])

    def test_argument_errors_do_not_echo_input(self):
        done = self.record("--new", "--bogus", FAKE_KEY)
        self.refused(done, FAKE_KEY)

    def test_ordinary_text_passes(self):
        for i, text in enumerate(("The token names live in src/shared/config/tokens.ts",
                                  "Password reset is covered by e2e tests",
                                  "Keep timeFractionDigits at 2 in RACING_CONFIG.formatting",
                                  "See docs/adr/0012-copy-centralization.md")):
            with self.subTest(i):
                done = self.record("--new", rule=text)
                self.assertEqual(done.returncode, 0, done.stderr)


if __name__ == "__main__":
    unittest.main()
