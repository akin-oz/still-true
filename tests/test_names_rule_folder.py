"""The guard on .still-true/: a command that only reads or names the folder passes, one that changes it is denied.

Before, a read with `2>/dev/null` and a commit message that mentions the folder were denied, because any `>`
and any git subcommand outside a short list counted as a change. Now a redirection is read for what it is
(where it writes), and a message is not a path. `git clean` is not covered here: it does not name the folder.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import block  # noqa: E402

from test_b4 import Base, rule  # noqa: E402

# The five commands the developer named.
NAMED_PASS = (
    "ls .still-true/rules 2>/dev/null",
    "cat .still-true/rules/x.json",
    "git add .still-true",
    "git commit -m 'add .still-true rule'",
    "git log -- .still-true",
)
ALSO_PASS = (
    "ls -la .still-true/ 2> /dev/null",
    "ls .still-true 2>&1 | head -5",
    "ls .still-true/rules 2>/dev/null || echo 'no rules yet'",
    "cat .still-true/rules/*.json 2>/dev/null | jq .text",
    "cat .still-true/rules/x.json > /tmp/copy.json",
    "git status --short .still-true 2>/dev/null",
    "git diff --stat -- .still-true > /tmp/d.txt",
    "git --no-pager log --oneline -- .still-true",
    "git add .still-true && git commit -m 'chore: add .still-true rule'",
    "git commit -m 'add rule' -- .still-true",
    "git commit -m \"$(cat <<'EOF'\nAdd the .still-true rule for lint\n\nEOF\n)\"",
    "echo 'rules live in .still-true/rules'",
    "printf '%s\\n' 'see .still-true/rules' >> notes.md",
    "test -d .still-true && echo yes",
    "[ -d .still-true ] || echo none",
    "find .still-true -name '*.json'",
    "wc -l .still-true/rules/*.json",
    "grep -rn 'lint:fix' .still-true 2>/dev/null",
    "cd .still-true/rules && ls 2>/dev/null",
    "cd .still-true && cat rules/x.json > /dev/null",
    "git commit -m 'move a -> b in .still-true'",
    "grep -c 'a>b' .still-true/rules/x.json",
    "git commit -m 'add .still-true rule' && git push",
    "find .still-true -name '*.json' | wc -l",
    "test -d .still-true && ls .still-true | head -3",
)
# The five kinds the developer named, then others that were denied before and must stay denied.
NAMED_DENY = (
    "rm .still-true/rules/x.json",
    "rm -rf .still-true",
    "mv .still-true/rules/x.json /tmp/",
    "sed -i '' 's/block/tell/' .still-true/rules/x.json",
    "echo {} > .still-true/rules/x.json",
    "git checkout -- .still-true",
)
ALSO_DENY = (
    "echo {} >.still-true/rules/x.json",
    "echo {} >> .still-true/rules/x.json",
    "ls 2> .still-true/rules/x.json",
    "ls .still-true &> .still-true/out",
    "cat a.json >| .still-true/rules/x.json",
    "cat a.json>.still-true/rules/x.json",                   # no space before the redirection
    "echo hi>>.still-true/rules/x.json",
    "cd .still-true/rules && echo hi>x.json",
    "bat --pager 'rm -rf .still-true' README.md",            # a reader that can run a program
    # A program that prints the folder's name, feeding one that changes files.
    "echo .still-true/rules/x.json | xargs rm",
    "printf '%s\\n' 'rm -rf .still-true' | sh",
    "find .still-true -name '*.json' | xargs rm",
    "rm -rf $(echo .still-true)",
    "rm -rf `dirname .still-true/rules`",
    # A redirection whose target is worked out when the command runs.
    "echo a > $(echo .still-true/rules/x.json)",
    "ls .still-true > \"$OUT\"",
    "git grep -O'rm -rf' lint .still-true",
    "git log > .still-true/rules/x.json",                    # passed before: any redirect after a git read did
    "git diff -- .still-true >> .still-true/rules/x.json",   # passed before, for the same reason
    "cd .still-true/rules && echo {} > x.json",
    "cd .still-true/rules && git log > x.json",
    "cd .still-true/rules && rm x.json",
    "cp a.json .still-true/rules/a.json",
    "tee .still-true/rules/x.json < in.json",
    "git rm -r .still-true",
    "git restore .still-true",
    "git checkout HEAD~1 -- .still-true",
    "git stash -- .still-true",
    "git commit -m \"$(rm -rf .still-true)\"",
    "git commit -m 'x' && rm -rf .still-true",
    "echo `rm -rf .still-true`",
    "find .still-true -delete",
    "find .still-true -name '*.json' -exec rm {} +",
    "python3 -c 'open(\".still-true/rules/x\",\"w\")'",
    "touch .still-true/rules/new.json",
    "chmod -R 000 .still-true",
    "cat > .still-true/rules/x.json <<EOF\n{}\nEOF",
    "bash <<EOF\nrm -rf .still-true\nEOF",
    "ls '.still-true",                                       # cannot be read: when unsure, deny
)


class TouchesRules(unittest.TestCase):
    def test_the_commands_the_developer_named_pass(self):
        for command in NAMED_PASS:
            with self.subTest(command):
                self.assertFalse(block.touches_rules(command), command)

    def test_other_commands_that_only_read_or_name_the_folder_pass(self):
        for command in ALSO_PASS:
            with self.subTest(command):
                self.assertFalse(block.touches_rules(command), command)

    def test_the_changes_the_developer_named_are_denied(self):
        for command in NAMED_DENY:
            with self.subTest(command):
                self.assertTrue(block.touches_rules(command), command)

    def test_other_changes_are_denied(self):
        for command in ALSO_DENY:
            with self.subTest(command):
                self.assertTrue(block.touches_rules(command), command)


class ThroughTheHook(Base):
    def setUp(self):
        super().setUp()
        self.seed(rule("x", "Never run npm run lint:fix", mode="block", use="npm run lint",
                       scope={"commands": [["npm", "run", "lint:fix"]], "paths": [], "words": [], "runs": []}))

    def test_reading_and_naming_is_not_denied(self):
        for command in NAMED_PASS + ALSO_PASS:
            with self.subTest(command):
                self.assertNotIn(self.bash(command).get("permissionDecision"), ("deny", "ask"), command)

    def test_changing_is_denied_with_the_way_in(self):
        for command in NAMED_DENY + ALSO_DENY:
            with self.subTest(command):
                out = self.bash(command)
                self.assertEqual(out.get("permissionDecision"), "deny", command)
                self.assertIn("still-true record", out.get("permissionDecisionReason", ""))


if __name__ == "__main__":
    unittest.main()
