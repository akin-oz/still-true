"""A `never run` line in the project's CLAUDE.md blocks its backticked command, with nothing kept on disk.
Only the root CLAUDE.md and .claude/CLAUDE.md are read. Changing such a line needs the person."""
import unittest

from test_b4 import Base

LINT = "- Never run `npm run lint:fix`, it rewrites generated files."
DIRECT = "Do not run `pytest` directly, use `uv run pytest`."


class NeverRunLines(Base):
    def notes(self, *lines, where="CLAUDE.md"):
        path = self.root / where
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Notes\n\n" + "\n".join(lines) + "\n")
        return path

    def decision(self, command, **extra):
        return self.bash(command, **extra).get("permissionDecision")

    def test_a_never_run_line_blocks_its_command(self):
        self.notes(LINT)
        self.assertEqual(self.decision("npm run lint:fix"), "deny")
        self.assertEqual(self.decision("cd web && npm run lint:fix"), "deny")
        self.assertIsNone(self.decision("npm run lint"))

    def test_do_not_run_blocks_and_the_named_replacement_runs(self):
        self.notes(DIRECT)
        self.assertEqual(self.decision("pytest -q"), "deny")
        self.assertIsNone(self.decision("uv run pytest"))
        self.assertIsNone(self.decision("uv run pytest -q tests/unit"))

    def test_the_same_line_in_dot_claude_blocks_too(self):
        self.notes(DIRECT, where=".claude/CLAUDE.md")
        self.assertEqual(self.decision("pytest -q"), "deny")
        self.assertIsNone(self.decision("uv run pytest"))

    def test_other_spellings_of_the_phrase(self):
        for line in ("Don't run `npm run lint:fix`.", "* NEVER RUN `npm run lint:fix` here",
                     "1. Do not run `npm run lint:fix`", "  - never run `npm run lint:fix`"):
            with self.subTest(line):
                self.notes(line)
                self.assertEqual(self.decision("npm run lint:fix"), "deny")

    def test_lines_that_must_not_block(self):
        for line, command in (
                ("Never run `npm run fix` without asking first.", "npm run fix"),
                ("Never run `npm run fix` unless I say so.", "npm run fix"),
                ("Do not run `npm run deploy` before the tests pass.", "npm run deploy"),
                ("```\nNever run `npm run fix`\n```", "npm run fix"),
                ("We never ran `npm test` on CI.", "npm test"),
                ("Never commit `.env`.", "git commit -m x"),
                ("Never commit `.env`.", ".env"),
                ("Never run the fixer.", "npm run fix"),
                ("## Never run `npm run fix`", "npm run fix"),
                ("> Never run `npm run fix`", "npm run fix"),
                ("Never run `npm run fix`. Reason: slow. (still-true rule no-fix, Test Person, 2026-12-05)",
                 "npm run fix"),
                ("<!-- still-true replaced: - Never run `npm run fix`. -->", "npm run fix")):
            with self.subTest(line):
                self.notes(line)
                self.assertIsNone(self.decision(command))

    def test_commands_that_only_mention_the_blocked_one_pass(self):
        self.notes(LINT)
        for command in ("grep -rn 'npm run lint:fix' .", "echo npm run lint:fix",
                        "git commit -m 'stop using npm run lint:fix'", "cat CLAUDE.md"):
            with self.subTest(command):
                self.assertIsNone(self.decision(command))

    def test_only_the_two_project_files_are_read(self):
        self.notes(LINT, where="src/CLAUDE.md")
        self.notes(LINT, where="docs/notes.md")
        self.assertIsNone(self.decision("npm run lint:fix"))

    def test_the_deny_quotes_the_line_with_file_and_line_number(self):
        self.notes("Keep commits small.", DIRECT)
        reason = self.bash("pytest -q")["permissionDecisionReason"]
        self.assertIn(DIRECT, reason)
        self.assertIn("CLAUDE.md", reason)
        self.assertIn("line 4", reason)
        self.assertIn("uv run pytest", reason)
        self.assertIn("Only the person can change", reason)
        self.notes(LINT, where=".claude/CLAUDE.md")
        self.assertIn(".claude/CLAUDE.md", self.bash("npm run lint:fix")["permissionDecisionReason"])

    def test_nothing_is_written_to_disk(self):
        self.notes(LINT)
        self.assertEqual(self.decision("npm run lint:fix"), "deny")
        self.assertFalse((self.root / ".still-true").exists())
        self.assertEqual([p for p in self.data.rglob("*") if p.is_file()], [])


class ChangingSuchALine(Base):
    """Removing or weakening the line is lifting a block: by itself only when the person named the command."""

    def setUp(self):
        super().setUp()
        self.file = self.root / "CLAUDE.md"
        self.file.write_text("# Notes\n\nKeep commits small.\n%s\n" % LINT)

    def edit(self, old, new, path=None, **extra):
        return self.send("PreToolUse", tool_name="Edit", **extra, tool_input={
            "file_path": str(path or self.file), "old_string": old, "new_string": new}).get("permissionDecision")

    def write(self, content, path=None):
        return self.send("PreToolUse", tool_name="Write", tool_input={
            "file_path": str(path or self.file), "content": content}).get("permissionDecision")

    def says(self, prompt):
        return self.send("UserPromptSubmit", prompt=prompt)

    def test_removing_the_line_asks_the_person(self):
        out = self.send("PreToolUse", tool_name="Edit", tool_input={
            "file_path": str(self.file), "old_string": LINT + "\n", "new_string": ""})
        self.assertEqual(out.get("permissionDecision"), "ask")
        self.assertIn("npm run lint:fix", out["permissionDecisionReason"])

    def test_weakening_the_line_asks_the_person(self):
        self.assertEqual(self.edit("generated files.", "generated files, unless I ask."), "ask")
        self.assertEqual(self.edit("`npm run lint:fix`", "`npm run lint:fix-all`"), "ask")
        self.assertEqual(self.edit("- Never run", "- Try not to run"), "ask")

    def test_other_edits_of_the_file_pass(self):
        self.assertIsNone(self.edit("Keep commits small.", "Keep commits small and focused."))
        self.assertIsNone(self.edit("generated files.", "generated files and is slow."))
        self.assertIsNone(self.write(self.file.read_text() + "\nUse tabs.\n"))

    def test_writing_the_file_without_the_line_asks(self):
        self.assertEqual(self.write("# Notes\n\nKeep commits small.\n"), "ask")

    def test_goes_through_when_the_person_named_the_command(self):
        self.says("npm run lint:fix is fine again, take that line out of CLAUDE.md")
        self.assertIsNone(self.edit(LINT + "\n", ""))
        self.assertIsNone(self.write("# Notes\n"))
        self.assertIsNone(self.bash("sed -i '' '/lint:fix/d' CLAUDE.md").get("permissionDecision"))

    def test_naming_lasts_for_that_turn_only(self):
        self.says("npm run lint:fix is fine again")
        self.says("Now tidy the README.")
        self.assertEqual(self.edit(LINT + "\n", ""), "ask")

    def test_shell_changes_to_the_file_ask_and_reads_pass(self):
        for command in ("sed -i '' '/lint:fix/d' CLAUDE.md", "echo '# Notes' > CLAUDE.md", "rm CLAUDE.md",
                        "git checkout HEAD -- CLAUDE.md"):
            with self.subTest(command):
                self.assertEqual(self.bash(command).get("permissionDecision"), "ask", command)
        for command in ("cat CLAUDE.md", "grep -n run CLAUDE.md", "git diff CLAUDE.md", "git add CLAUDE.md"):
            with self.subTest(command):
                self.assertIsNone(self.bash(command).get("permissionDecision"), command)

    def test_the_file_in_dot_claude_is_covered_too(self):
        other = self.root / ".claude" / "CLAUDE.md"
        other.parent.mkdir()
        other.write_text(DIRECT + "\n")
        self.assertEqual(self.edit(DIRECT + "\n", "", path=other), "ask")

    def test_a_file_without_such_a_line_is_left_alone(self):
        self.file.write_text("# Notes\n\nKeep commits small.\n")
        self.assertIsNone(self.edit("Keep commits small.", "Keep commits tiny."))
        self.assertIsNone(self.write("# New notes\n"))
        self.assertIsNone(self.bash("echo '- Use tabs.' >> CLAUDE.md").get("permissionDecision"))

    def test_the_record_command_cannot_take_the_line_out_by_itself(self):
        base = "still-true record --rule 'Run the fixer only on request' --why 'said so' --quote 'ok' --new"
        line = " --retire-line '%s'" % LINT
        self.assertEqual(self.bash(base + line).get("permissionDecision"), "ask")
        kept = base + " --not 'npm run lint:fix' --use 'npm run lint'" + line
        self.assertEqual(self.bash(kept).get("permissionDecision"), "allow")
        self.says("you may run npm run lint:fix again")
        self.assertEqual(self.bash(base + line).get("permissionDecision"), "allow")


if __name__ == "__main__":
    unittest.main()
