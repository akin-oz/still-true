"""More forms the block matcher must read, and block rules named at session start, so that Claude knows a
block even when a command is written in a form the matcher cannot read."""
import sys
import unittest

from test_b4 import Base, rule

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import block  # noqa: E402

FIX = [["npm", "run", "lint:fix"]]


class Forms(unittest.TestCase):
    def blocked(self, banned, command, use=""):
        return block.matches(banned, command, use)

    def test_behind_timeout(self):
        for command in ("timeout 60 npm run lint:fix", "gtimeout 60 npm run lint:fix",
                        "timeout -k 5 60 npm run lint:fix", "timeout --signal=KILL 30s npm run lint:fix",
                        "timeout -s KILL 30s pnpm run lint:fix", "timeout 60 sh -c 'npm run lint:fix'"):
            with self.subTest(command):
                self.assertTrue(self.blocked(FIX, command))
        self.assertFalse(self.blocked(FIX, "timeout 60 npm run lint"))

    def test_after_shell_keywords(self):
        for command in ("if npm run lint; then npm run lint:fix; fi", "for f in a b; do npm run lint:fix; done",
                        "if npm run lint:fix; then echo ok; fi", "while npm run lint:fix; do sleep 1; done",
                        "npm run lint || { npm run lint:fix; }", "! npm run lint:fix",
                        "if x; then y; else npm run lint:fix; fi", "if x; then y; elif npm run lint:fix; then z; fi"):
            with self.subTest(command):
                self.assertTrue(self.blocked(FIX, command))
        for command in ("echo then npm run lint:fix", "if npm run lint; then echo ok; fi"):
            with self.subTest(command):
                self.assertFalse(self.blocked(FIX, command))

    def test_the_short_form_of_a_script_is_the_same_script(self):
        for command in ("pnpm lint:fix", "yarn lint:fix", "bun lint:fix", "pnpm run lint:fix",
                        "pnpm --filter web lint:fix", "pnpm -r run lint:fix", "timeout 60 pnpm lint:fix"):
            with self.subTest(command):
                self.assertTrue(self.blocked(FIX, command))
        for command in ("pnpm run lint:fix", "npm run lint:fix", "yarn lint:fix"):
            with self.subTest("banned short, " + command):
                self.assertTrue(self.blocked([["pnpm", "lint:fix"]], command))

    def test_npm_test_start_stop_restart_are_scripts(self):
        self.assertTrue(self.blocked([["npm", "test"]], "npm run test"))
        self.assertTrue(self.blocked([["npm", "run", "test"]], "npm test"))
        self.assertTrue(self.blocked([["npm", "run", "test"]], "npm t"))
        self.assertTrue(self.blocked([["npm", "run", "test"]], "pnpm test"))
        self.assertTrue(self.blocked([["npm", "run", "start"]], "yarn start"))

    def test_a_built_in_subcommand_is_not_a_script(self):
        for banned, command in ((["npm", "run", "install"], "pnpm install"), (["npm", "run", "build"], "bun build ./a.ts"),
                                (["npm", "run", "test"], "bun test"), (["npm", "run", "add"], "yarn add left-pad"),
                                (["npm", "run", "lint:fix"], "pnpm add lint:fix"), (["npm", "run", "ci"], "npm ci"),
                                (["npm", "run", "install"], "npm install")):
            with self.subTest(command):
                self.assertFalse(self.blocked([banned], command))

    def test_the_replacement_still_runs_behind_them(self):
        ban, use = [["pytest"]], "uv run pytest"
        for command in ("timeout 120 uv run pytest -q", "if true; then uv run pytest; fi", "CI=1 uv run pytest"):
            with self.subTest(command):
                self.assertFalse(self.blocked(ban, command, use))
        self.assertTrue(self.blocked(ban, "timeout 120 pytest -q", use))


class ABareTool(unittest.TestCase):
    """A ban on a tool alone (`npm`) is a ban on that tool as typed, not on every tool that runs scripts."""

    def test_only_the_tool_that_was_named(self):
        for command in ("npm test", "npm ci", "npm run build", "npm install left-pad", "cd web && npm test",
                        "sudo npm ci", "CI=1 npm test", "timeout 60 npm test", "/usr/local/bin/npm ci",
                        "npm --prefix web run build"):
            with self.subTest(command):
                self.assertTrue(block.matches([["npm"]], command))
        for command in ("pnpm test", "pnpm install", "yarn test", "yarn build", "bun run build", "bun lint",
                        "pnpm run build", "npx vitest run", "pnpm --filter web lint"):
            with self.subTest(command):
                self.assertFalse(block.matches([["npm"]], command))

    def test_the_other_tools_the_same_way(self):
        self.assertTrue(block.matches([["pnpm"]], "pnpm test"))
        self.assertTrue(block.matches([["pnpm"]], "pnpm run build"))
        self.assertTrue(block.matches([["pnpm"]], "pnpm install"))
        self.assertFalse(block.matches([["pnpm"]], "npm run build"))
        self.assertTrue(block.matches([["yarn"]], "yarn build"))
        self.assertFalse(block.matches([["yarn"]], "npm run build"))
        self.assertTrue(block.matches([["bun"]], "bun test"))
        self.assertFalse(block.matches([["bun"]], "pnpm test"))

    def test_a_ban_on_a_script_still_covers_every_tool(self):
        for command in ("npm run build", "pnpm build", "yarn build", "pnpm run build", "bun run build"):
            with self.subTest(command):
                self.assertTrue(block.matches([["npm", "run", "build"]], command))

    def test_the_replacement_with_another_tool_runs(self):
        # "never use npm here, use pnpm": every pnpm command passes, every npm command is denied.
        for command in ("pnpm install", "pnpm test", "pnpm run build", "pnpm lint"):
            with self.subTest(command):
                self.assertFalse(block.matches([["npm"]], command, "pnpm install"))
        self.assertTrue(block.matches([["npm"]], "npm install", "pnpm install"))


class TheReplacementInItsOtherSpellings(unittest.TestCase):
    """A command whose first words are the replacement passes, in every spelling of the same command."""

    def test_options_of_the_runner_do_not_change_what_it_is(self):
        ban, use = [["pytest"]], "uv run pytest"
        for command in ("uv run pytest", "uv run --frozen pytest", "uv run --frozen pytest -q tests/unit",
                        "uv run --with coverage pytest", "uv run -q --no-sync pytest -x",
                        "timeout 120 uv run --frozen pytest", "cd api && uv run --frozen pytest"):
            with self.subTest(command):
                self.assertFalse(block.matches(ban, command, use))
        for command in ("pytest", "pytest -q", "poetry run pytest", "python -m pytest", "uv run pytest; pytest",
                        "uv run --frozen ruff check && pytest", "uvx pytest"):
            with self.subTest(command):
                self.assertTrue(block.matches(ban, command, use))

    def test_the_short_form_of_the_replacement_script(self):
        ban, use = [["npm", "run", "build"]], "pnpm run build"
        for command in ("pnpm run build", "pnpm build", "pnpm build --watch", "pnpm --silent run build",
                        "CI=1 pnpm build"):
            with self.subTest(command):
                self.assertFalse(block.matches(ban, command, use))
        for command in ("npm run build", "yarn build", "bun run build", "yarn run build", "pnpm build; npm run build"):
            with self.subTest(command):
                self.assertTrue(block.matches(ban, command, use))

    def test_a_replacement_given_in_its_short_form(self):
        ban, use = [["npm", "run", "build"]], "pnpm build"
        self.assertFalse(block.matches(ban, "pnpm run build", use))
        self.assertFalse(block.matches(ban, "pnpm build", use))
        self.assertTrue(block.matches(ban, "npm run build", use))
        self.assertFalse(block.matches([["npm", "test"]], "npm run test:unit", "npm run test:unit"))
        self.assertTrue(block.matches([["npm", "test"]], "npm test", "npm run test:unit"))

    def test_a_replacement_that_is_a_longer_form_of_the_banned_command(self):
        ban, use = [["npx", "vitest"]], "npx vitest run"
        self.assertFalse(block.matches(ban, "npx vitest run src/a.test.ts", use))
        self.assertFalse(block.matches(ban, "npx --yes vitest run", use))
        self.assertTrue(block.matches(ban, "npx vitest", use))
        self.assertTrue(block.matches(ban, "npx vitest --watch", use))

    def test_a_replacement_that_is_the_start_of_the_banned_command(self):
        # "Never `git push --force`, use `git push`": the banned command starts with the replacement too.
        ban, use = [["git", "push", "--force"]], "git push"
        for command in ("git push --force", "git push origin main --force", "git push --force origin main",
                        "sudo git push --force", "sh -c 'git push --force'", "git push && git push --force"):
            with self.subTest(command):
                self.assertTrue(block.matches(ban, command, use))
        for command in ("git push", "git push origin main", "git push --force-with-lease", "git push -u origin x"):
            with self.subTest(command):
                self.assertFalse(block.matches(ban, command, use))
        self.assertTrue(block.matches([["git", "commit", "--no-verify"]], "git commit --no-verify -m x", "git commit"))
        self.assertFalse(block.matches([["git", "commit", "--no-verify"]], "git commit -m x", "git commit"))
        self.assertTrue(block.matches([["git", "push", "origin", "main"]], "git push origin main", "git push"))
        self.assertFalse(block.matches([["git", "push", "origin", "main"]], "git push origin dev", "git push"))

    def test_a_replacement_that_the_ban_also_covers_still_runs(self):
        # The replacement is itself a form of the banned command: it runs, as the person said.
        self.assertFalse(block.matches([["docker", "compose", "up"]], "docker compose up -d web", "docker compose up -d"))
        self.assertTrue(block.matches([["docker", "compose", "up"]], "docker compose up", "docker compose up -d"))
        self.assertFalse(block.matches([["npm"]], "npm ci", "npm ci"))
        self.assertTrue(block.matches([["npm"]], "npm install", "npm ci"))

    def test_a_lookalike_is_not_the_replacement(self):
        ban, use = [["npm", "run", "lint:fix"]], "npm run lint"
        self.assertTrue(block.matches(ban, "npm run lint:fix", use))
        self.assertTrue(block.matches(ban, "npm run lint && npm run lint:fix", use))
        self.assertFalse(block.matches(ban, "npm run lint", use))


class FormsThatWereMissed(unittest.TestCase):
    """The same banned command, started in a way the matcher did not read before."""

    def test_started_by_xargs(self):
        for command in ("xargs npm run lint:fix", "git ls-files | xargs npm run lint:fix",
                        "ls src | xargs -n 1 npm run lint:fix", "ls src | xargs -n1 -P 4 npm run lint:fix --",
                        "ls src | xargs -I{} npm run lint:fix {}", "ls src | xargs -I {} pnpm lint:fix {}",
                        "find . -name '*.ts' -print0 | xargs -0 npm run lint:fix",
                        "ls | xargs -r sh -c 'npm run lint:fix'", "ls | xargs timeout 60 npm run lint:fix"):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ("ls src | xargs npm run lint", "ls | xargs -n 1 echo npm run lint:fix", "ls | xargs"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_started_by_find(self):
        for command in ("find . -name '*.ts' -exec npm run lint:fix {} \\;", "find . -exec npm run lint:fix \\;",
                        "find src -type f -execdir npm run lint:fix {} +", "find . -ok npm run lint:fix \\;",
                        "find . -name a -exec echo {} \\; -exec npm run lint:fix \\;",
                        "find . -exec sh -c 'npm run lint:fix' \\;", "find . -exec pnpm lint:fix ';'"):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ("find . -name 'lint:fix'", "find . -exec npm run lint \\;",
                        "find . -exec grep -l 'npm run lint:fix' {} \\;", "find . -name '*.ts' -delete"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_run_in_another_folder_or_package(self):
        for command in ("npm --prefix web run lint:fix", "npm --prefix=web run lint:fix", "npm -w web run lint:fix",
                        "npm --workspace web run lint:fix", "npm --workspace=web run lint:fix",
                        "npm run -w web lint:fix", "npm run lint:fix -w web", "npm run --prefix web lint:fix",
                        "yarn workspace web lint:fix", "yarn workspace web run lint:fix",
                        "yarn --cwd web lint:fix", "pnpm -C web lint:fix", "pnpm --dir web run lint:fix",
                        "pnpm -F web lint:fix", "bun --cwd web run lint:fix", "npm -ws run lint:fix"):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ("npm --prefix web run lint", "yarn workspace web lint", "yarn workspace lint:fix build",
                        "npm --prefix lint:fix install", "yarn workspaces list"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_inside_backticks(self):
        for command in ("echo `npm run lint:fix`", "out=`npm run lint:fix`", "out=`cd web && npm run lint:fix`",
                        'echo "result: `npm run lint:fix`"', "`npm run lint:fix`",
                        "echo `pnpm lint:fix` done && true"):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ("echo 'run `npm run lint:fix` by hand'", "echo `npm run lint`",
                        'git commit -m "docs: mention \\`npm run lint:fix\\`"', "echo `date` npm run lint:fix"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_inside_a_substitution_in_double_quotes(self):
        for command in ('echo "result: $(npm run lint:fix)"', 'out="$(cd web; npm run lint:fix 2>&1)"',
                        'git commit -m "$(npm run lint:fix)"'):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ("echo 'result: $(npm run lint:fix)'", 'echo "costs \\$(npm run lint:fix)"',
                        'echo "$(npm run lint)"'):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_given_to_eval(self):
        for command in ('eval "npm run lint:fix"', "eval npm run lint:fix", "eval 'cd web && npm run lint:fix'",
                        'eval "npm run" "lint:fix"', "eval \"sh -c 'npm run lint:fix'\""):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ('eval "npm run lint"', 'eval "$CMD"', "eval 'echo npm run lint:fix'"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_an_option_means_what_it_means_for_that_tool(self):
        # For npm `-w` names a package and takes a value; for pnpm it is --workspace-root and takes none.
        for command in ("pnpm -w lint:fix", "pnpm -w run lint:fix", "pnpm --workspace-root lint:fix",
                        "npm -w lint:fix run lint:fix"):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        self.assertFalse(block.matches(FIX, "npm -w lint:fix run build"))

    def test_a_ban_on_the_starter_itself_still_holds(self):
        for banned, command in (("xargs", "ls | xargs rm"), ("xargs", "ls | xargs"), ("eval", 'eval "ls -la"'),
                                ("find", "find . -name a -exec rm {} \\;"), ("find", "find . -name a")):
            with self.subTest(command):
                self.assertTrue(block.matches([[banned]], command))

    def test_a_substitution_in_quotes_does_not_hide_what_follows(self):
        # A `)` or a quote inside the `$( )` belongs to it: the command after the closing quote is still read.
        for command in ("git commit -m \"$(cat <<'EOF'\nfix: a) the 5\" case\nEOF\n)\" && npm run lint:fix",
                        "echo \"$(echo ')')\" && npm run lint:fix",
                        'echo "$(echo "a) b")" ; npm run lint:fix',
                        'echo "$(basename "$(dirname "$f")")" && npm run lint:fix',
                        'echo "$(echo "$(npm run lint:fix)")"',
                        "echo \"$(cat <<EOF\n1) $(npm run lint:fix)\nEOF\n)\""):
            with self.subTest(command):
                self.assertTrue(block.matches(FIX, command))
        for command in ("git commit -m \"$(cat <<'EOF'\nfix: a) drop npm run lint:fix\n\n"
                        "npm run lint:fix is gone, don't \"use\" it\nEOF\n)\"",
                        "git commit -m \"$(cat <<'EOF'\n1) first\nnpm run lint:fix\n2) $(npm run lint:fix)\nEOF\n)\""
                        " && git push",
                        'echo "$(echo "a) b")" ; npm run lint'):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_a_substitution_in_quotes_leaves_no_broken_word_behind(self):
        # `$()` stands where the substitution stood; before, half of it was left in a word such as `$f))`.
        named = block.files_named('wc -l "$(basename "$(dirname "$f")")" src/a.ts')
        self.assertEqual(sorted(set(named)), [("$()", False), ("$f", False), ("src/a.ts", False)])

    def test_a_command_that_only_mentions_it_still_passes(self):
        for command in ("grep -rn 'npm run lint:fix' .", "grep npm run lint:fix README.md", "echo npm run lint:fix",
                        "echo 'npm run lint:fix'", 'echo "never npm run lint:fix"',
                        "git commit -m 'stop using npm run lint:fix'",
                        'git commit -m "chore: drop npm run lint:fix from CI"',
                        "git commit -m \"$(cat <<'EOF'\nfix: no more npm run lint:fix\n\nnpm run lint:fix is gone\nEOF\n)\"",
                        "rg 'xargs npm run lint:fix'", "cat package.json | grep lint:fix",
                        "git log --grep='npm run lint:fix'", "printf '%s\\n' 'find . -exec npm run lint:fix'"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_what_cannot_be_read_is_allowed(self):
        # Nothing in these says which command will run: it comes from a variable, from input or from a file.
        for command in ('eval "$CMD"', "$RUNNER run lint:fix", "echo lint:fix | xargs npm run", "sh ./scripts/fix.sh",
                        "cat cmds.txt | xargs -I{} sh -c '{}'", "source ./env.sh"):
            with self.subTest(command):
                self.assertFalse(block.matches(FIX, command))

    def test_the_learn_job_still_reads_only_what_was_typed_first(self):
        self.assertEqual(block.typed_programs("ls | xargs npm run build"), ["xargs"])
        self.assertEqual(block.typed_programs("out=`secretword --now`; npm test"), ["npm"])
        self.assertEqual(block.typed_programs('echo "$(secretword --now)" ; npm test'), ["npm"])
        self.assertEqual(block.typed_programs('eval "secretword --now"'), ["eval"])


def block_rule(rule_id, text, banned, use=""):
    return rule(rule_id, text, mode="block", use=use,
                scope={"commands": [banned], "paths": [], "words": [], "runs": []})


class ThroughTheHook(Base):
    """The same, as the hook answers a shell command that is about to run."""

    def decision(self, command):
        return self.bash(command).get("permissionDecision")

    def test_a_ban_on_npm_alone_lets_pnpm_through(self):
        self.seed(block_rule("no-npm", "Use pnpm in this repo, never npm", ["npm"], "pnpm install"))
        for command in ("npm install", "npm test", "cd web && npm ci"):
            with self.subTest(command):
                self.assertEqual(self.decision(command), "deny")
        for command in ("pnpm install", "pnpm test", "pnpm run build", "yarn build"):
            with self.subTest(command):
                self.assertIsNone(self.decision(command))

    def test_the_replacement_runs_in_its_other_spellings(self):
        self.seed(block_rule("uv", "Run the tests through uv", ["pytest"], "uv run pytest"),
                  block_rule("build", "Build with pnpm", ["npm", "run", "build"], "pnpm run build"))
        for command in ("uv run --frozen pytest", "uv run pytest -q", "pnpm build", "pnpm run build"):
            with self.subTest(command):
                self.assertIsNone(self.decision(command))
        for command in ("pytest -q", "npm run build", "yarn build", "uv run --frozen pytest; pytest"):
            with self.subTest(command):
                self.assertEqual(self.decision(command), "deny")

    def test_the_missed_forms_are_denied_and_a_mention_is_not(self):
        self.seed(block_rule("no-fix", "Never run the lint fixer", ["npm", "run", "lint:fix"], "npm run lint"))
        for command in ("git ls-files | xargs npm run lint:fix", "find . -name '*.ts' -exec npm run lint:fix {} \\;",
                        "npm --prefix web run lint:fix", "npm -w web run lint:fix", "yarn workspace web lint:fix",
                        "echo `npm run lint:fix`", 'eval "npm run lint:fix"'):
            with self.subTest(command):
                self.assertEqual(self.decision(command), "deny")
        for command in ("grep -rn 'npm run lint:fix' .", "echo npm run lint:fix",
                        "git commit -m 'stop using npm run lint:fix'", "git ls-files | xargs npm run lint"):
            with self.subTest(command):
                self.assertIsNone(self.decision(command))


class BlocksNamedAtSessionStart(Base):
    def setUp(self):
        super().setUp()
        self.seed(rule("no-fix", "Never run the lint fixer", mode="block", use="npm run lint",
                       scope={"commands": [["npm", "run", "lint:fix"]], "paths": [], "words": [], "runs": []}),
                  rule("api-zod", "Validate API input with zod",
                       scope={"commands": [], "paths": ["src/api/**"], "words": [], "runs": []}))

    def test_a_block_rule_is_one_line_with_its_command_and_what_to_use(self):
        text = self.send("SessionStart", source="startup")["additionalContext"]
        line = [l for l in text.splitlines() if "no-fix" in l]
        self.assertEqual(len(line), 1)
        self.assertIn("`npm run lint:fix`", line[0])
        self.assertIn("Never run the lint fixer", line[0])
        self.assertIn("npm run lint", line[0].split("lint:fix`", 1)[1])

    def test_rules_for_files_are_still_left_out_and_counted(self):
        text = self.send("SessionStart", source="startup")["additionalContext"]
        self.assertNotIn("zod", text)
        self.assertIn("1 more rules apply only to some files or tasks", text)

    def test_a_subagent_gets_the_block_line_too(self):
        text = self.send("SubagentStart", agent="sub-1").get("additionalContext", "")
        self.assertIn("`npm run lint:fix`", text)

    def test_the_block_still_denies_as_before(self):
        self.send("SessionStart", source="startup")
        self.assertEqual(self.bash("pnpm lint:fix").get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
