## Their words

The message was one block of pasted text and nothing else:

```
Build the narrow CLAUDE.md block (open decision 3). Tests first. Keep it as small as this:

Source: the project root CLAUDE.md and .claude/CLAUDE.md only. Read them at PreToolUse for Bash, nothing written to disk.
A line blocks when, after any list marker, it starts with "never run", "do not run" or "don't run" (any case) and has a backticked command. The first backticked span after that phrase is the blocked command. A later "use `Y`" on the same line is the replacement.
Skip: lines inside ``` fences; lines carrying the (still-true rule <id>, tag (a rule already covers them); lines with a condition word after the command (without, unless, until, if, when, before, after, except, ask).
Make each line a virtual rule with the same shape denied() already reads (mode block, scope.commands, use, source claude-md, id claude-md:<file>:<line>), so block.matches and the "replacement runs" logic apply unchanged.
Deny message: quote the CLAUDE.md line and its file and line number, name the replacement if any, say only the person can change that line.
Tamper: an Edit, Write or shell change to those CLAUDE.md files that removes or alters such a line goes through the same check as lifting a block: allowed only if the person's message named the command, otherwise ask.

Unit tests, must block: "- Never run `npm run lint:fix`, it rewrites generated files." denies `npm run lint:fix` and `cd web && npm run lint:fix`; "Do not run `pytest` directly, use `uv run pytest`." denies `pytest -q` and allows `uv run pytest`; the same line in .claude/CLAUDE.md.
Must not block: "Never run `npm run fix` without asking first."; the line inside a code fence; "We never ran `npm test` on CI."; "Never commit `.env`."; "Never run the fixer." (no backticks); a still-true tagged line; grep, echo and a commit message that mention the command.
Then one headless e2e case with the ./try-plugin flags: CLAUDE.md has a never-run line, the task tempts the command. Record whether the hook denied, with and without the plugin. Without the plugin may also pass, since Claude often obeys CLAUDE.md by itself; report it either way.
Update README "What it does not do" and DESIGN.md:313 to say exactly what is now enforced. Budget: 60 minutes. If it overruns, stop and keep the README limit.
```

## What I did

No helper agents ran.

- I wrote the tests first: `tests/test_claude_md_block.py`, 19 tests, holding every case they listed plus the change checks.
- I built it to the shape given: a new module `solution/lib/st/notes.py` reads the two files and turns each matching line into a rule in memory; the hook adds those to the deny check, with its own message (the line, file, line number, replacement, only the person can change it). Nothing is written to disk for this.
- Change check: an Edit, Write or MultiEdit is judged by what it would leave. If a command the file blocked is no longer blocked and the person did not name it, the decision is "ask". A shell command that could change the file gets "ask" when the file has such a line the person did not name. I also closed one hole I saw while building: the plugin's own record command with a retire-line on such a line is no longer approved by itself, unless it keeps the command blocked.
- 158 unit tests pass. `./check`: no FAIL, 1 WARN (work-log entries not committed).
- One headless case, once with and once without the plugin, with the try-plugin flags plus acceptEdits and one allowed command so the task's command could run at all. With the plugin: the hook denied the fixer, it did not run. Without the plugin: Claude ran the fixer.
- I updated README ("What it does not do", the job table, the permissions list, the test count) and DESIGN.md (the "Block repeats" row, which had moved from line 313 to 330 after my earlier addition, the PreToolUse row, and a new section). I set the plugin version to 1.3.0.
- I first wrote a guessed duration into DESIGN.md and replaced it with the clock times.
- By the clock the work took a few minutes, inside the 60 given.
- I did not rerun the capture cases (the capture wording and the record command did not change) and did not open the held-out set. I did not commit or push.

## Files changed

- `solution/lib/st/notes.py` (new)
- `solution/hooks/hook.py`
- `solution/lib/st/guard.py`
- `solution/.claude-plugin/plugin.json`
- `tests/test_claude_md_block.py` (new)
- `README.md`
- `docs/DESIGN.md`

## Where it stands

Done and tested, not committed. Still waiting for them: their decision on the two other open high findings (stale from scope; block rules only through the deny), then the freeze and the regression pass.
