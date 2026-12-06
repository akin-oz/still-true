"""The session-start text stays under Claude Code's 10,000-character cap, whatever the rule store holds.
Over that cap Claude gets a 2,000-character preview: the contract and almost no rule."""
import re
import sys
import unittest

from test_b4 import PLUGIN, Base, rule

sys.path.insert(0, str(PLUGIN / "hooks"))
import hook  # noqa: E402

LIMIT = 9000
LONG = "x" * 280


def everywhere(i, when="2026-12-05"):
    return rule("every-%03d" % i, "Everywhere rule %03d %s" % (i, LONG), why="because " + LONG, when=when)


def stale(i):
    return rule("gone-%03d" % i, "Stale rule %03d %s" % (i, LONG), use="npm run other-%03d %s" % (i, LONG[:200]),
                check=[{"path": "folder-that-is-gone-%03d" % i}], scope={"commands": [], "paths": ["src/**"]})


def blocked(i):
    return rule("stop-%03d" % i, "Never run job %03d %s" % (i, LONG), mode="block", use="npm run lint",
                scope={"commands": [["npm", "run", "job-%03d" % i]], "paths": [], "words": [], "runs": []})


class StartSize(Base):
    def start(self):
        return self.send("SessionStart", source="startup")["additionalContext"]

    def left_out(self, text, pattern):
        found = re.search(pattern, text)
        self.assertIsNotNone(found, "no line matching %r" % pattern)
        return int(found.group(1))

    def test_100_rules_and_20_stale_notices_with_long_texts_stay_under_the_limit(self):
        self.seed(*[everywhere(i) for i in range(100)] + [stale(i) for i in range(20)])
        text = self.start()
        self.assertLess(len(text), LIMIT)
        self.assertTrue(text.startswith(hook.CONTRACT), "the contract text is never cut")

    def test_it_says_how_many_were_left_out_and_where_to_see_them_all(self):
        self.seed(*[everywhere(i) for i in range(100)] + [stale(i) for i in range(20)])
        text = self.start()
        shown = len(re.findall(r"^still-true rule every-\d+:", text, re.M))
        cut = self.left_out(text, r"(\d+) more rules for everywhere did not fit")
        self.assertGreater(shown, 0)
        self.assertEqual(shown + cut, 100)
        told = len(re.findall(r"^still-true: rule gone-\d+ no longer matches", text, re.M))
        untold = self.left_out(text, r"(\d+) more rules stopped applying")
        self.assertGreater(told, 0)
        self.assertEqual(told + untold, 20)
        for line in text.splitlines():
            if " more " in line and line.startswith("still-true: "):
                self.assertIn("`still-true list` shows them all", line)

    def test_the_newest_rules_are_kept_and_the_oldest_are_cut(self):
        self.seed(*[everywhere(i, when="2026-%02d-%02d" % (1 + i // 28, 1 + i % 28)) for i in range(100)])
        text = self.start()
        self.assertLess(len(text), LIMIT)
        self.assertIn("still-true rule every-099:", text)
        self.assertNotIn("still-true rule every-000:", text)
        shown = sorted(int(n) for n in re.findall(r"^still-true rule every-(\d+):", text, re.M))
        self.assertEqual(shown, list(range(100 - len(shown), 100)), "the rules shown are the newest ones")

    def test_blocked_commands_and_notices_keep_their_room_among_100_rules(self):
        self.seed(*[everywhere(i) for i in range(100)] + [blocked(1), stale(1)])
        text = self.start()
        self.assertLess(len(text), LIMIT)
        self.assertIn("still-true rule stop-001 blocks `npm run job-001`", text)
        self.assertIn("rule gone-001 no longer matches", text)

    def test_one_rule_far_too_long_does_not_hide_the_others(self):
        huge = rule("aaa-huge", "H" * 20000, when="2026-12-06")
        self.seed(huge, everywhere(1), everywhere(2))
        text = self.start()
        self.assertLess(len(text), LIMIT)
        self.assertIn("still-true rule every-001:", text)
        self.assertIn("still-true rule every-002:", text)
        self.assertEqual(self.left_out(text, r"(\d+) more rules for everywhere did not fit"), 1)

    def test_100_blocked_commands_stay_under_the_limit_and_are_counted(self):
        self.seed(*[blocked(i) for i in range(100)])
        text = self.start()
        self.assertLess(len(text), LIMIT)
        shown = len(re.findall(r"^still-true rule stop-\d+ blocks", text, re.M))
        self.assertGreater(shown, 0)
        self.assertEqual(shown + self.left_out(text, r"(\d+) more commands are blocked"), 100)

    def test_150_unreadable_rule_files_stay_under_the_limit_and_are_counted(self):
        self.seed(everywhere(1))
        for i in range(150):
            (self.root / ".still-true" / "rules" / ("broken-%03d-%s.json" % (i, "n" * 60))).write_text("{ not json")
        text = self.start()
        self.assertLess(len(text), LIMIT)
        named = len(re.findall(r"rule file broken-\d+\S* could not be read", text))
        self.assertGreater(named, 0)
        self.assertEqual(named + self.left_out(text, r"(\d+) more rule files could not be read"), 150)

    def test_everything_at_once_stays_under_the_limit(self):
        self.seed(*[everywhere(i) for i in range(100)] + [stale(i) for i in range(20)]
                  + [blocked(i) for i in range(40)])
        for i in range(40):
            (self.root / ".still-true" / "rules" / ("broken-%03d.json" % i)).write_text("{ not json")
        self.assertLess(len(self.start()), LIMIT)
        self.assertLess(len(self.send("SubagentStart", agent="sub-1")["additionalContext"]), LIMIT)

    def test_a_small_rule_store_is_shown_whole_with_no_cut_line(self):
        self.seed(everywhere(1), everywhere(2), blocked(1), stale(1))
        text = self.start()
        for part in ("every-001:", "every-002:", "stop-001 blocks", "gone-001 no longer matches"):
            self.assertIn(part, text)
        self.assertNotIn(" more ", text.replace(hook.CONTRACT, ""))


if __name__ == "__main__":
    unittest.main()
