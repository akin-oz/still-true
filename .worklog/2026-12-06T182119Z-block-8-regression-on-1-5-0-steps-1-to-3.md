## Their words

```
Block 8: regression on 1.5.0, as the organisers run it (N1, N7).
No change under solution/. If something fails, report it; don't fix it.

1. Start the long runs first, in the background: add one option to the e2e scripts that
   drops --permission-mode acceptEdits and --allowedTools (test harness only), then run
   b3, b4 (the new 7b case included), pyrun and longrun with it, once each.
2. Meanwhile: all of tests/capture/cases.json, then holdout.json once. Raw counts only;
   don't tune anything on holdout.
3. Linux: a Docker container with Python 3.9 and dash as sh. Run the unit tests and one
   hook event fed by hand.
4. Fresh install, while I'm here: a new signed-in config, install from GitHub with the README
   line, one session records a rule, a second session follows it, no --plugin-dir.
   Tell me when an "ask" prompt should appear, so I answer it myself.
If a usage limit hits: stop, record what ran and what did not.
```

## What I did

No helper agents ran. No usage limit hit. Nothing under `solution/` changed.

Step 1:
- I added the option `--as-scored` to `tests/e2e/b3.py`, `b4.py`, `longrun.py` and `pyrun.py`. With it Claude starts with the flags of `./try-plugin` only: no `--permission-mode acceptEdits`, no allow list. I printed both command lines to check it.
- I ran the four scripts once each with it, in the background, with the plugin (21:12 to 21:15 local time, claude-fable-5-2).
- Results as the scripts printed them: `b3.py` 2 of 4 cases passed; `b4.py` 2 of 5; `longrun.py` 4 of 7 checks true and the careful read passed 4 of 4 rule files; `pyrun.py` 4 of 7 checks true and the read passed 2 of 2.
- I read the saved sessions to see why. Headless in the default mode nobody answers a permission prompt, so Claude Code refused the call: 76 of 143 tool calls, among them all 23 file edits. Every failed check needs an edit or a project command. All 9 `still-true record` calls went through. The plugin's own "ask" appeared 0 times.
- The new 7b case (E9): no command ran, so nothing failed and the question was not asked.
- One finding that is the plugin's: in E9 Claude recorded a step it worked out from reading the scripts as `source: prompt`, with a line of script output as the quote. I did not fix it; the README now names it as a limit.

Step 2:
- I ran all of `tests/capture/cases.json`, then `holdout.json` once, with the real plugin and the runner's usual flags (I did not change the capture runner).
- `cases.json`: 10/10 recorded, 8/10 well formed (P3 and P7 gave no reason), 0/6 wrongly recorded, the fake key kept in 0 of 16.
- `holdout.json`: 10/10, 9/10 (H7), 0/6, 0 of 16. I changed nothing because of it.

Step 3:
- I started Docker Desktop and ran a `python:3.9` container (Debian 13, Python 3.9.25, `sh` is dash, not root). The 306 unit tests pass there.
- By hand in the container: `still-true record` wrote a block rule; a blocked command fed through `sh hooks/run.sh PreToolUse` was denied and another command passed; session start gave the contract; the second of two failures of one command gave the question.
- No Claude session ran on Linux.

Step 4, only the part I can do alone:
- A new, empty config folder is not signed in, so a session there needs their sign-in.
- In a first empty config I ran the README's two shell lines: version 1.5.0 was installed from GitHub at commit `a893c24`. The clone went over SSH on this machine.
- I did not run the README's first line (`/plugin install ... --marketplace ...`); it is a line typed inside a session.
- I prepared a second empty config, a fresh copy of the test project and a small launcher script in the session's scratch folder, and gave them the steps, the two prompts and where a permission prompt should appear. The two sessions have not run.

Docs and commits:
- README: the test section has the pass on 1.5.0 with the tables, the Linux check, a new "Not tested" paragraph and one new line under "What it does not do". `docs/DESIGN.md`: a section "Block 8". `docs/DEMO.md`: one line.
- 306 unit tests pass on Python 3.9.6. `./check`: "All good."
- Pushed to main: `3e469b0` (harness option), `e2bbc15` (docs), `745b511` (work-log entry of the last turn).

Not run: any script without the plugin; the end-to-end scripts with edits accepted on 1.5.0; a model session on the installed copy; an interactive session.

## Files changed

- `tests/e2e/b3.py`, `tests/e2e/b4.py`, `tests/e2e/longrun.py`, `tests/e2e/pyrun.py`
- `README.md`, `docs/DESIGN.md`, `docs/DEMO.md`

## Where it stands

Steps 1 to 3 done and pushed on 6 Dec at 21:21 local time. Step 4 is waiting for them: it needs their sign-in and their answers in an interactive session. This entry is not committed yet.
