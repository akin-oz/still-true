"""Block 7b: a command that keeps failing. When the same command fails a second time in a row in one agent's
session, with no success of it in between, Claude is asked once to turn it into a rule or to stop retrying.
What is kept for this is 12 characters of a keyed hash of the last failed command, never its text."""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "solution"
SMOKE = "npm run test:smoke -- --grep 'checkout flow' --reporter dot"
OTHER = "npm run build -- --mode staging"
ASKED = "failed twice in a row"
LEARNED = "a command failed earlier and now one worked"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name).resolve()
        self.root, self.data = base / "project", base / "data"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        self.send("SessionStart", source="startup")

    def tearDown(self):
        self.tmp.cleanup()

    def send(self, event, agent=None, session="s1", **fields):
        payload = dict(hook_event_name=event, session_id=session, cwd=str(self.root), **fields)
        if agent:
            payload["agent_id"] = agent
        done = subprocess.run([sys.executable, "-B", str(PLUGIN / "hooks" / "hook.py")], input=json.dumps(payload),
                              capture_output=True, text=True, check=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root),
                                       CLAUDE_PLUGIN_DATA=str(self.data)))
        return json.loads(done.stdout)["hookSpecificOutput"] if done.stdout.strip() else {}

    def failed(self, command, agent=None, session="s1", **extra):
        # The fields Claude Code sends for a failed Bash call (hooks page, PostToolUseFailure input).
        fields = dict(tool_name="Bash", tool_input={"command": command, "description": "run it"},
                      error="Exit code 1\nsomething broke", is_interrupt=False, duration_ms=412)
        fields.update(extra)
        return self.send("PostToolUseFailure", agent=agent, session=session, **fields)

    def worked(self, command, agent=None, session="s1"):
        return self.send("PostToolUse", agent=agent, session=session, tool_name="Bash",
                         tool_input={"command": command}, tool_response={"stdout": "", "stderr": ""})

    def asked(self, out):
        return ASKED in out.get("additionalContext", "")

    def files(self):
        return [path for path in sorted(self.data.rglob("*")) if path.is_file()]

    def stored(self):
        """Every item the plugin keeps between calls, over all files."""
        return sorted(item for path in self.files() for item in json.loads(path.read_text()))


class KeepsFailing(Base):
    def test_the_second_failure_in_a_row_asks_once(self):
        self.assertEqual(self.failed(SMOKE), {})
        second = self.failed(SMOKE)
        self.assertTrue(self.asked(second), second)
        self.assertEqual(self.failed(SMOKE), {})                 # a third failure: no second nudge
        self.assertEqual(self.failed(SMOKE), {})

    def test_the_nudge_says_what_to_do_and_never_blocks(self):
        self.failed(SMOKE)
        out = self.failed(SMOKE)
        text = out["additionalContext"]
        self.assertTrue(text.startswith("still-true: "))
        for piece in ("--source failure --runs", "stop retrying", "tell the person"):
            self.assertIn(piece, text)
        self.assertNotIn("permissionDecision", out)
        self.assertNotIn("decision", out)
        self.assertLessEqual(len(re.findall(r"[.!?](?:\s|$)", text.replace("...", ""))), 3)
        self.assertNotIn("checkout", text)                     # the command is not repeated back

    def test_failure_success_failure_is_no_repeat_and_the_learn_nudge_still_fires_once(self):
        self.assertEqual(self.failed(SMOKE), {})
        learned = self.worked(SMOKE).get("additionalContext", "")
        self.assertIn(LEARNED, learned)
        self.assertNotIn(ASKED, learned)
        self.assertEqual(self.worked(SMOKE), {})                 # the learn nudge fires once
        self.assertEqual(self.failed(SMOKE), {})                 # first failure of a new run of failures
        self.assertTrue(self.asked(self.failed(SMOKE)))

    def test_two_failures_of_different_commands_do_not_ask(self):
        self.assertEqual(self.failed(SMOKE), {})
        self.assertEqual(self.failed(OTHER), {})
        self.assertEqual(self.failed("npm run test:smoke"), {})  # the same script with other arguments is another command

    def test_in_a_row_means_no_other_failure_in_between(self):
        self.failed(SMOKE)
        self.failed(OTHER)
        self.assertEqual(self.failed(SMOKE), {})                 # A, B, A: only the last failed command is kept
        self.assertTrue(self.asked(self.failed(SMOKE)))

    def test_a_success_of_another_command_in_between_does_not_reset(self):
        self.failed(SMOKE)
        self.assertEqual(self.worked("cat package.json"), {})
        self.assertEqual(self.worked("git status"), {})
        self.assertTrue(self.asked(self.failed(SMOKE)))

    def test_spaces_do_not_make_another_command(self):
        self.failed("npm  run   test:smoke")
        self.assertTrue(self.asked(self.failed("npm run test:smoke ")))

    def test_an_interrupted_command_does_not_count(self):
        self.assertEqual(self.failed(SMOKE, is_interrupt=True), {})
        self.assertEqual(self.stored(), [])
        self.assertEqual(self.failed(SMOKE), {})                 # this is the first failure
        self.assertEqual(self.failed(SMOKE, is_interrupt=True), {})
        self.assertTrue(self.asked(self.failed(SMOKE)))          # and this the second

    def test_each_agent_counts_on_its_own(self):
        self.assertEqual(self.failed(SMOKE), {})
        self.assertEqual(self.failed(SMOKE, agent="sub-1"), {})  # the subagent's first
        self.assertEqual(self.failed(SMOKE, agent="sub-2"), {})
        self.assertTrue(self.asked(self.failed(SMOKE, agent="sub-1")))
        self.assertTrue(self.asked(self.failed(SMOKE)))          # the main agent's second, asked on its own
        self.assertIn(LEARNED, self.worked(SMOKE, agent="sub-2").get("additionalContext", ""))   # sub-2 failed once

    def test_a_lookup_that_fails_twice_does_not_ask(self):
        # `grep` with no match and `test -f` exit 1 as their answer, not as a failure of the project.
        for command in ("grep -rn TODO src", "test -f dist/app.js", "ls dist"):
            with self.subTest(command):
                self.assertEqual(self.failed(command), {})
                self.assertEqual(self.failed(command), {})
        self.assertEqual(self.stored(), [])

    def test_a_new_session_start_begins_again(self):
        self.failed(SMOKE)
        self.send("SessionStart", source="compact")
        self.assertEqual(self.stored(), [])
        self.assertEqual(self.failed(SMOKE), {})

    def test_the_learn_nudge_still_fires_after_the_keeps_failing_nudge(self):
        self.failed(SMOKE)
        self.assertTrue(self.asked(self.failed(SMOKE)))
        self.assertIn(LEARNED, self.worked("npm run test:smoke").get("additionalContext", ""))


class WhatIsKept(Base):
    SECRET = "zq81Lk0PvXw73NnTa55RbYc2"
    CALL = "curl -H 'Authorization: Bearer %s' https://api.example.invalid/deploy --data @payload.json" % SECRET

    def shape(self):
        """The stored items, with the 12 hex characters of a hash shown as #."""
        for item in self.stored():
            self.assertRegex(item, r"^(failed:[A-Za-z0-9_.-]+|(again|told):[0-9a-f]{12})$")
        return [re.sub(r":[0-9a-f]{12}$", ":#", item) if item.startswith(("again:", "told:")) else item
                for item in self.stored()]

    def test_one_failure_keeps_the_program_and_one_hash(self):
        self.failed(SMOKE)
        self.assertEqual(self.shape(), ["again:#", "failed:npm"])

    def test_after_the_nudge_the_hash_is_kept_as_told(self):
        self.failed(SMOKE)
        self.failed(SMOKE)
        self.assertEqual(self.shape(), ["failed:npm", "told:#"])
        self.failed(SMOKE)
        self.assertEqual(self.shape(), ["failed:npm", "told:#"])

    def test_only_the_last_failed_command_has_a_hash(self):
        self.failed(SMOKE)
        self.failed(OTHER)
        self.failed(self.CALL)
        self.assertEqual(self.shape(), ["again:#", "failed:curl", "failed:npm"])

    def test_a_success_of_the_command_removes_its_hash(self):
        self.failed(SMOKE)
        self.failed(SMOKE)
        self.worked(SMOKE)
        self.assertEqual(self.shape(), [])

    def test_no_argument_text_is_stored_after_any_of_it(self):
        steps = (lambda: self.failed(self.CALL), lambda: self.failed(self.CALL), lambda: self.failed(self.CALL),
                 lambda: self.failed(SMOKE), lambda: self.worked("cat payload.json"), lambda: self.failed(SMOKE),
                 lambda: self.failed(self.CALL, agent="sub-1"), lambda: self.failed(self.CALL, is_interrupt=True),
                 lambda: self.worked(self.CALL), lambda: self.failed(OTHER), lambda: self.failed(OTHER))
        words = set(re.findall(r"[A-Za-z0-9@_.:/-]{4,}", " ".join((self.CALL, SMOKE, OTHER)))) - {"curl"}
        self.assertIn(self.SECRET, words)
        for number, step in enumerate(steps):
            step()
            self.shape()
            everything = " ".join(path.name + " " + path.read_text() for path in self.files())
            for word in words:
                self.assertNotIn(word, everything, "step %d kept %r" % (number, word))

    def test_the_hash_is_keyed_with_the_session(self):
        self.send("SessionStart", session="s2", source="startup")
        self.failed(SMOKE)
        self.failed(SMOKE, session="s2")
        marks = [item for item in self.stored() if item.startswith("again:")]
        self.assertEqual(len(marks), 2)
        self.assertNotEqual(marks[0], marks[1])
        self.assertTrue(self.asked(self.failed(SMOKE, session="s2")))     # and each session counts on its own

    def test_the_secret_guard_does_not_take_a_stored_item_for_a_secret(self):
        sys.path.insert(0, str(PLUGIN / "lib"))
        from st import guard
        self.failed(self.CALL)
        for item in self.stored():
            self.assertFalse(guard.shape_of_secret(item), item)


if __name__ == "__main__":
    unittest.main()
