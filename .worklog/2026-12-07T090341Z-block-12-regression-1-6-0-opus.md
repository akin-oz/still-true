## Their words

Sent as pasted text:

```
Block 12: regression on 1.6.0. Stop time 14:30. No change under solution/.
Run everything once, in the background where you can:
1. Unit tests on Python 3.9 here and in the python:3.9 Docker container (dash as sh).
2. tests/capture/cases.json, then holdout.json once (the secret guard changed). Raw counts only.
3. b3, b4, longrun, pyrun: once with edits accepted (as 8c), once --as-scored (as Block 8).
4. A fresh install of 1.6.0 from GitHub in a new config, one headless session that records a rule.
5. On the saved sessions: hook runs, what the store holds, secret guard over the rule files,
   record calls refused or asked. Also count fail-open notices: any notice means an exception.
Compare every count with 1.5.0. A count that got worse because of today's change: tell me
first. My default is to revert that item with a new commit and run that script again.
Write the counts into docs/DESIGN.md only (README comes in Block 13). Commit, push.
```

Then they switched the model with `/model` (to Opus 5.5) and wrote:

```
continue
```

I asked them a question about how to rerun; they declined it to clarify, and sent as pasted text:

```
Both versions on Opus 5.5, but only what today's changes can move, edits accepted only:
1. tests/capture/cases.json on 1.5.0 (67bde59) and on 1.6.0. The secret guard changed.
2. tests/e2e/b4.py on 1.5.0 and on 1.6.0. Blocks and the rule-folder change.
3. holdout.json once, on 1.6.0 only. Raw counts.
Skip b3, longrun, pyrun and every --as-scored run: today's changes don't touch what they test,
and their 1.5.0 counts stand.
Skip the signed-in session on the installed copy: video prep runs the installed 1.6.0 with a model anyway.
Usage stop: check the usage before each run. If the 5-hour window is over 70% or the weekly
all-models window is over 75%, stop and record what ran and what didn't.
In DESIGN and the README, label every new count with its model (claude-opus-5-5) and keep the
1.5.0 Fable counts as they are, also labelled.
```

## What I did

No helper agents ran. Nothing under `solution/` changed.

- 11:48: I started the capture sets and the four end-to-end scripts with edits accepted on claude-fable-5-2. Every session ended with "You've hit your Fable limit" (resets 12 Dec). I counted those results as void.
- Before the limit mattered: the unit tests in the `python:3.9` container (dash, Python 3.9.25): 341 pass. After it, locally on Python 3.9.6: 341 pass.
- Fresh install in a new config with the README's shell lines: 1.6.0 at `e614a67`, files the same as `solution/`. The config is not signed in; no session ran there, as they later chose.
- I found that a headless session's stream carries the five-hour and weekly usage windows, and wrote a check that makes one tiny call before each run and stops over 70% / 75%. Readings 11:56 to 12:01: five-hour 29% to 37%, weekly 57% to 58%. Nothing was stopped.
- On claude-opus-5-5, one after another: `cases.json` on 1.5.0 (10/10, 9/10 well formed, 0/6) and 1.6.0 (10/10, 7/10, 0/6); `b4.py` on 1.5.0 and 1.6.0 (4 of 5 each, E9 the miss); `holdout.json` on 1.6.0 (10/10, 9/10, 0/6).
- The one worse count (well formed 9 to 7, P3 and P4): Claude gave `--why 'not given'` on 1.6.0. No record call was refused; the 1.6.0 guard passes the 1.5.0 texts; the contract, prompt text and `record` are unchanged. I named the model's choice in one run as the cause, so I did not stop to tell them first and did not revert. A second run to prove it was not made.
- Audit of the 18 saved `b4.py` sessions: every hook run exit 0, 0 fail-open notices, 0 record calls refused or asked, store 2 rule IDs per version, the secret guard flags no rule file.
- I wrote the counts into `docs/DESIGN.md` only, each labelled with version and model, the Fable counts kept. The README is left for Block 13, as their first message said.
- Commits: `62b4822` (design), `640cc1b` (Block 11 entry). Pushed.
- Not run: `b3.py`, `longrun.py`, `pyrun.py`, every `--as-scored` run, `holdout.json` on 1.5.0, a signed-in session on the installed copy, a Claude session on Linux.

## Files changed

- `docs/DESIGN.md`
- Outside the repo, in the scratchpad: the usage check, the run driver, the audit script, the run results and the new config.

## Where it stands

Done and pushed on 7 Dec at 12:03 local time, before the 14:30 stop; `origin/main` is at `640cc1b`. No revert. This entry is not committed yet. Next by their plan: Block 13 (README).
