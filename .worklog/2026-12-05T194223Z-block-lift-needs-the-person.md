## Their words

```
yes
```

This answered my question whether the plugin should stop approving `retire` and `--replaces` by itself when the rule is a block.

I then asked one follow-up question in a dialog, because I had found that a strict version would stop a headless run from dropping a block even when the person asks for it. Of three options they picked:

```
Only when I named it (Recommended)
```

## What I did

No helper agents ran.

- I wrote the tests first: a new file `tests/test_lift.py` with 14 tests, and I changed one test in `tests/test_tamper.py` that expected the old behaviour. 10 checks failed before the change, as expected.
- I built it: on each message of the person the hook keeps the IDs of the block rules that message names (the command, a script name that is no ordinary word, or the rule ID). A retire or replace of a block rule that was not named gets the decision "ask" with the reason. A replacement that still blocks the same command is approved as before. The block message now says only the person can lift it.
- I read the saved hooks docs page to confirm what "ask" does: the person sees the permission prompt with the reason, and a headless run refuses.
- 134 unit tests pass. `./check`: no FAIL, 1 WARN (one work-log entry not committed).
- I ran two headless sessions with the plugin folder flag, once each, on small throwaway projects in my scratch folder. Named: the rule was retired with no prompt. Not named: the retire was refused, the rule stayed, the fixer did not run.
- I did not rerun the capture cases: the capture wording and the record command itself did not change. I did not open the held-out set.
- I updated `README.md` and `docs/DESIGN.md`, with the limits (naming is matched as text, not understood).
- I set the plugin version to 1.1.0.
- I did not commit or push.

## Files changed

- `solution/hooks/hook.py`
- `solution/lib/st/guard.py`
- `solution/lib/st/scope.py`
- `solution/.claude-plugin/plugin.json`
- `tests/test_lift.py` (new)
- `tests/test_tamper.py`
- `README.md`
- `docs/DESIGN.md`

## Where it stands

Done and tested, not committed. Waiting for them to ask for a commit and push. Still open for them: the other four review decisions, the throwaway config folder that is still signed in, the demo video and the submission.
