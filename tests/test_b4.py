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
        payload = dict(hook_event_name=event, session_id="s1", cwd=str(self.root))
        payload.update(fields)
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

    def test_a_block_with_no_check_stays_live_whatever_scripts_exist(self):
        # A rule about a script that was already gone when it was recorded must still apply.
        self.assertEqual(self.state(mode="block", scope={"commands": [["npm", "run", "e2e:all"]]}), "live")
        self.assertEqual(self.state(mode="block", scope={"commands": [["npm", "run", "lint"]]}), "live")

    def test_a_script_is_looked_for_in_every_package_json_of_the_project(self):
        (self.root / "packages" / "web").mkdir(parents=True)
        (self.root / "packages" / "web" / "package.json").write_text(json.dumps({"scripts": {"fix": "eslint --fix"}}))
        (self.root / "node_modules" / "dep").mkdir(parents=True)
        (self.root / "node_modules" / "dep" / "package.json").write_text(json.dumps({"scripts": {"prepare": "x"}}))
        self.assertEqual(self.state(check=[{"script": "fix"}]), "live")
        self.assertEqual(self.state(check=[{"script": "lint"}]), "live")
        self.assertEqual(self.state(check=[{"script": "nowhere"}]), "stale")
        self.assertEqual(self.state(check=[{"script": "prepare"}]), "stale")

    def test_a_stale_notice_says_what_the_rule_was_and_what_to_use(self):
        self.seed(rule("old-fix", "Never run the fixer", mode="block", use="npm run lint",
                       scope={"commands": [["npm", "run", "fix"]]}, check=[{"script": "fix"}]))
        text = self.send("SessionStart", source="startup")["additionalContext"]
        self.assertIn("old-fix no longer matches the project", text)
        self.assertIn("Never run the fixer", text)
        self.assertIn("npm run lint", text)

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

    def test_python_and_other_runners_are_unwrapped(self):
        banned = [["pytest"]]
        for command in ("pytest", "uv run pytest -q", "uv run --frozen pytest tests/", "poetry run pytest",
                        "python -m pytest", "python3 -m pytest -x", "uv run python -m pytest", "pipenv run pytest",
                        "pdm run pytest", "hatch run pytest", ".venv/bin/pytest", "cd services/api && uv run pytest"):
            with self.subTest(command):
                self.assertTrue(block.matches(banned, command), command)
        for command in ("uv run ruff check", "python -m pip list", "uv run python scripts/pytest_report.py",
                        "grep pytest pyproject.toml", "uv pip install pytest"):
            with self.subTest(command):
                self.assertFalse(block.matches(banned, command), command)

    def test_banned_written_with_its_runner_matches_the_bare_form_too(self):
        banned = [["uv", "run", "ruff", "format", "."]]
        self.assertTrue(block.matches(banned, "ruff format ."))
        self.assertTrue(block.matches(banned, "uv run ruff format ."))
        self.assertFalse(block.matches(banned, "uv run ruff check ."))

    def test_just_make_and_npx(self):
        self.assertTrue(block.matches([["just", "fmt-fix"]], "just fmt-fix"))
        self.assertFalse(block.matches([["just", "fmt-fix"]], "just fmt-check"))
        self.assertTrue(block.matches([["make", "deploy"]], "make -j4 deploy"))
        self.assertTrue(block.matches([["prettier", "--write", "."]], "npx prettier --write ."))
        self.assertTrue(block.matches([["prettier", "--write", "."]], "pnpm exec prettier --write ."))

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


class ReplacementAlwaysRuns(Base):
    """The command the person said to use instead must never be denied by its own rule."""

    def test_a_replacement_that_wraps_the_banned_command_passes(self):
        self.seed(rule("no-bare-pytest", "Never run bare pytest", mode="block",
                       scope={"commands": [["pytest"]]}, use="uv run pytest"))
        for command in ("uv run pytest", "uv run pytest -q tests/unit", "cd services/api && uv run pytest",
                        "CI=1 uv run pytest -x"):
            with self.subTest(command):
                self.assertEqual(self.bash(command), {}, command)
        for command in ("pytest", "python -m pytest", "poetry run pytest", ".venv/bin/pytest -q",
                        "uv run pytest; pytest", "uv run pytest && python3 -m pytest",
                        "sh -c 'pytest'"):
            with self.subTest(command):
                self.assertEqual(self.bash(command).get("permissionDecision"), "deny", command)

    def test_a_replacement_with_another_runner_passes(self):
        (self.root / "package.json").write_text(json.dumps({"scripts": {"build": "vite build"}}))
        self.seed(rule("no-npm-build", "Never build with npm", mode="block",
                       scope={"commands": [["npm", "run", "build"]]}, use="pnpm run build"))
        self.assertEqual(self.bash("pnpm run build"), {})
        self.assertEqual(self.bash("pnpm run build --filter web"), {})
        self.assertEqual(self.bash("npm run build").get("permissionDecision"), "deny")
        self.assertEqual(self.bash("yarn run build").get("permissionDecision"), "deny")

    def test_a_replacement_that_cannot_be_read_changes_nothing(self):
        self.seed(rule("no-fix", "Never run fix", mode="block",
                       scope={"commands": [["npm", "run", "lint:fix"]]}, use="run 'the check"))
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


class ShellNamesAFile(Base):
    """A rule for files must also reach a shell command that changes one of them."""

    def setUp(self):
        super().setUp()
        (self.root / "docs" / "adr").mkdir(parents=True)
        (self.root / "docs" / "adr" / "a.md").write_text("# A\n")
        (self.root / "docs" / "other.md").write_text("# O\n")
        self.seed(rule("adr", "Do not edit the ADRs", scope={"paths": ["docs/adr/**"]}))

    def test_a_shell_write_is_stopped_once_with_the_rule_then_goes_through(self):
        command = "printf '\\nReviewed\\n' >> docs/adr/a.md"
        first = self.bash(command)
        self.assertEqual(first.get("permissionDecision"), "deny")
        self.assertIn("Do not edit the ADRs", first["permissionDecisionReason"])
        self.assertIn("run it again", first["permissionDecisionReason"])
        self.assertNotEqual(self.bash(command).get("permissionDecision"), "deny")

    def test_forms_of_writing(self):
        absolute = str(self.root / "docs" / "adr" / "a.md")
        for i, command in enumerate((
                "sed -i '' 's/a/b/' docs/adr/a.md", "cd docs/adr && echo x > a.md", "echo x >docs/adr/a.md",
                "python3 scripts/fix.py docs/adr/a.md", "rm docs/adr/a.md", "cat x | tee -a docs/adr/a.md",
                "echo x >> " + absolute, "git checkout HEAD -- docs/adr/a.md", "mv docs/other.md docs/adr/b.md",
                "rm -rf docs/adr", "uv run python tools/fmt.py --out=docs/adr/a.md",
                "perl -pi -e 's/a/b/' docs/adr/*.md")):
            with self.subTest(command):
                out = self.bash(command, session_id="w%d" % i)
                self.assertEqual(out.get("permissionDecision"), "deny", command)

    def test_reading_gets_the_rule_without_a_stop(self):
        for i, command in enumerate(("cat docs/adr/a.md", "git diff docs/adr/a.md", "grep -n A docs/adr/a.md",
                                     "tail -c 300 docs/adr/a.md | od -c", "sed -n 1,5p docs/adr/a.md",
                                     "git add docs/adr/a.md", "wc -l docs/adr/a.md 2>&1 | tail -1")):
            with self.subTest(command):
                out = self.bash(command, session_id="r%d" % i)
                self.assertNotEqual(out.get("permissionDecision"), "deny", command)
                self.assertIn("Do not edit the ADRs", out.get("additionalContext", ""), command)

    def test_other_files_and_plain_commands_are_untouched(self):
        for command in ("printf x >> docs/other.md", "just docs-fmt-check", "echo 'see docs/adr/a.md' > notes.txt",
                        "git commit -m 'docs/adr/a.md reviewed'", "ls docs", "cat ../outside/docs/adr/a.md",
                        "npm run lint"):
            with self.subTest(command):
                self.assertEqual(self.bash(command), {}, command)

    def test_a_rule_that_has_ended_does_not_stop_anything(self):
        self.seed(rule("adr", "Do not edit the ADRs", scope={"paths": ["docs/adr/**"]},
                       until=[{"date": "2020-01-01"}]))
        self.assertEqual(self.bash("echo x >> docs/adr/a.md"), {})

    def test_after_the_file_was_read_the_shell_write_is_not_stopped(self):
        self.send("PreToolUse", tool_name="Read", tool_input={"file_path": str(self.root / "docs/adr/a.md")})
        self.assertEqual(self.bash("echo x >> docs/adr/a.md"), {})


if __name__ == "__main__":
    unittest.main()
