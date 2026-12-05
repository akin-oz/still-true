## Their words

```
run B3
```

## What I did

- Tests first: tests/test_scope.py for path matching, delivery once per agent and after compaction, quiet elsewhere, word rules, subagents, state holding IDs only, and related-rule refusal when recording.
- Then the code: solution/lib/st/scope.py, delivery in the hook (session start shows only unscoped rules; the first read of a matching file brings the rule; the first edit without a read is stopped once with the rule), related-rule check in `record` with `--separate`, `still-true list` auto-approved. One test of mine had a wrong expected ID; I fixed the test. 51 unit tests pass on Python 3.9.
- I wrote tests/e2e/b3.py and ran four end-to-end cases headless on copies of the demo project: with the plugin each passed 3 of 3; without it the teach-then-probe and path-rule cases failed (1 run each).
- I reran the 16 capture cases after changing the wording: 10 of 10 captured, 0 of 6 wrong captures, no secret kept.
- Recorded results in docs/DESIGN.md. No helper agents. Nothing committed.

## Files changed

- solution/lib/st/scope.py (new), solution/hooks/hook.py, solution/hooks/hooks.json, solution/lib/st/rules.py, solution/lib/st/guard.py, solution/bin/still-true
- tests/test_scope.py (new), tests/e2e/b3.py (new), tests/test_hook.py, docs/DESIGN.md

## Where it stands

B3 done, uncommitted. Waiting for them: commit and push, then B4.
