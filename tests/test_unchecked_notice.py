"""A condition that cannot be checked keeps its rule applied, and session start says so.

Before, such a rule was applied in silence: nobody learned that the plugin could no longer tell when it stops
applying. Now session start has one line for it: which rule, which condition, why. It is said at session
start only, not with every prompt or tool call.
"""
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import state  # noqa: E402

from test_b4 import Base, rule  # noqa: E402

LINT_FIX = {"commands": [["npm", "run", "lint:fix"]], "paths": [], "words": [], "runs": []}
LINE = r"^still-true: rule %s is still applied, but (.+)\. Say this to the person once\.$"


def block(rule_id="no-lint-fix", **fields):
    return rule(rule_id, "Never run npm run lint:fix", mode="block", use="npm run lint", scope=LINT_FIX, **fields)


class AtSessionStart(Base):
    def start(self):
        return self.send("SessionStart", source="startup").get("additionalContext", "")

    def notice(self, rule_id="no-lint-fix"):
        found = re.search(LINE % re.escape(rule_id), self.start(), re.M)
        self.assertIsNotNone(found, "no notice for rule %s" % rule_id)
        return found.group(1)

    def assert_still_blocks(self):
        out = self.bash("npm run lint:fix")
        self.assertEqual(out.get("permissionDecision"), "deny", out)

    def test_a_condition_that_cannot_be_read_is_named_and_the_rule_still_applies(self):
        self.seed(block(check=["script:lint:fix"]))            # text where the rule file needs {KIND: VALUE}
        said = self.notice()
        self.assertIn("condition 1 of its `check`", said)
        self.assertIn("not written as one KIND with a VALUE", said)
        self.assert_still_blocks()

    def test_a_path_that_leads_outside_through_a_symlink(self):
        outside = self.root.parent / "elsewhere"
        outside.mkdir()
        os.symlink(str(outside), str(self.root / "shared"))
        self.seed(block(until=[{"path": "shared/done.txt"}]))
        said = self.notice()
        self.assertIn("`path shared/done.txt`", said)
        self.assertIn("a symlink leads it outside the project", said)
        self.assert_still_blocks()

    def test_each_reason_is_said_in_words(self):
        (self.root / "package.json").unlink()
        cases = (
            ({"check": [{"path": "../outside.txt"}]}, "`path ../outside.txt`", "it is outside the project"),
            ({"check": [{"script": "lint:fix"}]}, "`script lint:fix`", "no package.json"),
            ({"until": [{"date": "next friday"}]}, "`date next friday`", "not a date"),
            ({"check": [{"branch": "main"}]}, "`branch main`", "does not know this kind of condition"),
            ({"until": [{"path": 7}]}, "condition 1 of its `until`", "not written as one KIND with a VALUE"),
        )
        for fields, which, why in cases:
            with self.subTest(fields):
                self.seed(block(**fields))
                said = self.notice()
                self.assertIn(which, said)
                self.assertIn(why, said)
                self.assert_still_blocks()

    def test_a_rule_for_everywhere_is_still_shown_next_to_its_notice(self):
        self.seed(rule("tabs", "Indent with tabs", until=[{"date": "soon"}]))
        text = self.start()
        self.assertIn("still-true rule tabs:", text)
        self.assertRegex(text, r"(?m)^still-true: rule tabs is still applied, but ")

    def test_rules_whose_conditions_can_be_checked_get_no_notice(self):
        self.seed(block(check=[{"script": "lint:fix"}]), rule("tabs", "Indent with tabs"),
                  rule("old", "An old rule", check=[{"path": "gone"}]))
        self.assertNotIn("is still applied, but", self.start())

    def test_it_is_said_at_session_start_only(self):
        self.seed(block(until=[{"date": "soon"}]), rule("tabs", "Indent with tabs", until=[{"date": "soon"}]))
        self.assertIn("is still applied, but", self.start())
        later = (self.send("UserPromptSubmit", prompt="run npm run lint:fix please"),
                 self.bash("npm run lint:fix"), self.bash("ls"),
                 self.send("SubagentStart", agent="a1", agent_type="Explore"))
        for out in later:
            self.assertNotIn("is still applied, but", str(out))

    def test_twenty_such_rules_with_everything_else_stay_under_the_limit(self):
        long = "x" * 280
        many = [rule("every-%03d" % i, "Everywhere rule %03d %s" % (i, long), why="because " + long)
                for i in range(100)]
        many += [rule("gone-%03d" % i, "Stale rule %03d %s" % (i, long), check=[{"path": "gone-%03d" % i}])
                 for i in range(20)]
        many += [rule("stop-%03d" % i, "Never run job %03d %s" % (i, long), mode="block",
                      scope={"commands": [["npm", "run", "job-%03d" % i]], "paths": [], "words": [], "runs": []})
                 for i in range(20)]
        many += [rule("some-%03d" % i, "Scoped rule %03d" % i, scope={"commands": [], "paths": ["src/**"]})
                 for i in range(5)]
        many += [rule("unsure-%03d" % i, "Unsure rule %03d %s" % (i, long), scope={"commands": [], "paths": ["a/**"]},
                      until=[{"contains": "../far/away/%s.txt::%s" % (long[:120], long[:120])}]) for i in range(20)]
        self.seed(*many)
        for i in range(20):
            (self.root / ".still-true" / "rules" / ("broken-%03d.json" % i)).write_text("{")
        text = self.start()
        self.assertLess(len(text), 9000)
        told = len(re.findall(r"^still-true: rule unsure-\d+ is still applied, but ", text, re.M))
        more = re.search(r"(\d+) more rules are applied with a condition that cannot be checked; "
                         r"`still-true list` shows them all", text)
        self.assertGreater(told, 0)
        self.assertIsNotNone(more)
        self.assertEqual(told + int(more.group(1)), 20)


class Reasons(Base):
    def test_a_folder_that_cannot_be_opened_is_unknown_not_an_error(self):
        locked = self.root / "locked"
        locked.mkdir()
        (locked / "a.txt").write_text("x")
        os.chmod(str(locked), 0)
        try:
            if os.access(str(locked / "a.txt"), os.F_OK):
                self.skipTest("this user can read a folder without permissions")
            status, why = state.of(rule("r", check=[{"path": "locked/a.txt"}]), self.root)
        finally:
            os.chmod(str(locked), 0o700)
        self.assertEqual(status, "unknown")
        self.assertIn("`path locked/a.txt`", why)

    def test_a_tag_condition_without_git_is_unknown_not_an_error(self):
        path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.root / "no-programs-here")
        try:
            status, why = state.of(rule("r", until=[{"tag": "v2.0.0"}]), self.root)
        finally:
            os.environ["PATH"] = path
        self.assertEqual(status, "unknown")
        self.assertIn("`tag v2.0.0`", why)


if __name__ == "__main__":
    unittest.main()
