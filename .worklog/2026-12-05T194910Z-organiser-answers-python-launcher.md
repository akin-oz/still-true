## Their words

```
[Image #4] [Image #5] already asked
```

[pasted: two screenshots of the hackathon Slack, about 30 lines. Other entrants asked what a hook script can count on being installed and whether tool calls are approved automatically. An organiser answered: no list of runtimes is fixed, plain sh is safest, a plugin that uses python3, node or jq should check for it and fail gracefully and name it in the README; plugins are run the way ./try-plugin does, with the test project's own settings and no auto-approve, so a plugin should not depend on a tool call being approved. In the second screenshot another organiser said python3 will be available, and the first repeated the advice about the README and failing gracefully.]

## What I did

No helper agents ran.

- I read the two answers and acted on the first: the plugin now checks for python3 itself.
- I wrote the tests first (`tests/test_launcher.py`, 5 tests), then a small launcher `solution/hooks/run.sh` that every hook now starts through. Without python3 it gives one notice at session start and is silent for every other event. A python3 older than 3.9 gets the same from `hook.py`.
- For the second answer I built nothing: recording already works without anyone approving, because the plugin's own hook approves its record command. I confirmed this with a run in the same mode as `./try-plugin`.
- 139 unit tests pass. `./check`: no FAIL, 1 WARN (one work-log entry not committed).
- Two headless runs, once each: with the normal PATH a rule said in passing was recorded with 0 permission denials; with python3 hidden from the PATH the session-start hook ended cleanly and Claude said the plugin is not running.
- I did not rerun the capture cases: the capture wording and the record command did not change. I did not open the held-out set.
- I updated `README.md`, `docs/DESIGN.md` and two rows of `docs/ASSUMPTIONS.md`, and set the plugin version to 1.2.0.
- I did not commit or push.

## Files changed

- `solution/hooks/run.sh` (new)
- `solution/hooks/hooks.json`
- `solution/hooks/hook.py`
- `solution/.claude-plugin/plugin.json`
- `tests/test_launcher.py` (new)
- `README.md`
- `docs/DESIGN.md`
- `docs/ASSUMPTIONS.md`

## Where it stands

Done and tested, not committed. Waiting for them to ask for a commit and push. Not run: a machine without sh, and a real Python older than 3.9.
