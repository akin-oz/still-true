"""More forms the block matcher must read, and block rules named at session start, so that Claude knows a
block even when a command is written in a form the matcher cannot read."""
import sys
import unittest

from test_b4 import Base, rule

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import block  # noqa: E402

FIX = [["npm", "run", "lint:fix"]]


class Forms(unittest.TestCase):
    def blocked(self, banned, command, use=""):
        return block.matches(banned, command, use)

    def test_behind_timeout(self):
        for command in ("timeout 60 npm run lint:fix", "gtimeout 60 npm run lint:fix",
                        "timeout -k 5 60 npm run lint:fix", "timeout --signal=KILL 30s npm run lint:fix",
                        "timeout -s KILL 30s pnpm run lint:fix", "timeout 60 sh -c 'npm run lint:fix'"):
            with self.subTest(command):
                self.assertTrue(self.blocked(FIX, command))
        self.assertFalse(self.blocked(FIX, "timeout 60 npm run lint"))

    def test_after_shell_keywords(self):
        for command in ("if npm run lint; then npm run lint:fix; fi", "for f in a b; do npm run lint:fix; done",
                        "if npm run lint:fix; then echo ok; fi", "while npm run lint:fix; do sleep 1; done",
                        "npm run lint || { npm run lint:fix; }", "! npm run lint:fix",
                        "if x; then y; else npm run lint:fix; fi", "if x; then y; elif npm run lint:fix; then z; fi"):
            with self.subTest(command):
                self.assertTrue(self.blocked(FIX, command))
        for command in ("echo then npm run lint:fix", "if npm run lint; then echo ok; fi"):
            with self.subTest(command):
                self.assertFalse(self.blocked(FIX, command))

    def test_the_short_form_of_a_script_is_the_same_script(self):
        for command in ("pnpm lint:fix", "yarn lint:fix", "bun lint:fix", "pnpm run lint:fix",
                        "pnpm --filter web lint:fix", "pnpm -r run lint:fix", "timeout 60 pnpm lint:fix"):
            with self.subTest(command):
                self.assertTrue(self.blocked(FIX, command))
        for command in ("pnpm run lint:fix", "npm run lint:fix", "yarn lint:fix"):
            with self.subTest("banned short, " + command):
                self.assertTrue(self.blocked([["pnpm", "lint:fix"]], command))

    def test_npm_test_start_stop_restart_are_scripts(self):
        self.assertTrue(self.blocked([["npm", "test"]], "npm run test"))
        self.assertTrue(self.blocked([["npm", "run", "test"]], "npm test"))
        self.assertTrue(self.blocked([["npm", "run", "test"]], "npm t"))
        self.assertTrue(self.blocked([["npm", "run", "test"]], "pnpm test"))
        self.assertTrue(self.blocked([["npm", "run", "start"]], "yarn start"))

    def test_a_built_in_subcommand_is_not_a_script(self):
        for banned, command in ((["npm", "run", "install"], "pnpm install"), (["npm", "run", "build"], "bun build ./a.ts"),
                                (["npm", "run", "test"], "bun test"), (["npm", "run", "add"], "yarn add left-pad"),
                                (["npm", "run", "lint:fix"], "pnpm add lint:fix"), (["npm", "run", "ci"], "npm ci"),
                                (["npm", "run", "install"], "npm install")):
            with self.subTest(command):
                self.assertFalse(self.blocked([banned], command))

    def test_the_replacement_still_runs_behind_them(self):
        ban, use = [["pytest"]], "uv run pytest"
        for command in ("timeout 120 uv run pytest -q", "if true; then uv run pytest; fi", "CI=1 uv run pytest"):
            with self.subTest(command):
                self.assertFalse(self.blocked(ban, command, use))
        self.assertTrue(self.blocked(ban, "timeout 120 pytest -q", use))


class BlocksNamedAtSessionStart(Base):
    def setUp(self):
        super().setUp()
        self.seed(rule("no-fix", "Never run the lint fixer", mode="block", use="npm run lint",
                       scope={"commands": [["npm", "run", "lint:fix"]], "paths": [], "words": [], "runs": []}),
                  rule("api-zod", "Validate API input with zod",
                       scope={"commands": [], "paths": ["src/api/**"], "words": [], "runs": []}))

    def test_a_block_rule_is_one_line_with_its_command_and_what_to_use(self):
        text = self.send("SessionStart", source="startup")["additionalContext"]
        line = [l for l in text.splitlines() if "no-fix" in l]
        self.assertEqual(len(line), 1)
        self.assertIn("`npm run lint:fix`", line[0])
        self.assertIn("Never run the lint fixer", line[0])
        self.assertIn("npm run lint", line[0].split("lint:fix`", 1)[1])

    def test_rules_for_files_are_still_left_out_and_counted(self):
        text = self.send("SessionStart", source="startup")["additionalContext"]
        self.assertNotIn("zod", text)
        self.assertIn("1 more rules apply only to some files or tasks", text)

    def test_a_subagent_gets_the_block_line_too(self):
        text = self.send("SubagentStart", agent="sub-1").get("additionalContext", "")
        self.assertIn("`npm run lint:fix`", text)

    def test_the_block_still_denies_as_before(self):
        self.send("SessionStart", source="startup")
        self.assertEqual(self.bash("pnpm lint:fix").get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
