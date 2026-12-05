"""B3: a rule reaches the agent where it applies, once per agent, and nowhere else."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

from test_record import Project

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "solution"
sys.path.insert(0, str(PLUGIN / "lib"))
from st import scope  # noqa: E402

RULES = {
    "everywhere": {"text": "Write commit messages in English", "scope": {}},
    "layout-frozen": {"text": "Leave GameLayout.vue alone until the redesign is merged",
                      "scope": {"paths": ["src/widgets/game-layout/**"]}},
    "test-fixtures": {"text": "Tests build horses from the shared fixtures", "scope": {"paths": ["tests/**"]}},
    "vue-defaults": {"text": "Every new prop gets a default", "scope": {"paths": ["*.vue"]}},
    "release-notes": {"text": "Release notes list breaking changes first", "scope": {"words": ["release"]}},
}


class Globs(unittest.TestCase):
    def test_table(self):
        cases = [
            ("tests/**", "tests/unit/a.spec.ts", True),
            ("tests/**", "src/tests.ts", False),
            ("src/**/*.vue", "src/a/b/C.vue", True),
            ("src/**/*.vue", "src/C.vue", True),
            ("src/**/*.vue", "src/C.ts", False),
            ("*.vue", "src/deep/C.vue", True),
            ("src/shared/config/racing.config.ts", "src/shared/config/racing.config.ts", True),
            ("src/shared/config/racing.config.ts", "src/shared/config/racing.config.ts.bak", False),
            ("src/widgets/game-layout/**", "src/widgets/game-layout/ui/GameLayout.vue", True),
            ("src/widgets/game-layout", "src/widgets/game-layout/ui/GameLayout.vue", True),
            ("src/*.ts", "src/a/b.ts", False),
        ]
        for pattern, path, expected in cases:
            with self.subTest(pattern=pattern, path=path):
                self.assertEqual(scope.path_matches(pattern, path), expected)


class Delivery(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name).resolve()
        self.root, self.data = base / "project", base / "data"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        folder = self.root / ".still-true" / "rules"
        folder.mkdir(parents=True)
        for rule_id, rule in RULES.items():
            rule = dict(rule, id=rule_id, why="a reason", who="P", when="2026-12-05")
            (folder / (rule_id + ".json")).write_text(json.dumps(rule))

    def tearDown(self):
        self.tmp.cleanup()

    def send(self, event, agent=None, **fields):
        payload = dict(hook_event_name=event, session_id="s1", cwd=str(self.root), **fields)
        if agent:
            payload["agent_id"] = agent
        done = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "hook.py")], input=json.dumps(payload),
                              capture_output=True, text=True, check=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root),
                                       CLAUDE_PLUGIN_DATA=str(self.data)))
        return json.loads(done.stdout)["hookSpecificOutput"] if done.stdout.strip() else {}

    def tool(self, name, path, agent=None):
        return self.send("PreToolUse", agent=agent, tool_name=name,
                         tool_input={"file_path": str(self.root / path)})

    def said(self, out):
        return out.get("additionalContext", "") + out.get("permissionDecisionReason", "")

    def test_session_start_gives_unscoped_rules_only_and_counts_the_rest(self):
        text = self.said(self.send("SessionStart", source="startup"))
        self.assertIn("commit messages in English", text)
        for rule_id in ("layout-frozen", "test-fixtures", "vue-defaults", "release-notes"):
            self.assertNotIn(rule_id, text)
        self.assertIn("4 more rules", text)

    def test_read_of_a_matching_file_delivers_once(self):
        self.send("SessionStart", source="startup")
        first = self.said(self.tool("Read", "tests/unit/a.spec.ts"))
        self.assertIn("shared fixtures", first)
        self.assertNotIn("GameLayout", first)
        self.assertEqual(self.said(self.tool("Read", "tests/unit/b.spec.ts")), "")

    def test_nothing_for_an_unrelated_file(self):
        self.send("SessionStart", source="startup")
        self.assertEqual(self.tool("Read", "src/shared/lib/format.ts"), {})
        self.assertEqual(self.tool("Edit", "src/shared/lib/format.ts"), {})
        self.assertEqual(self.tool("Read", "../elsewhere/tests/a.ts"), {})

    def test_first_edit_without_a_read_is_stopped_once_with_the_rule(self):
        self.send("SessionStart", source="startup")
        out = self.tool("Edit", "src/widgets/game-layout/ui/GameLayout.vue")
        self.assertEqual(out.get("permissionDecision"), "deny")
        self.assertIn("redesign is merged", self.said(out))
        self.assertIn("Every new prop", self.said(out))
        self.assertEqual(self.tool("Edit", "src/widgets/game-layout/ui/GameLayout.vue"), {})
        self.assertEqual(self.tool("Write", "src/widgets/game-layout/ui/Other.vue"), {})

    def test_again_after_compaction_and_separately_for_a_subagent(self):
        self.send("SessionStart", source="startup")
        self.tool("Read", "tests/a.spec.ts")
        self.assertIn("shared fixtures", self.said(self.tool("Read", "tests/a.spec.ts", agent="sub-1")))
        self.send("SessionStart", source="compact")
        self.assertIn("shared fixtures", self.said(self.tool("Read", "tests/a.spec.ts")))

    def test_word_scoped_rule_arrives_with_a_matching_prompt_only(self):
        self.send("SessionStart", source="startup")
        self.assertNotIn("breaking changes", self.said(self.send("UserPromptSubmit", prompt="fix the lane gap")))
        self.assertIn("breaking changes", self.said(self.send("UserPromptSubmit", prompt="Draft the Release text")))

    def test_subagent_start_gives_unscoped_rules(self):
        text = self.said(self.send("SubagentStart", agent="sub-2", agent_type="Explore"))
        self.assertIn("commit messages in English", text)
        self.assertNotIn("fixtures", text)

    def test_state_holds_rule_ids_only(self):
        self.send("SessionStart", source="startup")
        self.tool("Read", "tests/a.spec.ts")
        self.send("UserPromptSubmit", prompt="release " + "unique-marker-text")
        stored = "".join(p.read_text() for p in self.data.rglob("*") if p.is_file())
        self.assertNotIn("unique-marker-text", stored)
        self.assertNotIn(str(self.root), stored)


class Overlap(Project):
    def test_related_new_rule_is_refused_with_the_related_rules_listed(self):
        self.record("--new", "--paths", "tests/**", rule="Tests build horses from the shared fixtures")
        done = self.record("--new", "--paths", "tests/**", rule="Tests may build horses by hand again")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("Tests build horses from the shared fixtures", done.stdout)
        self.assertEqual(len(self.rules()), 1)

    def test_separate_records_it_anyway(self):
        self.record("--new", "--paths", "tests/**", rule="Tests build horses from the shared fixtures")
        done = self.record("--new", "--separate", "--paths", "tests/**", rule="Test names start with should")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.rules()), 2)

    def test_unrelated_new_rule_is_recorded(self):
        self.record("--new", "--paths", "tests/**", rule="Tests build horses from the shared fixtures")
        done = self.record("--new", rule="Commit messages follow conventional commits")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_same_banned_command_counts_as_related(self):
        self.record("--new", "--not", "npm run lint:fix", rule="Never run lint fix")
        done = self.record("--new", "--not", "npm run lint:fix", rule="Ask before formatting the code")
        self.assertNotEqual(done.returncode, 0)


if __name__ == "__main__":
    unittest.main()
