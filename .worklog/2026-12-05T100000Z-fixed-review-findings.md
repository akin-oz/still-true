## Their words

```
fix them now
```

## What I did

- I fixed all ten review findings in the secret guard, the record command and the approval hook. For plain .env values I chose a stricter rule than the helper proposed: allowed only when a committed file already holds the value; I added a test for that and changed the finding-4 test to match.
- All 38 unit tests pass on Python 3.9. A comment I wrote tripped `./check`'s secret scan; I reworded it and the scan passes.
- I checked that no file path in the demo project is refused, then reran the 16 capture cases: 10 of 10 captured, 7 of 10 well formed (3 recorded the reason as "not given"), 0 of 6 wrong captures, test secret kept nowhere.
- The held-out set was not rerun after the fixes. The look-alike program attack is still unproven. No helper agents. Nothing committed.

## Files changed

- solution/lib/st/guard.py, solution/lib/st/rules.py, solution/hooks/hook.py
- tests/test_review.py, docs/DESIGN.md

## Where it stands

Done, uncommitted. Waiting for them: commit and push, then B3.
