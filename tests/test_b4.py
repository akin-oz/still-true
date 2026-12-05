"""B4: a rule stops applying when the project changes, a corrected command is blocked, a failure is learned."""
import datetime
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "solution"
sys.path.insert(0, str(PLUGIN / "lib"))
from st import block, state  # noqa: E402


def rule(rule_id, text="A rule", **fields):
    base = {"id": rule_id, "text": text, "why": "a reason", "who": "P", "when": "2026-12-05",
            "scope": {"commands": [], "paths": [], "words": []}, "mode": "tell", "use": "", "check": [], "until": []}
    base.update(fields)
    return base


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = pathlib.Path(self.tmp.name).resolve()
        self.root, self.data = base / "project", base / "data"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / "package.json").write_text(json.dumps({"scripts": {"test:unit": "vitest", "lint": "eslint", "lint:fix": "eslint --fix"}}))

    def tearDown(self):
        self.tmp.cleanup()

    def seed(self, *rules):
        folder = self.root / ".still-true" / "rules"
        folder.mkdir(parents=True, exist_ok=True)
        for r in rules:
            (folder / (r["id"] + ".json")).write_text(json.dumps(r))

    def send(self, event, agent=None, **fields):
        payload = dict(hook_event_name=event, session_id="s1", cwd=str(self.root), **fields)
        if agent:
            payload["agent_id"] = agent
        done = subprocess.run([sys.executable, str(PLUGIN / "hooks" / "hook.py")], input=json.dumps(payload),
                              capture_output=True, text=True, check=True,
                              env=dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root),
                                       CLAUDE_PLUGIN_DATA=str(self.data)))
        return json.loads(done.stdout)["hookSpecificOutput"] if done.stdout.strip() else {}

    def bash(self, command, **extra):
        return self.send("PreToolUse", tool_name="Bash", tool_input={"command": command}, **extra)


class State(Base):
    def state(self, **fields):
        return state.of(rule("r", **fields), self.root)[0]

    def test_live_stale_ended_unknown(self):
        future = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
        past = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        (self.root / "src").mkdir()
        (self.root / "src" / "a.ts").write_text("export const LANES = 10\n")
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.invalid", "commit", "-q",
                        "--allow-empty", "-m", "x"], cwd=self.root, check=True)
        subprocess.run(["git", "tag", "v1.0"], cwd=self.root, check=True)
        cases = [
            ({}, "live"),
            ({"check": [{"script": "test:unit"}]}, "live"),
            ({"check": [{"script": "test:e2e"}]}, "stale"),
            ({"check": [{"path": "src/a.ts"}]}, "live"),
            ({"check": [{"path": "src/gone.ts"}]}, "stale"),
            ({"check": [{"absent": "src/a.ts"}]}, "stale"),
            ({"check": [{"contains": "src/a.ts::LANES = 10"}]}, "live"),
            ({"check": [{"contains": "src/a.ts::LANES = 12"}]}, "stale"),
            ({"until": [{"tag": "v1.0"}]}, "ended"),
            ({"until": [{"tag": "v2.0"}]}, "live"),
            ({"until": [{"date": past}]}, "ended"),
            ({"until": [{"date": future}]}, "live"),
            ({"until": [{"path": "src/a.ts"}]}, "ended"),
            ({"check": [{"path": "../outside.txt"}]}, "unknown"),
            ({"check": [{"date": "not-a-date"}]}, "unknown"),
        ]
        for fields, expected in cases:
            with self.subTest(fields):
                self.assertEqual(self.state(**fields), expected)

    def test_script_without_package_json_is_unknown(self):
        (self.root / "package.json").unlink()
        self.assertEqual(self.state(check=[{"script": "test:unit"}]), "unknown")

    def test_banned_npm_script_that_no_longer_exists_makes_the_rule_stale(self):
        self.assertEqual(self.state(mode="block", scope={"commands": [["npm", "run", "e2e:all"]]}), "stale")
        self.assertEqual(self.state(mode="block", scope={"commands": [["npm", "run", "lint"]]}), "live")

    def test_session_start_reports_stale_and_ended_and_leaves_them_out(self):
        self.seed(rule("old-e2e", "Run e2e with npm run test:e2e", check=[{"script": "test:e2e"}]),
                  rule("until-v2", "Do not touch the engine", until=[{"date": "2000-01-01"}]),
                  rule("fine", "Commit messages in English"))
        text = self.send("SessionStart", source="startup")["additionalContext"]
        self.assertIn("Commit messages in English", text)
        self.assertNotIn("still-true rule old-e2e:", text)
        self.assertIn("old-e2e no longer matches the project", text)
        self.assertIn("script test:e2e", text)
        self.assertIn("until-v2 has ended", text)

    def test_stale_rule_is_not_delivered_on_a_matching_file(self):
        self.seed(rule("t", "Tests use fixtures", scope={"paths": ["tests/**"]}, check=[{"path": "src/fixtures.ts"}]))
        self.send("SessionStart", source="startup")
        out = self.send("PreToolUse", tool_name="Read", tool_input={"file_path": str(self.root / "tests/a.ts")})
        self.assertEqual(out, {})


class Matching(unittest.TestCase):
    BANNED = [["npm", "run", "lint:fix"]]

    def test_blocked(self):
        for command in ("npm run lint:fix", "npm run lint:fix -- --quiet", "cd src && npm run lint:fix",
                        "npm ci; npm run lint:fix", "true || npm run lint:fix", "echo hi | npm run lint:fix",
                        "CI=1 npm run lint:fix", "env CI=1 npm run lint:fix", "sh -c 'npm run lint:fix'",
                        "bash -lc \"npm run lint:fix\"", "  npm   run   lint:fix", "pnpm run lint:fix",
                        "yarn run lint:fix", "npm run-script lint:fix", "time npm run lint:fix",
                        "npm run lint:fix\nnpm test", "(npm run lint:fix)"):
            with self.subTest(command):
                self.assertTrue(block.matches(self.BANNED, command), command)

    def test_allowed(self):
        for command in ("npm run lint", "npm run lint:fixture", "grep 'npm run lint:fix' README.md",
                        "git commit -m 'npm run lint:fix is banned'", "echo npm run lint:fix",
                        "npm run test:unit", "cat package.json", "npm run 'unclosed"):
            with self.subTest(command):
                self.assertFalse(block.matches(self.BANNED, command), command)

    def test_git_dash_c_and_flags_in_between(self):
        banned = [["git", "push", "--force"]]
        self.assertTrue(block.matches(banned, "git -C /x push --force"))
        self.assertTrue(block.matches(banned, "git push origin main --force"))
        self.assertFalse(block.matches(banned, "git push origin main"))


class Blocking(Base):
    def setUp(self):
        super().setUp()
        self.seed(rule("no-lint-fix", "Never run lint fix", mode="block",
                       scope={"commands": [["npm", "run", "lint:fix"]], "paths": [], "words": []},
                       use="npm run lint", why="it rewrites files the designer owns"))

    def test_banned_command_is_denied_every_time_with_the_replacement(self):
        for _ in range(3):
            out = self.bash("npm run lint:fix")
            self.assertEqual(out.get("permissionDecision"), "deny")
            reason = out["permissionDecisionReason"]
            self.assertIn("Never run lint fix", reason)
            self.assertIn("npm run lint", reason)
            self.assertIn("designer owns", reason)

    def test_other_commands_pass_untouched(self):
        self.assertEqual(self.bash("npm run lint"), {})
        self.assertEqual(self.bash("grep -r 'npm run lint:fix' docs"), {})

    def test_also_in_a_subagent_and_in_plan_mode(self):
        self.assertEqual(self.bash("npm run lint:fix", agent="sub-1").get("permissionDecision"), "deny")
        self.assertEqual(self.bash("npm run lint:fix", permission_mode="plan").get("permissionDecision"), "deny")

    def test_ended_rule_no_longer_blocks(self):
        self.seed(rule("no-lint-fix", "Never run lint fix", mode="block",
                       scope={"commands": [["npm", "run", "lint:fix"]]}, until=[{"date": "2000-01-01"}]))
        self.assertEqual(self.bash("npm run lint:fix"), {})

    def test_broken_rule_file_does_not_break_other_commands(self):
        (self.root / ".still-true" / "rules" / "bad.json").write_text("{nope")
        self.assertEqual(self.bash("ls"), {})
        self.assertEqual(self.bash("npm run lint:fix").get("permissionDecision"), "deny")


class RunScoped(Base):
    def setUp(self):
        super().setUp()
        (self.root / "package.json").write_text('{"scripts": {"test:smoke": "node s.mjs", "smoke:prepare": "x"}}')
        self.seed(rule("smoke-prep", "Run npm run smoke:prepare before npm run test:smoke",
                       scope={"commands": [], "paths": [], "words": [], "runs": [["npm", "run", "test:smoke"]]}))

    def test_shown_once_before_the_command_then_let_through(self):
        self.send("SessionStart", source="startup")
        self.assertEqual(self.bash("npm run smoke:prepare"), {})
        first = self.bash("npm run test:smoke")
        self.assertEqual(first.get("permissionDecision"), "deny")
        self.assertIn("smoke:prepare", first["permissionDecisionReason"])
        self.assertIn("again", first["permissionDecisionReason"])
        self.assertEqual(self.bash("npm run test:smoke"), {})

    def test_not_at_session_start(self):
        text = self.send("SessionStart", source="startup")["additionalContext"]
        self.assertNotIn("still-true rule smoke-prep:", text)


class Failure(Base):
    def fail(self, command, agent=None, **extra):
        return self.send("PostToolUseFailure", agent=agent, tool_name="Bash", tool_input={"command": command},
                         error="Exit code 1\nsomething broke", **extra)

    def succeed(self, command, agent=None):
        return self.send("PostToolUse", agent=agent, tool_name="Bash", tool_input={"command": command},
                         tool_response={"stdout": "", "stderr": "", "interrupted": False})

    def test_failure_then_success_asks_once_to_record_how_it_works(self):
        self.send("SessionStart", source="startup")
        self.assertEqual(self.fail("npm run test:e2e"), {})
        self.assertEqual(self.succeed("ls"), {})
        text = self.succeed("npm run test:e2e").get("additionalContext", "")
        self.assertIn("--source failure", text)
        self.assertEqual(self.succeed("npm run test:e2e"), {})

    def test_no_prompt_without_a_failure_or_for_lookups(self):
        self.send("SessionStart", source="startup")
        self.assertEqual(self.succeed("npm run test:e2e"), {})
        self.fail("grep -r nothing src")
        self.fail("test -f x")
        self.assertEqual(self.succeed("grep -r something src"), {})

    def test_interrupt_is_not_a_failure(self):
        self.send("SessionStart", source="startup")
        self.fail("npm run test:e2e", is_interrupt=True)
        self.assertEqual(self.succeed("npm run test:e2e"), {})

    def test_per_agent_and_stores_no_command_text(self):
        self.send("SessionStart", source="startup")
        self.fail("npm run test:e2e --token-" + "marker-text")
        self.assertEqual(self.succeed("npm run test:e2e", agent="sub-1"), {})
        stored = "".join(p.read_text() for p in self.data.rglob("*") if p.is_file())
        self.assertNotIn("marker-text", stored)
        self.assertNotIn("test:e2e", stored)


if __name__ == "__main__":
    unittest.main()
