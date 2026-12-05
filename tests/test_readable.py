"""What the careful read needs: every kept rule says why, where it came from and where it applies."""
import unittest

from test_record import Project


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
