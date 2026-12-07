"""A --check or --until path is answered only from the project's own files.

A path whose real location, with symlinks resolved, is outside the project cannot be checked. Before, the
plugin followed the link: a file outside the project could end a rule, drop it as stale, or be read for a
`contains` condition. Now such a condition is unknown, and a rule with an unknown condition stays applied.
"""
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import state  # noqa: E402

from test_b4 import Base, rule  # noqa: E402

LINT_FIX = {"commands": [], "paths": [], "words": [], "runs": [["npm", "run", "lint:fix"]]}


class OutsideThroughALink(Base):
    def setUp(self):
        super().setUp()
        self.outside = self.root.parent / "elsewhere"
        self.outside.mkdir()
        (self.outside / "notes.txt").write_text("LANES = 10\n")
        os.symlink(str(self.outside), str(self.root / "shared"))                        # a folder link
        os.symlink(str(self.outside / "notes.txt"), str(self.root / "notes-link.txt"))   # a file link
        (self.root / "src").mkdir()
        (self.root / "src" / "a.ts").write_text("export const LANES = 10\n")
        os.symlink(str(self.root / "src"), str(self.root / "source"))                   # a link that stays inside

    def state(self, **fields):
        return state.of(rule("r", **fields), self.root)[0]

    def test_a_condition_on_a_path_that_leads_outside_cannot_be_told(self):
        for condition in ({"path": "shared/notes.txt"}, {"path": "shared/gone.txt"}, {"path": "shared"},
                          {"path": "notes-link.txt"}, {"absent": "shared/notes.txt"},
                          {"absent": "shared/gone.txt"}, {"contains": "shared/notes.txt::LANES = 10"},
                          {"contains": "notes-link.txt::LANES = 10"}, {"any-path": ["shared/notes.txt"]}):
            with self.subTest(condition):
                with self.assertRaises(state.CannotTell):
                    state.holds(condition, self.root)

    def test_a_rule_is_neither_dropped_nor_ended_by_a_file_outside(self):
        cases = (
            {"check": [{"path": "shared/gone.txt"}]},                 # was: stale, the rule was dropped
            {"check": [{"absent": "shared/notes.txt"}]},              # was: stale
            {"check": [{"contains": "shared/notes.txt::no such text"}]},   # was: stale, after reading the file
            {"until": [{"path": "shared/notes.txt"}]},                # was: ended
            {"until": [{"contains": "notes-link.txt::LANES = 10"}]},  # was: ended, after reading the file
            {"check": [{"path": "shared/notes.txt"}]},                # was: live
        )
        for fields in cases:
            with self.subTest(fields):
                self.assertEqual(self.state(**fields), "unknown")

    def test_a_link_that_stays_inside_the_project_is_checked_as_before(self):
        self.assertEqual(self.state(check=[{"path": "source/a.ts"}]), "live")
        self.assertEqual(self.state(check=[{"path": "source/gone.ts"}]), "stale")
        self.assertEqual(self.state(check=[{"contains": "source/a.ts::LANES = 10"}]), "live")
        self.assertEqual(self.state(until=[{"path": "source/a.ts"}]), "ended")

    def test_a_project_reached_through_a_link_is_checked_as_before(self):
        alias = self.root.parent / "alias"
        os.symlink(str(self.root), str(alias))
        self.assertTrue(state.holds({"path": "src/a.ts"}, alias))
        self.assertFalse(state.holds({"path": "src/gone.ts"}, alias))
        with self.assertRaises(state.CannotTell):
            state.holds({"path": "shared/notes.txt"}, alias)

    def test_a_link_that_points_nowhere_is_checked_as_a_missing_file(self):
        os.symlink(str(self.root / "src" / "never.ts"), str(self.root / "dangling.ts"))
        self.assertEqual(self.state(check=[{"path": "dangling.ts"}]), "stale")

    def test_another_condition_that_can_be_checked_still_decides(self):
        self.assertEqual(self.state(check=[{"path": "shared/gone.txt"}, {"path": "src/gone.ts"}]), "stale")
        self.assertEqual(self.state(check=[{"path": "shared/gone.txt"}], until=[{"path": "src/a.ts"}]), "ended")

    def test_a_block_whose_condition_leads_outside_still_blocks(self):
        self.seed(rule("no-lint-fix", "Never run npm run lint:fix", mode="block", use="npm run lint",
                       scope=LINT_FIX, check=[{"path": "shared/gone.txt"}]))
        out = self.bash("npm run lint:fix")
        self.assertEqual(out.get("permissionDecision"), "deny", out)
        self.assertIn("no-lint-fix", out.get("permissionDecisionReason", ""))

    def test_a_block_is_not_ended_by_a_file_outside(self):
        self.seed(rule("no-lint-fix", "Never run npm run lint:fix", mode="block", use="npm run lint",
                       scope=LINT_FIX, until=[{"path": "shared/notes.txt"}]))
        self.assertEqual(self.bash("npm run lint:fix").get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
