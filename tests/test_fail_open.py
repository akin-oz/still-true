"""When the hook itself fails, the step goes through and the person is told in one line.

Before, an exception inside the hook ended in silence: the action went ahead and nobody knew the plugin had
not looked at it. Now the hook prints one `systemMessage`: no decision of its own, so Claude Code's usual
permission flow still applies, and no text from the error.

In the headless probe of 7 Dec that message reached the person for UserPromptSubmit, PreToolUse and
PostToolUse, and did not for SessionStart and SubagentStart. For those two the same line also goes to Claude
as context, with a request to pass it on.
"""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "solution"
HOOK = PLUGIN / "hooks" / "hook.py"
NOTICE = "still-true could not check this step (internal error); it was let through."
EVENTS = ("SessionStart", "SubagentStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure")
PRIVATE = "zx-" + "private-detail"
ALSO_TO_CLAUDE = {"SessionStart": "Say this to the person once", "SubagentStart": "Say so in your report"}


def expected(event):
    """What the hook must print when it fails on this event, as a check on the parsed output."""
    def check(case, printed):
        out = json.loads(printed)
        case.assertEqual(out.pop("systemMessage"), NOTICE)
        if event in ALSO_TO_CLAUDE:
            extra = out.pop("hookSpecificOutput")
            case.assertEqual(extra.pop("hookEventName"), event)
            context = extra.pop("additionalContext")
            case.assertTrue(context.startswith(NOTICE), context)
            case.assertIn(ALSO_TO_CLAUDE[event], context)
            case.assertEqual(extra, {})
        case.assertEqual(out, {})
        case.assertEqual(printed.count("\n"), 1)
    return check


def load_hook():
    spec = importlib.util.spec_from_file_location("still_true_hook_under_test", str(HOOK))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Raises(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.tmp.name).resolve()
        self.hook = load_hook()

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, text):
        out = io.StringIO()
        stdin = sys.stdin
        sys.stdin = io.StringIO(text)
        try:
            with contextlib.redirect_stdout(out):
                self.hook.main()
        finally:
            sys.stdin = stdin
        return out.getvalue()

    def assert_notice_only(self, printed):
        expected(None)(self, printed)

    def test_a_respond_that_raises_prints_the_notice_and_decides_nothing(self):
        def respond(data):
            raise RuntimeError("no such file: " + PRIVATE)
        self.hook.respond = respond
        for event in EVENTS:
            with self.subTest(event):
                printed = self.run_main(json.dumps({
                    "hook_event_name": event, "session_id": "s1", "cwd": str(self.root),
                    "tool_name": "Bash", "tool_input": {"command": "npm run deploy"}}))
                expected(event)(self, printed)
                self.assertNotIn(PRIVATE, printed)
                self.assertNotIn("permissionDecision", printed)

    def test_input_that_is_not_json_gets_the_notice_too(self):
        self.assert_notice_only(self.run_main("not json"))

    def test_a_respond_that_works_prints_no_notice(self):
        printed = self.run_main(json.dumps({"hook_event_name": "PostToolUse", "session_id": "s1",
                                            "cwd": str(self.root), "tool_name": "Bash",
                                            "tool_input": {"command": "ls"}, "tool_response": {}}))
        self.assertNotIn("systemMessage", printed)


class AsAProcess(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = pathlib.Path(self.tmp.name).resolve()
        self.root = self.base / "project"
        self.root.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def send(self, hook, payload):
        return subprocess.run([sys.executable, str(hook)], input=json.dumps(payload), capture_output=True,
                              text=True, env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root),
                                                  CLAUDE_PLUGIN_DATA=str(self.base / "data")))

    def test_an_event_the_hook_cannot_read_is_let_through_with_the_notice(self):
        # `tool_input` is text where the hook expects an object: reading it raises inside respond().
        done = self.send(HOOK, {"hook_event_name": "PreToolUse", "session_id": "s1", "cwd": str(self.root),
                                "tool_name": "Bash", "tool_input": "rm -rf build " + PRIVATE})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), {"systemMessage": NOTICE})
        self.assertNotIn(PRIVATE, done.stdout + done.stderr)

    def test_a_plugin_module_that_does_not_load_is_let_through_with_the_notice(self):
        copy = self.base / "plugin"
        shutil.copytree(str(PLUGIN), str(copy), ignore=shutil.ignore_patterns("__pycache__"))
        (copy / "lib" / "st" / "scope.py").write_text("def broken(:\n")
        for event in EVENTS:
            with self.subTest(event):
                done = self.send(copy / "hooks" / "hook.py",
                                 {"hook_event_name": event, "session_id": "s1", "cwd": str(self.root)})
                self.assertEqual(done.returncode, 0, done.stderr)
                expected(event)(self, done.stdout)
                self.assertEqual(done.stderr, "")


if __name__ == "__main__":
    unittest.main()
