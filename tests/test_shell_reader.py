"""The shell reader: redirections, heredocs and line continuations. What it reads decides what is denied and
which program name the learn job keeps, so a heredoc body is data: never a command, never kept."""
import json
import re
import pathlib
import sys
import unittest

from test_b4 import PLUGIN, Base, rule

sys.path.insert(0, str(PLUGIN / "lib"))
from st import block  # noqa: E402

BAN = [["npm", "run", "lint:fix"]]
# Built at run time. They stand in for what a person types into a heredoc, a password included.
BODY_WORDS = ["tiger" + "lily" + "99", "rotated" + "today", "appuser" + "x1"]
HEREDOC = 'psql "$DATABASE_URL" <<SQL\nALTER USER %s WITH PASSWORD\n%s %s\nSQL' % (
    BODY_WORDS[2], BODY_WORDS[0], BODY_WORDS[1])


class Redirections(unittest.TestCase):
    """P5: `2>&1` is one redirection, not a `&` that starts a command called `1`."""

    def test_the_program_is_npm_only(self):
        for command in ("npm test 2>&1", "npm test >/dev/null 2>&1", "npm test 2>&1 | tail -5",
                        "npm test &> out.log", "npm test &>> out.log", "npm test >& out.log", "npm test 1>&2",
                        "npm test <&0", "npm test 2>&-", "npm test >|out.log"):
            with self.subTest(command):
                self.assertEqual(block.typed_programs(command), ["npm"])
                self.assertEqual(block.programs(command)[:1], ["npm"])

    def test_a_real_ampersand_still_separates_commands(self):
        self.assertEqual(block.typed_programs("npm test & pnpm lint"), ["npm", "pnpm"])
        self.assertEqual(block.typed_programs("npm test && pnpm lint"), ["npm", "pnpm"])
        self.assertEqual(block.typed_programs("npm test 2>&1 & pnpm lint"), ["npm", "pnpm"])
        self.assertTrue(block.matches(BAN, "npm test 2>&1 & npm run lint:fix"))
        self.assertTrue(block.matches(BAN, "npm test 2>&1; npm run lint:fix 2>&1"))

    def test_a_redirection_glued_to_a_word_ends_that_word(self):
        for command in ("npm run lint:fix>out.log", "npm run lint:fix>>out.log 2>&1", "npm run lint:fix&>out.log",
                        "npm run lint:fix<in.txt", "npm run lint:fix2>out.log"):
            with self.subTest(command):
                self.assertEqual(block.matches(BAN, command), not command.startswith("npm run lint:fix2"))
        self.assertEqual(block.files_named("echo x>>notes.md"), [("x", False), ("notes.md", True)])
        self.assertEqual(block.files_named("cat a.txt>out.log"), [("a.txt", False), ("out.log", True)])
        self.assertEqual(block.files_named("node build.js 2>err.log"), [("build.js", True), ("err.log", True)])

    def test_a_redirection_to_a_file_descriptor_names_no_file(self):
        for command in ("node build.js 2>&1", "node build.js >&2", "node build.js 2>&-", "node build.js 1>&2 2>&1"):
            with self.subTest(command):
                self.assertEqual(block.files_named(command), [("build.js", True)])
        self.assertEqual(block.files_named("node build.js > out.log 2>&1"), [("build.js", True), ("out.log", True)])
        self.assertEqual(block.files_named("cat a.txt &> out.log"), [("a.txt", False), ("out.log", True)])
        self.assertEqual(block.files_named("cat a.txt &>> out.log"), [("a.txt", False), ("out.log", True)])
        self.assertEqual(block.files_named("cat a.txt >& out.log"), [("a.txt", False), ("out.log", True)])


class HeredocBodies(unittest.TestCase):
    """P6, R1, R5, R8: the body of a heredoc is data."""

    def test_only_the_first_word_of_the_command_is_a_program(self):
        for command in (HEREDOC, HEREDOC.replace("<<SQL", "<<'SQL'"), HEREDOC.replace("<<SQL", '<< "SQL"'),
                        HEREDOC.replace("<<SQL", "<<-SQL").replace("\nSQL", "\n\tSQL"),
                        HEREDOC.replace("<<SQL", "<<\\SQL"),
                        HEREDOC.replace("\nSQL", ""),              # never closed: the body runs to the end
                        HEREDOC + "\n"):
            with self.subTest(command):
                self.assertEqual(block.typed_programs(command), ["psql"])
                self.assertEqual(block.programs(command), ["psql"])

    def test_what_follows_the_heredoc_is_read_again(self):
        self.assertEqual(block.typed_programs(HEREDOC + "\nnpm test"), ["psql", "npm"])
        self.assertEqual(block.typed_programs("psql <<A && node <<B\none two\nA\nthree four\nB\nnpm test"),
                         ["psql", "node", "npm"])
        self.assertEqual(block.typed_programs("psql <<SQL | tee out.txt; npm test\nselect 1\nSQL"),
                         ["psql", "tee", "npm"])

    def test_a_here_string_and_arithmetic_are_not_heredocs(self):
        self.assertEqual(block.typed_programs("psql <<< 'select 1'\nnpm test"), ["psql", "npm"])
        self.assertTrue(block.matches(BAN, "echo $((1<<2))\nnpm run lint:fix"))
        self.assertTrue(block.matches(BAN, "x=$(( 1 << 4 ))\nnpm run lint:fix"))

    def test_a_body_line_that_starts_with_a_banned_command_is_not_denied(self):
        for command in ("cat > notes.md <<EOF\nnpm run lint:fix is the one we never run\nEOF",
                        "git commit -F - <<'EOF'\ndocs: say why\n\nnpm run lint:fix\nEOF",
                        "python3 - <<'EOF'\nprint('x')\nnpm run lint:fix\nEOF",
                        "cat <<-EOF > notes.md\n\tnpm run lint:fix\n\tEOF"):
            with self.subTest(command):
                self.assertFalse(block.matches(BAN, command))

    def test_a_banned_command_outside_the_body_is_still_denied(self):
        for command in ("cat > notes.md <<EOF\ntext\nEOF\nnpm run lint:fix",
                        "npm run lint:fix <<EOF\ntext\nEOF",
                        "cat <<EOF > notes.md && npm run lint:fix\ntext\nEOF",
                        "cat > notes.md <<EOF\ntext\nEOF\ncat > b.md <<EOF\nmore\nEOF\nnpm run lint:fix"):
            with self.subTest(command):
                self.assertTrue(block.matches(BAN, command))

    def test_a_heredoc_fed_to_a_shell_is_a_script_and_is_still_read(self):
        for command in ("bash <<EOF\nnpm run lint:fix\nEOF", "sh -s <<'EOF'\ncd web\nnpm run lint:fix\nEOF",
                        "cat <<EOF | sh\nnpm run lint:fix\nEOF", "sudo bash <<EOF\nnpm run lint:fix\nEOF",
                        "sudo -u deploy bash <<EOF\nnpm run lint:fix\nEOF", "env -i /bin/sh -e <<EOF\nnpm run lint:fix\nEOF",
                        "bash -o pipefail <<EOF\nnpm run lint:fix\nEOF", "bash > out.log 2>&1 <<EOF\nnpm run lint:fix\nEOF",
                        "cat <<EOF |\nnpm run lint:fix\nEOF\nsh", "docker exec -i web sh <<EOF\nnpm run lint:fix\nEOF",
                        "ksh <<EOF\nnpm run lint:fix\nEOF", "fish <<EOF\nnpm run lint:fix\nEOF",
                        "su - deploy <<EOF\nnpm run lint:fix\nEOF", "sudo -i <<EOF\nnpm run lint:fix\nEOF",
                        "source /dev/stdin <<EOF\nnpm run lint:fix\nEOF", ". /dev/stdin <<EOF\nnpm run lint:fix\nEOF"):
            with self.subTest(command):
                self.assertTrue(block.matches(BAN, command))
        # A shell that runs a script file or `-c` only reads the heredoc as input.
        self.assertFalse(block.matches(BAN, "bash build.sh <<EOF\nnpm run lint:fix\nEOF"))
        self.assertFalse(block.matches(BAN, "sh -c 'cat' <<EOF\nnpm run lint:fix\nEOF"))
        self.assertFalse(block.matches(BAN, "bash -lc 'cat > notes.md' <<EOF\nnpm run lint:fix\nEOF"))
        self.assertFalse(block.matches(BAN, "git add . && git commit -F - <<EOF\nnpm run lint:fix\nEOF"))
        self.assertFalse(block.matches(BAN, "sudo tee /etc/notes <<EOF\nnpm run lint:fix\nEOF"))

    def test_a_command_substitution_in_an_unquoted_body_still_runs_and_is_read(self):
        # The shell expands `$( )` in a heredoc body unless the delimiter is quoted.
        self.assertTrue(block.matches(BAN, "cat > notes.md <<EOF\nresult: $(npm run lint:fix)\nEOF"))
        self.assertTrue(block.matches(BAN, "cat <<EOF\n$(cd web && npm run lint:fix 2>&1)\nEOF"))
        self.assertTrue(block.touches_rules("cat > notes.md <<EOF\n$(rm -rf .still-true)\nEOF"))
        for quoted in ("<<'EOF'", '<<"EOF"', "<<\\EOF"):
            with self.subTest(quoted):
                self.assertFalse(block.matches(BAN, "cat > notes.md %s\nresult: $(npm run lint:fix)\nEOF" % quoted))
        # One that cannot be read is skipped; the rest of the command is still read.
        self.assertTrue(block.matches(BAN, "cat > notes.md <<EOF\ncosts $(echo it's\nEOF\nnpm run lint:fix"))
        self.assertEqual(block.typed_programs("psql <<EOF\n$(%s --now)\nEOF" % BODY_WORDS[0]), ["psql"])

    def test_a_comment_that_mentions_a_heredoc_does_not_start_one(self):
        self.assertTrue(block.matches(BAN, "# write it with cat <<EOF\nnpm run lint:fix"))
        self.assertTrue(block.matches(BAN, "echo start  # then cat <<EOF as before\nnpm run lint:fix\n"))
        self.assertEqual(block.typed_programs("# uses <<SQL below\npsql -f x.sql"), ["psql"])

    def test_a_comment_with_an_apostrophe_does_not_break_reading(self):
        self.assertTrue(block.matches(BAN, "# don't skip this\nnpm run lint:fix"))
        self.assertTrue(block.matches(BAN, "npm run lint:fix # it's the fixer"))
        self.assertEqual(block.typed_programs("npm test # that's all"), ["npm"])

    def test_a_hash_inside_a_word_is_not_a_comment(self):
        self.assertTrue(block.matches(BAN, "echo a#b && npm run lint:fix"))
        self.assertTrue(block.matches(BAN, "echo $# ; npm run lint:fix"))
        self.assertTrue(block.matches(BAN, "curl http://localhost/#top; npm run lint:fix"))
        self.assertTrue(block.matches(BAN, "echo '# not a comment' && npm run lint:fix"))
        self.assertFalse(block.matches(BAN, "echo ok # npm run lint:fix"))

    def test_no_word_of_a_script_body_is_named_as_the_program_typed(self):
        self.assertEqual(block.typed_programs("bash <<EOF\n%s --now\nEOF" % BODY_WORDS[0]), ["bash"])

    def test_an_apostrophe_in_the_body_does_not_break_reading(self):
        command = "cat > notes.md <<EOF\nit's what we don't run\nEOF\nnpm run lint:fix"
        self.assertTrue(block.matches(BAN, command))
        self.assertEqual(block.typed_programs(command), ["npm"])
        self.assertEqual(block.files_named("cat > notes.md <<EOF\nit's here\nEOF"), [("notes.md", True)])
        self.assertEqual(block.files_named('cat >> notes.md <<EOF\nsay "hi\nEOF'), [("notes.md", True)])

    def test_body_words_are_not_named_as_files(self):
        self.assertEqual(block.files_named("cat > notes.md <<EOF\nsee src/api/users.ts and rm old.txt\nEOF"),
                         [("notes.md", True)])

    def test_a_body_that_mentions_the_rules_folder_does_not_touch_it(self):
        self.assertFalse(block.touches_rules("cat > notes.md <<EOF\nrules live in .still-true/rules\nEOF"))
        self.assertFalse(block.touches_rules("cat > notes.md <<EOF\ndon't edit .still-true/rules\nEOF"))
        self.assertTrue(block.touches_rules("cat > .still-true/rules/x.json <<EOF\n{}\nEOF"))
        self.assertTrue(block.touches_rules("cat <<EOF > .still-true/rules/x.json\nit's\nEOF"))
        self.assertTrue(block.touches_rules("bash <<EOF\nrm -rf .still-true\nEOF"))


class Continuations(unittest.TestCase):
    """R7: a backslash at the end of a line joins it to the next one."""

    def test_a_banned_command_split_over_lines_is_denied(self):
        for command in ("npm run \\\n  lint:fix", "npm \\\n  run \\\n  lint:fix --quiet",
                        "cd web && \\\n  npm run lint:fix", "npm run lint\\\n:fix",
                        "echo start; npm run \\\n\tlint:fix 2>&1 | tail -3"):
            with self.subTest(command):
                self.assertTrue(block.matches(BAN, command))

    def test_other_commands_split_over_lines_are_read_and_pass(self):
        self.assertFalse(block.matches(BAN, "npm run \\\n  lint"))
        self.assertEqual(block.typed_programs("npm test \\\n  --watch=false \\\n  2>&1"), ["npm"])
        self.assertEqual(block.typed_programs('docker run \\\n  -e "A=b c" \\\n  img'), ["docker"])

    def test_inside_single_quotes_a_backslash_is_just_a_backslash(self):
        self.assertFalse(block.matches(BAN, "echo 'npm run \\\nlint:fix'"))
        self.assertEqual(block.typed_programs("printf 'a\\\nb' ; npm test"), ["npm"])

    def test_an_escaped_character_is_not_an_operator_or_a_quote(self):
        self.assertEqual(block.typed_programs("git commit -m it\\'s\\;done && npm test"), ["git", "npm"])
        self.assertFalse(block.matches(BAN, "echo a\\;npm run lint:fix"))


class ThroughTheHook(Base):
    """The same cases as the callers see them: the deny, the rules-folder guard and the per-session store."""

    def setUp(self):
        super().setUp()
        self.seed(rule("no-fix", "Never run the lint fixer", mode="block", use="npm run lint",
                       scope={"commands": BAN, "paths": [], "words": [], "runs": []}))

    def failed(self, command):
        # The fields Claude Code sends for a failed Bash call (hooks page, PostToolUseFailure input).
        return self.send("PostToolUseFailure", tool_name="Bash", permission_mode="default",
                         transcript_path=str(self.root / "t.jsonl"), tool_use_id="toolu_01",
                         tool_input={"command": command, "description": "run it"},
                         error="Exit code 1\nconnection refused", is_interrupt=False, duration_ms=412)

    def worked(self, command):
        return self.send("PostToolUse", tool_name="Bash", tool_input={"command": command},
                         tool_response={"stdout": "", "stderr": ""})

    def kept(self):
        """Everything the plugin keeps between calls, as (file name, text)."""
        return [(path.name, path.read_text()) for path in sorted(pathlib.Path(self.data).rglob("*"))
                if path.is_file()]

    def markers(self):
        """Every stored item. Since Block 7b a failed command also leaves 12 hex characters of a keyed hash
        (`again:`); they are shown here as `#`, and anything else after `again:` fails the comparison."""
        items = sorted(item for _, text in self.kept() for item in json.loads(text))
        return [re.sub(r"^again:[0-9a-f]{12}$", "again:#", item) for item in items]

    def test_a_failing_heredoc_command_keeps_the_program_name_and_no_body_word(self):
        self.failed(HEREDOC)
        self.assertEqual(self.markers(), ["again:#", "failed:psql"])
        everything = " ".join(name + " " + text for name, text in self.kept())
        for word in BODY_WORDS:
            self.assertNotIn(word, everything)

    def test_no_body_word_is_kept_whatever_the_heredoc_looks_like(self):
        for i, command in enumerate((HEREDOC.replace("<<SQL", "<<-'SQL'"), HEREDOC.replace("\nSQL", ""),
                                     HEREDOC + "\n", "bash <<EOF\n%s --now\nEOF" % BODY_WORDS[0],
                                     "cat <<EOF | sh\n%s\nEOF" % BODY_WORDS[0],
                                     "cat > a.txt <<EOF\nit's %s\n%s\nEOF" % (BODY_WORDS[0], BODY_WORDS[1]))):
            with self.subTest(i):
                self.failed(command)
                everything = " ".join(name + " " + text for name, text in self.kept())
                for word in BODY_WORDS:
                    self.assertNotIn(word, everything)

    def test_a_redirection_is_not_kept_as_a_program(self):
        self.failed("npm test 2>&1")
        self.assertEqual(self.markers(), ["again:#", "failed:npm"])
        self.assertIn("a command failed earlier", self.worked("npm test 2>&1").get("additionalContext", ""))
        self.assertEqual(self.markers(), [])

    def test_a_failing_command_split_over_lines_keeps_its_program(self):
        self.failed("npm run \\\n  build 2>&1")
        self.assertEqual(self.markers(), ["again:#", "failed:npm"])

    def test_a_body_line_with_the_banned_command_is_not_denied(self):
        out = self.bash("cat > notes.md <<EOF\nnpm run lint:fix is the one we never run\nEOF")
        self.assertNotEqual(out.get("permissionDecision"), "deny")

    def test_a_banned_command_split_over_lines_is_denied(self):
        out = self.bash("npm run \\\n  lint:fix")
        self.assertEqual(out.get("permissionDecision"), "deny")
        self.assertIn("no-fix", out["permissionDecisionReason"])

    def test_a_banned_command_after_a_heredoc_with_an_apostrophe_is_denied(self):
        out = self.bash("cat > notes.md <<EOF\nit's done\nEOF\nnpm run lint:fix")
        self.assertEqual(out.get("permissionDecision"), "deny")

    def test_writing_a_note_that_mentions_the_rules_folder_is_not_stopped(self):
        out = self.bash("cat > notes.md <<EOF\ndon't edit .still-true/rules by hand\nEOF")
        self.assertNotEqual(out.get("permissionDecision"), "deny")
        out = self.bash("cat > .still-true/rules/x.json <<EOF\n{}\nEOF")
        self.assertEqual(out.get("permissionDecision"), "deny")


if __name__ == "__main__":
    unittest.main()
