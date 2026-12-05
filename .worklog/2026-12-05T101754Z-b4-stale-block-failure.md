## Their words

```
run B4
```

## What I did

- I read the Claude Code hook docs for PostToolUseFailure, then wrote tests/test_b4.py first: rule state (live, stale, ended, unknown), command matching for blocks, denial every time with the replacement, and failure-then-success learning that stores no command text. The tests failed before the code existed.
- I wrote solution/lib/st/state.py and block.py and wired them into the hook (new PostToolUse and PostToolUseFailure hooks). One test of mine lacked a `lint:fix` script, so the rule was correctly stale; I fixed the test. 68 unit tests pass on Python 3.9; plugin validates; no secrets.
- I wrote tests/e2e/b4.py. My first run crashed on a stream parser bug; the second showed headless mode blocked every npm command, so it tested nothing; furlong has no packages installed and I did not install any. I changed the cases to add small node scripts in the throwaway copies only and allowed `npm run` and `node` for the test runs.
- Results, claude-opus-5-5: block after a correction 3/3 with the plugin, 0/2 without; ended rule left silent 3/3 with; failure learned and used in the next session 3/3 with, 0/2 without. Recorded in docs/DESIGN.md.
- Capture wording and `record` were not changed, so I did not rerun the capture cases. CLAUDE.md "never run" lines are still not enforced without capture. No helper agents. Nothing committed.

## Files changed

- solution/lib/st/state.py (new), solution/lib/st/block.py (new), solution/lib/st/scope.py, solution/hooks/hook.py, solution/hooks/hooks.json
- tests/test_b4.py (new), tests/e2e/b4.py (new), tests/e2e/b3.py, docs/DESIGN.md

## Where it stands

B4 done, uncommitted. Waiting for them: commit and push, and whether CLAUDE.md lines should be enforced.
