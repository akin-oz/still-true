## Their words

```
Block 6: N14 from docs/NEXT-WEEK.md. Only if Blocks 1–5 are committed.
Same work method as Block 1 (tests first, one commit per item when green, no version bump,
no capture/e2e, stop-time rule, report and push).

`record --replaces <id>` must keep from the old rule every field it is not given:
paths, words, runs, use, check, until. A field given on the new record wins.
Tests first. This changes `record`, so the capture cases run again in Block 8.
```

## What I did

No helper agents ran. They gave no stop time for this block.

- I checked their condition first: `git status` showed only the last work-log entry as not committed, and `origin/main` held the commits of Blocks 1 to 5. So I went on.
- Tests first in a new file, `tests/test_replace_keeps.py`: 14 cases failed before the code changed.
- `solution/lib/st/rules.py`: a rule that replaces another takes over paths, words, runs, use, check and until when the new record does not give them. A given field wins. An empty value clears a field; for `--check` and `--until` only with `--replaces`. `record` prints one line with what it kept.
- A check that `record` had worked out from the old rule's folder or script is dropped when the new rule no longer has that folder or script, and worked out again. Without this, a stale rule given its new folder would stay stale. `solution/lib/st/state.py` got two small helpers for it.
- What is kept goes through the secret check again; a refusal names the old rule, not the value. I first passed the kept values to the check as JSON text and changed that to the plain texts they were given in.
- I added one more test after the first green run (a field of the wrong shape in the old file is not kept); it failed, then I added the shape check.
- By their list, the blocked command (`--not`) is not kept. I wrote a test that pins this and told them what follows from it.
- I did not change the contract text Claude gets.
- I ran the two `record` commands by hand in a scratch project to see the new line.
- `README.md` and `docs/DESIGN.md` updated. All unit tests: 287 pass (275 before).
- Commits pushed to main: `f514d1e` (N14) and `bffedbe` (work-log entry of the last turn). `./check`: "All good."
- Not run: capture, end-to-end, any Claude session. No version bump.

## Files changed

- `solution/lib/st/rules.py`, `solution/lib/st/state.py`, `tests/test_replace_keeps.py` (new), `README.md`, `docs/DESIGN.md`

## Where it stands

Block 6 (N14) done and pushed at 18:55 local time on 6 Dec. This entry is not committed yet. Waiting for them: the next block (N11 docs pass, then version 1.5.0 and the freeze, by their order).
