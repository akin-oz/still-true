"""What the careful read needs: every kept rule says why, where it came from and where it applies."""
import os
import subprocess
import sys
import unittest

from test_record import CLI, Project


class Readable(Project):
    def test_applies_is_written_in_plain_words(self):
        self.record("--new", rule="Commit messages in English")
        self.record("--new", "--separate", "--paths", "lib/help.js,docs/*.md", rule="Keep help docs in step")
        self.record("--new", "--separate", "--not", "npm run fix", "--use", "npm run check:lint", rule="No fixer")
        self.record("--new", "--separate", "--words", "release", rule="Breaking changes go first")
        self.record("--new", "--separate", "--runs", "npm run test:smoke", rule="Prepare the smoke fixtures first")
        applies = {r["text"]: r["applies"] for r in self.rules()}
        self.assertEqual(applies["Prepare the smoke fixtures first"], "running npm run test:smoke")
        self.assertEqual(applies["Commit messages in English"], "everywhere in this project")
        self.assertEqual(applies["Keep help docs in step"], "files matching lib/help.js, docs/*.md")
        self.assertEqual(applies["No fixer"], "the command npm run fix")
        self.assertEqual(applies["Breaking changes go first"], "tasks that mention release")

    def test_claude_md_line_carries_reason_and_rule_id(self):
        notes = self.root / "CLAUDE.md"
        notes.write_text("Run npm test.\n")
        self.assertEqual(self.record("--new", "--retire-line", "Run npm test.").returncode, 0)
        rule_id = self.rules()[0]["id"]
        line = notes.read_text().splitlines()[0]
        self.assertEqual(line, "Run unit tests with npm run test:unit. Reason: same as CI. (still-true rule %s, "
                               "Test Person, %s)" % (rule_id, self.rules()[0]["when"]))

    def test_reason_not_given_is_left_out_of_claude_md(self):
        notes = self.root / "CLAUDE.md"
        notes.write_text("Run npm test.\n")
        self.record("--new", "--retire-line", "Run npm test.", why="not given")
        self.assertNotIn("Reason", notes.read_text().splitlines()[0])

    def test_reason_cannot_open_a_comment_in_claude_md(self):
        (self.root / "CLAUDE.md").write_text("Run npm test.\n")
        done = self.record("--new", "--retire-line", "Run npm test.", why="because <!-- hidden")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual((self.root / "CLAUDE.md").read_text(), "Run npm test.\n")


class ClaudeMdLineFollowsItsRule(Project):
    """A line the plugin wrote into CLAUDE.md must not outlive the rule it names."""

    def setUp(self):
        super().setUp()
        self.notes = self.root / "CLAUDE.md"
        self.notes.write_text("# Notes\n\n- Run npm test.\n- Keep commits small.\n")
        done = self.record("--new", "--retire-line", "- Run npm test.", rule="For tests, run node --test directly",
                           why="npm test also lints")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.first = self.rules()[0]["id"]

    def retire(self, rule_id, why="the person dropped it"):
        return subprocess.run([sys.executable, str(CLI), "retire", rule_id, "--why", why], cwd=self.root,
                              capture_output=True, text=True, env=dict(os.environ))

    def test_the_new_line_keeps_the_list_marker(self):
        self.assertTrue(self.notes.read_text().splitlines()[2].startswith("- For tests, run node --test directly."))

    def test_replacing_the_rule_rewrites_its_line(self):
        done = self.record("--replaces", self.first, rule="For tests, run npm run test:unit", why="CI uses it")
        self.assertEqual(done.returncode, 0, done.stderr)
        new = self.rules()[0]
        lines = self.notes.read_text().splitlines()
        self.assertEqual(lines[2], "- For tests, run npm run test:unit. Reason: CI uses it. (still-true rule %s, "
                                   "Test Person, %s)" % (new["id"], new["when"]))
        self.assertNotIn("(still-true rule %s," % self.first, self.notes.read_text())
        self.assertNotIn("node --test", "\n".join(l for l in lines if "<!--" not in l))
        self.assertEqual(lines[3], "<!-- still-true replaced: - Run npm test. -->")
        self.assertEqual(lines[4], "- Keep commits small.")
        self.assertEqual(len(lines), 5)
        self.assertIn("CLAUDE.md", done.stdout)

    def test_retiring_the_rule_removes_its_line_and_keeps_the_old_text_in_the_comment(self):
        done = self.retire(self.first)
        self.assertEqual(done.returncode, 0, done.stderr)
        text = self.notes.read_text()
        self.assertNotIn("still-true rule", text)
        self.assertNotIn("node --test", text)
        self.assertEqual(text.splitlines(), ["# Notes", "", "<!-- still-true replaced: - Run npm test. -->",
                                             "- Keep commits small."])
        self.assertIn("CLAUDE.md", done.stdout)

    def test_a_replacement_that_would_open_a_comment_changes_nothing(self):
        before = self.notes.read_text()
        done = self.record("--replaces", self.first, rule="For tests, run npm run test:unit", why="see <!-- this")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(self.notes.read_text(), before)
        self.assertEqual(self.rules()[0]["id"], self.first)

    def test_rules_without_a_line_leave_claude_md_alone(self):
        self.record("--new", "--separate", rule="Commit messages in English", why="team rule")
        other = [r["id"] for r in self.rules() if r["id"] != self.first][0]
        before = self.notes.read_bytes()
        self.assertEqual(self.record("--replaces", other, rule="Commit messages in plain English").returncode, 0)
        self.assertEqual(self.retire(self.rules()[0]["id"] if self.rules()[0]["id"] != self.first
                                     else self.rules()[1]["id"]).returncode, 0)
        self.assertEqual(self.notes.read_bytes(), before)

    def test_windows_line_ends_are_kept(self):
        self.notes.write_bytes(self.notes.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.record("--replaces", self.first, rule="For tests, run npm run test:unit").returncode, 0)
        data = self.notes.read_bytes()
        self.assertEqual(data.count(b"\r\n"), data.count(b"\n"))
        self.assertEqual(self.retire(self.rules()[0]["id"]).returncode, 0)
        data = self.notes.read_bytes()
        self.assertEqual(data.count(b"\r\n"), data.count(b"\n"))
        self.assertNotIn(b"still-true rule", data)


class FailureNeverBlocks(Project):
    def test_not_from_a_failure_becomes_a_show_once_rule(self):
        done = self.record("--new", "--source", "failure", "--not", "node --test tests/", "--use", "node --test",
                           rule="Run node --test without the folder")
        self.assertEqual(done.returncode, 0, done.stderr)
        rule = self.rules()[0]
        self.assertEqual(rule["mode"], "tell")
        self.assertEqual(rule["scope"]["commands"], [])
        self.assertEqual(rule["scope"]["runs"], [["node", "--test", "tests/"]])


if __name__ == "__main__":
    unittest.main()
