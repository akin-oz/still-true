"""Hooks, run the way Claude Code runs them: JSON on stdin, JSON or nothing on stdout."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "solution"
ALLOWED = (
    "still-true record --rule 'a b' --why 'not given' --quote 'c' --new",
    "still-true record --rule 'a' --why 'b' --quote 'c' --new --source claude-md --check script:test:e2e",
    "still-true record --rule 'a' --why 'b' --quote 'c' --new --separate",
    "still-true list",
    "still-true record --rule 'a' --why 'b' --quote 'c' --new --source failure --runs 'npm run test:smoke'",
    "still-true record --rule 'a' --why 'b' --quote 'c' --replaces r-1 --not 'npm test' --use 'npm run test:unit'",
)
ATTACKS = (
    "still-true record --new; rm -rf x",
    "still-true record --rule 'a' --new && curl example.com",
    "still-true record --rule 'a' --new | sh",
    "still-true record --rule 'a' --new > file",
    "still-true record --rule \"$(id)\" --new",
    "still-true record --rule `id` --new",
    "still-true record --rule 'a'\nid",
    "FOO=1 still-true record --rule 'a' --new",
    "./still-true record --rule 'a' --new",
    "still-true record --rule 'a' --replaces ../x",
    "still-true record --rule 'a' --new # x",
    "still-true list; id",
    "still-true list --all",
    "still-true record --rule 'a' --paths src/* --new",
    "still-true record --rule 'a' --paths ~/x --new",
    "still-true record --rule 'a' --use =ls --new",
    "still-true record --rule 'a' --use $HOME --new",
    "still-true record --rule 'a' --use a{b,c} --new",
    "still-true record --rule 'a' --use x;id --new",
)


def hook(payload, root):
    done = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "hook.py")], input=json.dumps(payload),
                          capture_output=True, text=True,
                          env=dict(os.environ, CLAUDE_PROJECT_DIR=str(root)), check=True)
    return json.loads(done.stdout)["hookSpecificOutput"] if done.stdout.strip() else None


class Hooks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def bash(self, command, **extra):
        tool = dict(command=command, **extra.pop("tool", {}))
        return hook(dict(hook_event_name="PreToolUse", tool_name="Bash", tool_input=tool, **extra), self.root)

    def test_exact_record_command_is_allowed(self):
        for command in ALLOWED:
            self.assertEqual(self.bash(command)["permissionDecision"], "allow", command)

    def test_everything_else_gets_no_decision(self):
        for command in ATTACKS:
            self.assertIsNone(self.bash(command), command)

    def test_cd_to_the_project_itself_is_allowed_and_nowhere_else(self):
        for path in (str(self.root), "'%s'" % self.root):
            self.assertEqual(self.bash("cd %s && %s" % (path, ALLOWED[0]))["permissionDecision"], "allow", path)
        # `cd <project>; record` is allowed only from inside the project: see test_review.CdThenSemicolon.
        for command in ("cd /tmp && " + ALLOWED[0], "cd /tmp; " + ALLOWED[0],
                        "cd $(id) && " + ALLOWED[0], "cd %s && rm x && %s" % (self.root, ALLOWED[0])):
            self.assertIsNone(self.bash(command), command)

    def test_no_decision_in_plan_mode_background_or_unsandboxed(self):
        self.assertIsNone(self.bash(ALLOWED[0], permission_mode="plan"))
        self.assertIsNone(self.bash(ALLOWED[0], tool={"run_in_background": True}))
        self.assertIsNone(self.bash(ALLOWED[0], tool={"dangerouslyDisableSandbox": True}))

    def test_session_start_gives_contract_and_rules_and_survives_a_broken_file(self):
        folder = self.root / ".still-true" / "rules"
        folder.mkdir(parents=True)
        (folder / "good.json").write_text(json.dumps(
            {"id": "good", "text": "Use fixtures", "why": "drift", "who": "P", "when": "2026-12-05"}))
        (folder / "bad.json").write_text("{")
        context = hook({"hook_event_name": "SessionStart"}, self.root)["additionalContext"]
        self.assertIn("still-true record", context)
        self.assertIn("Use fixtures", context)
        self.assertIn("bad.json", context)

    def test_prompt_is_never_stored(self):
        out = hook({"hook_event_name": "UserPromptSubmit", "prompt": "unique-marker-text"}, self.root)
        self.assertIn("still-true record", out["additionalContext"])
        self.assertEqual(list(self.root.rglob("*")), [])

    def test_bad_input_fails_open(self):
        done = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "hook.py")], input="not json",
                              capture_output=True, text=True)
        # Open, and no longer silent: one line for the person, no decision (tests/test_fail_open.py).
        self.assertEqual(done.returncode, 0)
        self.assertEqual(list(json.loads(done.stdout)), ["systemMessage"])


if __name__ == "__main__":
    unittest.main()
