"""H4.3: rule files change only through still-true. H6.3: session-start text has a size budget."""
import json
import os
import pathlib
import subprocess
import sys
import unittest

from test_b4 import Base, rule
from test_record import CLI, Project


class RuleFilesProtected(Base):
    def setUp(self):
        super().setUp()
        self.seed(rule("no-fix", "Never run npm run fix", mode="block",
                       scope={"commands": [["npm", "run", "lint:fix"]]}))
        self.file = str(self.root / ".still-true" / "rules" / "no-fix.json")

    def tool(self, name, path):
        return self.send("PreToolUse", tool_name=name, tool_input={"file_path": path, "content": "{}"})

    def test_edit_or_write_of_a_rule_file_is_denied(self):
        for name in ("Edit", "Write", "MultiEdit"):
            with self.subTest(name):
                out = self.tool(name, self.file)
                self.assertEqual(out.get("permissionDecision"), "deny")
                self.assertIn("still-true retire", out["permissionDecisionReason"])
        self.assertEqual(self.tool("Write", str(self.root / ".still-true" / "rules" / "new.json"))
                         .get("permissionDecision"), "deny")

    def test_reading_a_rule_file_is_fine(self):
        self.assertNotEqual(self.tool("Read", self.file).get("permissionDecision"), "deny")

    def test_shell_changes_to_rule_files_are_denied(self):
        for command in ("rm .still-true/rules/no-fix.json", "rm -rf .still-true", "mv .still-true/rules/x.json /tmp",
                        "sed -i '' 's/block/tell/' .still-true/rules/no-fix.json",
                        "echo {} > .still-true/rules/no-fix.json", "git rm -r .still-true",
                        "cd .still-true/rules && rm no-fix.json", "python3 -c 'open(\".still-true/rules/x\",\"w\")'",
                        "git checkout HEAD~1 -- .still-true"):
            with self.subTest(command):
                self.assertEqual(self.bash(command).get("permissionDecision"), "deny", command)

    def test_reading_rule_files_from_the_shell_is_fine(self):
        for command in ("cat .still-true/rules/no-fix.json", "ls .still-true/rules", "git diff .still-true",
                        "git log --oneline -- .still-true", "grep -r npm .still-true", "git add .still-true",
                        "jq .text .still-true/rules/no-fix.json", "still-true list"):
            with self.subTest(command):
                self.assertNotEqual(self.bash(command).get("permissionDecision"), "deny", command)

    def test_retire_command_is_auto_approved_once_the_person_names_the_block(self):
        self.send("UserPromptSubmit", prompt="npm run lint:fix is fine again, drop that rule")
        out = self.bash("still-true retire no-fix --why 'the person dropped it'")
        self.assertEqual(out.get("permissionDecision"), "allow")


class Retire(Project):
    def retire(self, *args):
        return subprocess.run([sys.executable, str(CLI), "retire"] + list(args), cwd=self.root,
                              capture_output=True, text=True, env=dict(os.environ))

    def test_retire_moves_the_rule_aside_with_reason_who_and_when(self):
        self.record("--new")
        rule_id = self.rules()[0]["id"]
        done = self.retire(rule_id, "--why", "the person dropped it")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.rules(), [])
        kept = json.loads((self.root / ".still-true" / "retired" / (rule_id + ".json")).read_text())
        self.assertEqual(kept["retired"]["why"], "the person dropped it")
        self.assertEqual(kept["retired"]["who"], "Test Person")

    def test_unknown_id_or_secret_reason_changes_nothing(self):
        self.record("--new")
        rule_id = self.rules()[0]["id"]
        self.assertNotEqual(self.retire("nope", "--why", "x").returncode, 0)
        self.assertNotEqual(self.retire(rule_id, "--why", "token=" + "Ab1" * 8).returncode, 0)
        self.assertEqual(len(self.rules()), 1)


class StartBudget(Base):
    def test_200_rules_stay_under_the_budget_and_say_how_many_were_left_out(self):
        self.seed(*[rule("r%03d" % i, "Rule number %d says something reasonably long about the project" % i,
                         why="a reason that is also of some length") for i in range(200)])
        text = self.send("SessionStart", source="startup")["additionalContext"]
        self.assertLess(len(text), 10000)
        self.assertRegex(text, r"\d+ more rules for everywhere did not fit")
        self.assertIn("still-true list", text)


if __name__ == "__main__":
    unittest.main()
