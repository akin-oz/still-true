"""The hooks start through a small `sh` launcher. Without python3 3.9 or later the plugin steps aside:
one notice at session start, and no output and no error for every other event."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

HOOKS = pathlib.Path(__file__).resolve().parents[1] / "solution" / "hooks"
LAUNCHER = HOOKS / "run.sh"


class Launcher(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.tmp.name).resolve()
        self.empty = self.base / "bin"
        self.empty.mkdir()
        self.project = self.base / "project"
        self.project.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def run_launcher(self, event, path, tool=None):
        payload = {"hook_event_name": event, "session_id": "s1", "cwd": str(self.project), "source": "startup"}
        if tool:
            payload.update(tool_name="Bash", tool_input={"command": tool})
        return subprocess.run(["/bin/sh", str(LAUNCHER), event], input=json.dumps(payload), capture_output=True,
                              text=True, env={"PATH": path, "CLAUDE_PROJECT_DIR": str(self.project),
                                              "CLAUDE_PLUGIN_DATA": str(self.base / "data")})

    def test_without_python3_session_start_says_so_once_to_claude_and_to_the_person(self):
        done = self.run_launcher("SessionStart", str(self.empty))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        out = json.loads(done.stdout)
        self.assertIn("python3", out["systemMessage"])
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "SessionStart")
        self.assertIn("python3", out["hookSpecificOutput"]["additionalContext"])
        self.assertIn("not running", out["hookSpecificOutput"]["additionalContext"])

    def test_without_python3_every_other_event_passes_in_silence(self):
        for event in ("PreToolUse", "PostToolUse", "PostToolUseFailure", "UserPromptSubmit", "SubagentStart"):
            with self.subTest(event):
                done = self.run_launcher(event, str(self.empty), tool="npm test")
                self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def test_with_python3_the_real_hook_answers(self):
        done = self.run_launcher("SessionStart", os.path.dirname(sys.executable) + ":/usr/bin:/bin")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("still-true record", json.loads(done.stdout)["hookSpecificOutput"]["additionalContext"])

    def old_python(self, event):
        code = ("import runpy, sys; sys.version_info = (3, 8, 10, 'final', 0); "
                "runpy.run_path(%r, run_name='__main__')" % str(HOOKS / "hook.py"))
        payload = {"hook_event_name": event, "session_id": "s1", "cwd": str(self.project), "source": "startup"}
        return subprocess.run([sys.executable, "-B", "-c", code], input=json.dumps(payload), capture_output=True,
                              text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.project),
                                                  CLAUDE_PLUGIN_DATA=str(self.base / "data")))

    def test_a_python_older_than_3_9_gets_the_same_treatment(self):
        done = self.old_python("SessionStart")
        self.assertEqual(done.returncode, 0, done.stderr)
        out = json.loads(done.stdout)
        self.assertIn("3.9", out["systemMessage"])
        self.assertIn("not running", out["hookSpecificOutput"]["additionalContext"])
        self.assertNotIn("still-true record --rule", done.stdout)
        done = self.old_python("PreToolUse")
        self.assertEqual((done.returncode, done.stdout), (0, ""))

    def test_every_hook_starts_through_the_launcher_with_its_own_event_name(self):
        hooks = json.loads((HOOKS / "hooks.json").read_text())["hooks"]
        self.assertEqual(set(hooks), {"SessionStart", "SubagentStart", "UserPromptSubmit", "PostToolUse",
                                      "PostToolUseFailure", "PreToolUse"})
        for event, groups in hooks.items():
            for group in groups:
                for hook in group["hooks"]:
                    with self.subTest(event):
                        self.assertEqual(hook["command"], "sh")
                        self.assertEqual(hook["args"], ["${CLAUDE_PLUGIN_ROOT}/hooks/run.sh", event])


if __name__ == "__main__":
    unittest.main()
