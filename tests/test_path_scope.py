"""N6: a rule for files is delivered wherever its pattern says, and `record` never prints "Recorded" for a
pattern that cannot match. Brace globs, dot files, and shell commands that name the file another way."""
import sys
import unittest

from test_b4 import Base, rule
from test_record import Project

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "solution" / "lib"))
from st import block, scope  # noqa: E402


class Patterns(unittest.TestCase):
    def table(self, cases):
        for pattern, path, expected in cases:
            with self.subTest(pattern=pattern, path=path):
                self.assertEqual(scope.path_matches(pattern, path), expected)

    def test_braces(self):
        self.table([
            ("src/{api,web}/**", "src/api/a.ts", True),
            ("src/{api,web}/**", "src/web/x/b.ts", True),
            ("src/{api,web}/**", "src/db/a.ts", False),
            ("src/**/*.{ts,tsx}", "src/a/B.tsx", True),
            ("src/**/*.{ts,tsx}", "src/a/B.ts", True),
            ("src/**/*.{ts,tsx}", "src/a/B.js", False),
            ("*.{yml,yaml}", "ci/deploy.yaml", True),
            ("*.{yml,yaml}", "ci/deploy.json", False),
            ("{docs,notes}/*.md", "notes/a.md", True),
            ("{docs,notes}/*.md", "src/a.md", False),
            ("src/{a,b}/{x,y}.ts", "src/b/x.ts", True),
            ("src/{a,b}/{x,y}.ts", "src/b/z.ts", False),
            ("app/[id]/page.tsx", "app/[id]/page.tsx", True),      # brackets are part of the name, as before
        ])

    def test_a_leading_dot_belongs_to_the_name(self):
        self.table([
            (".env", ".env", True),
            (".env", "apps/web/.env", True),
            (".env", "apps/web/env", False),
            (".env", "env", False),
            (".env", "apps/web/.env.local", False),
            (".env*", "apps/web/.env.local", True),
            ("**/.env", "apps/web/.env", True),
            ("**/.env", ".env", True),
            (".github/workflows/**", ".github/workflows/ci.yml", True),
            (".github/**", "github/workflows/ci.yml", False),
            ("src/.eslintrc.json", "src/.eslintrc.json", True),
            ("./src/a.ts", "src/a.ts", True),
            ("./.env", ".env", True),
            ("/src/**", "src/a.ts", True),                         # from the project root, as before
            ("src/api/", "src/api/a.ts", True),
        ])

    def test_the_paths_option_is_split_at_commas_outside_braces(self):
        self.assertEqual(scope.split_patterns("src/{api,web}/**, docs/*.md"), ["src/{api,web}/**", "docs/*.md"])
        self.assertEqual(scope.split_patterns("src/**/*.{ts,tsx}"), ["src/**/*.{ts,tsx}"])
        self.assertEqual(scope.split_patterns("tests/**,src/**"), ["tests/**", "src/**"])
        self.assertEqual(scope.split_patterns(None), [])


class Recording(Project):
    def test_a_brace_glob_is_kept_as_one_pattern(self):
        done = self.record("--new", "--paths", "src/{api,web}/**,docs/*.md")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.rules()[0]["scope"]["paths"], ["src/{api,web}/**", "docs/*.md"])
        self.assertIn("files matching src/{api,web}/**, docs/*.md", self.rules()[0]["applies"])

    def test_a_brace_glob_is_tied_to_each_of_its_folders(self):
        (self.root / "src" / "api").mkdir(parents=True)
        self.assertEqual(self.record("--new", "--paths", "src/{api,web}/**").returncode, 0)
        self.assertEqual(self.rules()[0]["check"], [{"any-path": ["src/api", "src/web"]}])

    def test_a_file_name_that_matches_in_any_folder_is_not_tied_to_the_one_in_the_root(self):
        (self.root / "apps" / "web").mkdir(parents=True)
        (self.root / ".env").write_text("MODE=dev\n")
        (self.root / "apps" / "web" / ".env").write_text("MODE=dev\n")
        self.assertEqual(self.record("--new", "--paths", ".env").returncode, 0)
        self.assertEqual(self.rules()[0]["check"], [])

    def test_a_folder_given_by_its_name_is_still_tied_to_it(self):
        (self.root / "docs").mkdir()
        self.assertEqual(self.record("--new", "--paths", "docs").returncode, 0)
        self.assertEqual(self.rules()[0]["check"], [{"path": "docs"}])

    def test_a_pattern_that_cannot_match_is_refused_and_nothing_is_written(self):
        for pattern in ("src/{api,web/**", "src/api}/**", "src/{a,{b,c}}/**", "~/notes/*.md", "../other/**",
                        "src/../../x.ts", "!src/**", "src\\api\\**", ".", "./", "/"):
            with self.subTest(pattern):
                done = self.record("--new", "--paths", pattern)
                self.assertNotEqual(done.returncode, 0)
                self.assertNotIn("Recorded", done.stdout + done.stderr)
                self.assertIn("cannot match", done.stderr)
                self.assertIn("Nothing was written", done.stderr)
                self.assertEqual(self.rules(), [])

    def test_one_bad_pattern_among_good_ones_refuses_the_whole_record(self):
        done = self.record("--new", "--paths", "src/**,~/notes/*.md")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("~/notes/*.md", done.stderr)
        self.assertEqual(self.rules(), [])

    def test_a_full_path_inside_the_project_is_kept_from_the_project_root(self):
        done = self.record("--new", "--paths", str(self.root / "src" / "api") + "/**")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.rules()[0]["scope"]["paths"], ["src/api/**"])

    def test_a_secret_in_the_paths_is_still_refused_first_and_not_echoed(self):
        secret = "ghp_" + "Ab1" * 12
        done = self.record("--new", "--paths", "~/" + secret)
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn(secret, done.stdout + done.stderr)


def file_rule(rule_id, text, *paths):
    return rule(rule_id, text, scope={"commands": [], "paths": list(paths), "words": [], "runs": []})


class Delivered(Base):
    """Through the hook. Each test uses its own rule, because a rule is given once per session."""

    def setUp(self):
        super().setUp()
        for path in ("docs/adr/001.md", "docs/guide.md", "src/api/users.ts", "src/web/app.ts", "apps/web/.env",
                     "logs/build.log", "build/out.js", "README.md"):
            full = self.root / path
            full.parent.mkdir(parents=True, exist_ok=True)
            full.write_text("x\n")
        self.seed(file_rule("adr", "ADR 001 is accepted: do not rewrite it", "docs/adr/001.md"),
                  file_rule("both", "API and web validate input with zod", "src/{api,web}/**"),
                  file_rule("env", "Env files list names only", ".env"),
                  file_rule("log", "The build log is appended to, never truncated", "logs/build.log"))

    def tool(self, name, path):
        return self.send("PreToolUse", tool_name=name, tool_input={"file_path": str(self.root / path)})

    def stopped(self, command, text, **extra):
        out = self.bash(command, **extra)
        self.assertEqual(out.get("permissionDecision"), "deny", command)
        self.assertIn(text, out["permissionDecisionReason"])
        self.assertIn("stopped once", out["permissionDecisionReason"])

    def told(self, command, text, **extra):
        out = self.bash(command, **extra)
        self.assertIsNone(out.get("permissionDecision"), command)
        self.assertIn(text, out.get("additionalContext", ""))

    def silent(self, command, **extra):
        self.assertEqual(self.bash(command, **extra), {}, command)

    def test_a_rule_on_env_reaches_one_in_a_sub_folder(self):
        self.assertIn("Env files list names only", self.tool("Read", "apps/web/.env").get("additionalContext", ""))
        self.assertEqual(self.tool("Read", "apps/web/env.ts"), {})

    def test_a_rule_on_env_stops_the_first_edit_of_one_in_a_sub_folder(self):
        out = self.tool("Edit", "apps/web/.env")
        self.assertEqual(out.get("permissionDecision"), "deny")
        self.assertIn("Env files list names only", out["permissionDecisionReason"])

    def test_a_brace_rule_reaches_both_folders_and_no_other(self):
        self.assertIn("zod", self.tool("Read", "src/web/app.ts").get("additionalContext", ""))
        self.assertEqual(self.tool("Read", "docs/guide.md"), {})
        self.told("cat src/api/users.ts", "zod", session_id="s2")

    def test_the_folder_above_the_file(self):
        self.stopped("rm -rf docs", "ADR 001")
        self.silent("rm -rf docs")                                 # given once
        self.stopped("git checkout -- docs/adr", "ADR 001", session_id="s2")
        self.stopped("mv docs old-docs", "ADR 001", session_id="s3")
        self.stopped("rm -rf apps", "Env files", session_id="s4")  # a file name that matches in any folder
        self.stopped("cd docs && rm -rf adr", "ADR 001", session_id="s5")

    def test_the_folder_above_the_file_only_for_a_command_that_could_change_it(self):
        # Reading a folder brings the rules for the folder itself, as before, not every rule below it.
        self.silent("ls docs")
        self.silent("grep -rn zod src")
        self.silent("rm -rf build")
        self.silent("npx eslint .")                                # the project root never brings them all

    def test_a_glob(self):
        self.stopped("rm docs/adr/*.md", "ADR 001")
        self.told("cat docs/**/*.md", "ADR 001", session_id="s2")
        self.told("cat docs/adr/00?.md", "ADR 001", session_id="s3")
        self.told("wc -l docs/{adr,notes}/*.md", "ADR 001", session_id="s4")
        self.stopped("npx prettier --write 'src/*/users.ts'", "zod", session_id="s5")
        self.silent("cat docs/adr/*.txt", session_id="s6")
        self.silent("cat docs/*.md", session_id="s6")              # docs/guide.md only

    def test_a_redirection_glued_to_a_word(self):
        self.stopped("echo x>>logs/build.log", "build log")
        self.stopped("echo x>logs/build.log", "build log", session_id="s2")
        self.stopped("node build.js 2>>logs/build.log", "build log", session_id="s3")
        self.assertIn(("logs/build.log", True), block.files_named("echo x>>logs/build.log"))

    def test_pushd(self):
        self.stopped("pushd docs/adr && rm 001.md", "ADR 001")
        self.told("pushd src && ls && popd && cat docs/adr/001.md", "ADR 001", session_id="s2")
        self.silent("pushd build && rm 001.md && popd", session_id="s3")
        self.assertEqual(block.files_named("pushd a && rm x && pushd b && rm y && popd && rm z && popd && rm w"),
                         [("a/x", True), ("a/b/y", True), ("a/z", True), ("w", True)])

    def test_an_unrelated_command_gets_nothing(self):
        self.silent("cat README.md")
        self.silent("rm build/out.js")
        self.silent("ls *.md")


if __name__ == "__main__":
    unittest.main()
