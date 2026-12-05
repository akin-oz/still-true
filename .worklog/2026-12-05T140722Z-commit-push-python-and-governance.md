## Their words

```
commit and push
```

## What I did

- The extra harrier run with the plugin had finished. Its script printed 7 of 8: "S7 learned step used" was False. I read the saved session: Claude's first `just smoke` was stopped once with the learned rule, then it ran `just smoke-prepare && just smoke` as one command. The fault was in my checker, which compared command positions, not positions in the text. I fixed the checker and recomputed it on the three saved runs: this run True, the first run with the plugin still True, the run without the plugin still False. I wrote both the printed 7 of 8 and the correction into docs/DESIGN.md and README.md.
- In that run the ADR rule reached Claude on a shell read of the file and it declined the edit; after the tag a shell write to the file went through.
- I ran the unit tests (95 pass) and `./check` (no FAIL, one WARN about uncommitted work-log entries).
- I made five commits on main and pushed them to origin: compiled files untracked; code and tests; docs; the agent-team files; work-log entries.
- No helper agents this turn.

## Files changed

- tests/e2e/pyrun.py, docs/DESIGN.md, README.md
- This entry is not in the push.

## Where it stands

Done. Pushed 3e2b1e1..47d03fa to origin/main. The new blocking code (shell commands that name a covered file, Python runners) has unit tests and one live run, but no independent review yet.
