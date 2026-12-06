"""A rule goes stale from its own scope: the folder or file it is tied to is gone, or the script it is about.
The check is taken when the rule is recorded, and only from what exists then, so a rule about a folder that
is still to be created is never dropped."""
import json
import shutil
import sys
import unittest

from test_b4 import Base, rule
from test_record import Project

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import state  # noqa: E402


class CheckFromPathsAtRecordTime(Project):
    def make(self, *paths):
        for path in paths:
            full = self.root / path
            if path.endswith("/"):
                full.mkdir(parents=True, exist_ok=True)
            else:
                full.parent.mkdir(parents=True, exist_ok=True)
                full.write_text("x\n")

    def checks(self, *args, **kw):
        done = self.record("--new", *args, **kw)
        self.assertEqual(done.returncode, 0, done.stderr)
        return self.rules()[0]["check"]

    def test_a_folder_glob_is_tied_to_its_folder(self):
        self.make("src/api/")
        self.assertEqual(self.checks("--paths", "src/api/**"), [{"path": "src/api"}])

    def test_a_file_pattern_is_tied_to_its_folder_and_a_plain_file_to_itself(self):
        self.make("docs/a.md", "lib/help.js")
        self.assertEqual(self.checks("--paths", "docs/*.md"), [{"path": "docs"}])
        self.assertEqual(self.checks("--separate", "--paths", "lib/help.js", rule="Keep help in step")[-1:],
                         [{"path": "lib/help.js"}])

    def test_a_folder_that_does_not_exist_yet_gets_no_check(self):
        self.assertEqual(self.checks("--paths", "src/new-area/**"), [])

    def test_a_pattern_with_no_fixed_start_gets_no_check(self):
        self.make("src/GameLayout.vue")
        self.assertEqual(self.checks("--paths", "**/GameLayout.vue"), [])
        self.assertEqual(self.checks("--separate", "--paths", "*.md", rule="Markdown uses sentence case"), [])

    def test_several_paths_are_one_check_that_any_of_them_is_still_there(self):
        self.make("src/api/", "src/web/")
        self.assertEqual(self.checks("--paths", "src/api/**,src/web/**"), [{"any-path": ["src/api", "src/web"]}])

    def test_several_paths_with_one_unfixed_pattern_get_no_check(self):
        self.make("src/api/")
        self.assertEqual(self.checks("--paths", "src/api/**,**/*.test.ts"), [])

    def test_a_path_check_given_by_hand_is_not_doubled(self):
        self.make("src/api/")
        self.assertEqual(self.checks("--paths", "src/api/**", "--check", "path:src/api"), [{"path": "src/api"}])

    def test_a_rule_about_running_a_script_is_tied_to_that_script(self):
        (self.root / "package.json").write_text(json.dumps({"scripts": {"test:smoke": "node smoke.js"}}))
        self.assertEqual(self.checks("--source", "failure", "--runs", "npm run test:smoke",
                                     rule="Run smoke:prepare before the smoke test"), [{"script": "test:smoke"}])


class StaleWhenTheScopeIsGone(Base):
    def test_any_path_holds_while_one_of_them_is_there(self):
        (self.root / "src" / "web").mkdir(parents=True)
        both = rule("r", check=[{"any-path": ["src/api", "src/web"]}])
        self.assertEqual(state.of(both, self.root)[0], state.LIVE)
        shutil.rmtree(self.root / "src" / "web")
        self.assertEqual(state.of(both, self.root)[0], state.STALE)

    def test_after_the_folder_is_renamed_session_start_says_so_and_the_rule_is_not_applied(self):
        (self.root / "src" / "api").mkdir(parents=True)
        (self.root / "src" / "api" / "users.ts").write_text("export {}\n")
        self.seed(rule("api-zod", "Validate every API input with zod", check=[{"path": "src/api"}],
                       scope={"commands": [], "paths": ["src/api/**"], "words": [], "runs": []}))
        self.assertNotIn("no longer matches", self.send("SessionStart", source="startup")["additionalContext"])
        (self.root / "src" / "api").rename(self.root / "src" / "http")
        text = self.send("SessionStart", source="startup", session_id="s2")["additionalContext"]
        self.assertIn("api-zod no longer matches the project (path src/api fails)", text)
        self.assertIn("Validate every API input with zod", text)
        read = self.send("PreToolUse", session_id="s2", tool_name="Read",
                         tool_input={"file_path": str(self.root / "src" / "http" / "users.ts")})
        self.assertEqual(read, {})


if __name__ == "__main__":
    unittest.main()
