## Their words

```
fix fix
```

## What I did

No helper agents ran. Everything below I did myself.

- I wrote the tests first for both findings: `tests/test_stale_scope.py` and `tests/test_forms.py`, 20 tests. They failed (34 failures counting sub-cases), then passed after the code. 178 unit tests pass.
- Finding 1, a rule goes stale from its own scope: when a rule is recorded, its file patterns are now turned into a check that the place still exists (one place, or "any of these" for several), only when the place exists then and the pattern has a fixed start. A rule about running a script also gets the script check. My first edit script stopped on a wrong anchor after changing nothing; I read the code and reran it.
- Finding 2, a block reaches Claude before the deny: session start and subagent start now carry one line per blocked command. The matcher now reads commands behind `timeout`, after shell words such as `then` and `do`, and the short script form (`pnpm X`, `yarn X`, `bun X`, `npm test`).
- I added one end-to-end case (E8, folder moved) to `tests/e2e/b4.py` and ran it once: pass.
- I set the plugin version to 1.4.0 and froze `solution/`. After the freeze I checked more command forms by hand and found two the matcher does not read (`npm --prefix web run X`, `yarn workspace web X`). I did not fix them; they are named as limits in the README.
- I ran the regression pass once with the plugin: both capture sets, b3, b4, the ten-session run and the Python-project run. Raw results: capture 10/10 recorded, 8/10 well formed, 0/6 false; held-out set 10/10, 9/10, 0/6 (reported only, I changed nothing because of it); b3 4 of 4; b4 4 of 4; ten-session run 7 of 8 checks and 6 of 6 files read; Python run 8 of 8 and 3 of 3.
- The one failed check was a fault in the test script: it counted a grep for the script name as a run of the smoke test. I corrected the scorer in the test code (not in the plugin), re-scored the saved run (8 of 8), checked that earlier saved runs score the same as before, and ran the learned-step case once more with it: pass.
- I updated README (job table, limits, test count, a regression table, "Not tested") and DESIGN.md (a section for the two fixes and the freeze, a section for the regression pass, and the architecture table, which listed a Stop hook and a CLAUDE.md check that were never built).
- I wrote one claim into DESIGN.md that the run had not measured and removed it.
- `./check`: no FAIL, 1 WARN (work-log entries not committed).
- Not run: anything without the plugin, a second model, an interactive session, an install of 1.4.0 from GitHub. I did not commit or push.

## Files changed

- `solution/lib/st/block.py`
- `solution/lib/st/state.py`
- `solution/lib/st/rules.py`
- `solution/hooks/hook.py`
- `solution/.claude-plugin/plugin.json`
- `tests/test_stale_scope.py` (new)
- `tests/test_forms.py` (new)
- `tests/e2e/b4.py`
- `tests/e2e/longrun.py`
- `README.md`
- `docs/DESIGN.md`

## Where it stands

Done and tested, not committed. The plugin code is frozen at version 1.4.0. Waiting for them: a commit request, then their own demo video and the submission form.
