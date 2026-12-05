# still-true: design and roadmap (5 Dec)

Merged from a four-agent brainstorm (platform, agentic engineering, reliability, TPM) and the
developer's answers. Where this differs from `PLAN.md`, this file wins. Nothing here is built or
tested yet.

## Decided by the developer
- About 15 hours until Tuesday. Score first; kit proposal and process showcase after the hackathon.
- All six jobs thin first, then deepen.
- Committed, reviewable rule files; no kept prompt log. Native `.claude/rules/` only if a probe passes.
- The plugin may auto-approve its own record command, and may replace outdated CLAUDE.md lines,
  visibly, keeping the old text.
- Capture by the session's agent. A separate model call only if it misses 3 of 10 (2 h cap, disclosed).
- Demo on `furlong`.
- The auto-approved record command may also edit CLAUDE.md (old text kept, change reported, in the README).
- A command rule from a correction is blocked every time while live; the person can lift it.

## Probe results (5 Dec, headless, claude-opus-5-5, one run each)
- Hook `allow` ran the record command in `default` mode with no prompt.
- Writing `.claude/rules/` was denied in `acceptEdits` (Write and Bash). No native rule mirror.

## Capture test results (5 Dec, `tests/capture/`, claude-opus-5-5, one run per case, no Stop nudge)
- Captured 10/10 and well formed 8/10 by the script, after one fix and a rerun of P6 (first run 9/10:
  the approval pattern rejected an unquoted rule ID). The two "not well formed" (P3, P7) had no reason
  in the remark and recorded `not given`.
- False captures 0/6. Canary secret kept nowhere (the agent made no record call for it).
- Gate passed: **no separate model call.** The Stop nudge is not needed on this evidence.
- Not tested: other models, repeats, reworded remarks, long sessions, the secret filter (the stand-in
  has none).
- For the product: accept unquoted rule IDs; tell the agent to run `record` as its own command (it
  twice chained another command, which is correctly not approved).

## B2 built (5 Dec 12:20)
`record`, the secret guard, auto-approval, the capture contract and per-prompt line; 23 unit tests
pass on `/usr/bin/python3` 3.9.6 (`/usr/bin/python3 -m unittest discover -s tests`).
- Full 16 cases on the real plugin, before the last fixes: captured 9/10, false 0/6, canary nowhere.
  The miss (P7, replacing a CLAUDE.md line) passed 3/3 after the fixes. The full set was not rerun.
- Real runs showed Claude writes safe values unquoted and may prefix `cd <project> &&`; both are
  now approved, and nothing else.
- For B4: no `merged` check yet, so "until the branch is merged" is kept only as text.
- For B3: restrictions that allow "when I ask" are recorded without `--not` (told, not blocked).

## Held-out capture run (5 Dec, `tests/capture/holdout.json`, claude-opus-5-5, one run each)
Pass marks set before the run. Captured 10/10 (well formed 9/10), false captures 0/6, canary kept
nowhere, the retired CLAUDE.md line kept. The remarks were written by the main session, which knows
the capture wording.

## B2 review fixes (5 Dec)
All ten findings have tests (`tests/test_review.py`); 38 tests pass on 3.9.6. After the fixes the 16
cases in `cases.json` gave: captured 10/10, well formed 7/10, false 0/6, canary nowhere.
- `.env`: secret-named keys are always refused; other values are allowed only if a committed file
  already holds them. Stricter than the review proposed.
- A rule that quotes a long hex string, such as a commit ID, is now refused.
- Known limits: a short unlabelled secret outside `.env` can pass. The look-alike program check
  covers the project root, `bin/` and `node_modules/.bin` only; the attack was never reproduced.
- The held-out run was made before these fixes.

## B3 built (5 Dec 13:07)
- Session start gives only unscoped rules plus a count of the rest. A path rule arrives with the
  first Read of a matching file; the first Edit or Write of such a file without a Read is stopped
  once with the rule. A word rule arrives with a matching prompt. Once per agent, again after
  compaction; subagents get unscoped rules at start. State holds rule IDs only.
- `record --new` refuses when related rules exist (same path or command, or similar words) and lists
  them; `--separate` overrides. `still-true list` is auto-approved.
- 51 unit tests pass. `tests/e2e/b3.py` on furlong, claude-opus-5-5: E1 teach then probe, E2 quiet
  elsewhere, E3 path rule on first edit, E4 replace not add: each 3/3 with the plugin. Without
  the plugin E1 0/1 and E3 0/1. Capture cases rerun after the wording change: 10/10, well formed
  8/10, false 0/6, canary nowhere.

## B4 built (5 Dec 13:18)
- State is computed at every delivery from `check` and `until` (script, path, absent, contains, tag,
  date). A blocked `npm run X` also needs script X. Live and unknown rules apply; stale and ended
  ones are left out and named at session start.
- A command rule is denied every time, in subagents and plan mode too, with the reason and the
  replacement. Matching is per segment and token: env prefixes, `sh -c`, `git -C`, `pnpm/yarn run`
  are unwrapped; `grep`, `echo` and commit messages that mention the command pass.
- A Bash failure followed by a success of the same program asks once to record with
  `--source failure`. Only program names are stored, never arguments.
- 68 unit tests pass. `tests/e2e/b4.py` on furlong copies (node scripts added in the copy only,
  `npm run` and `node` allowed for the test), claude-opus-5-5:
  E5 block after a correction: with plugin 3/3 (hook denied once; twice Claude read
  `still-true list` and did not try), without 0/2 (fixer ran). E6 ended rule silent: 3/3 with,
  1/1 without (nothing to apply). E7 failure learned and used next session: 3/3 with, 0/2 without.
- Not built: enforcing CLAUDE.md "never run" lines without capture (left for the developer).

## B5 long run (5 Dec 13:39)
`tests/e2e/longrun.py` on a copy of commander.js: 10 sessions in a row, all six jobs, then a fresh
`claude -p` reads `.still-true/` and CLAUDE.md for why, source and where (the careful read).
Pass marks are in the script's PASS table, written before the first run.
- With plugin, 3 runs: all 8 checks passed each time. Careful read: run 1 four of five rule files
  complete (the failure-learned rule lacked why, source and scope); after the fixes below, runs 2
  and 3 every rule file complete (5/5, 6/6). Its only remaining fault is the project's own CLAUDE.md
  line "Keep commits small.".
- Without plugin, 1 run: failed S4 (CLAUDE.md line), S7 (frozen export renamed), S10 (setup step).
  S5 (fixer not tried by either side) and S6 (docs updated by both) do not separate the two.
- Changes from it: every rule has an `applies` field in plain words; a CLAUDE.md line written by
  `record` carries its reason and rule ID; `--runs CMD` scopes a rule to a command, shown once just
  before it first runs; failure wording asks for the error as why and quote; `cd <project>; record`
  is approved only when the shell is already inside the project (seen in a capture run).
- After these changes: 77 unit tests pass; capture cases 10/10, well formed 8/10, false 0/6,
  canary nowhere (one rerun before the `;` fix gave 9/10, P2 missed by that). E7 3/3.

## B6 README (5 Dec)
- README replaces the brief: install, six jobs, what is written where, permissions, secrets, no
  network or model call, test results, limits. `./check` has no FAIL.
- From the long run: a rule learned from Claude's own failure had become a block. `--not` with
  `--source failure` is now stored as `--runs` (shown once before the command). Only a person's
  correction blocks.
- docs/DEMO.md rewritten to match the plugin as built.

## Architecture
`python3` standard library, tested with `/usr/bin/python3` (3.9.6). No network.

```
solution/hooks/hooks.json   exec form, timeout 10
solution/hooks/hook.py      one dispatcher for all events
solution/bin/still-true     record | list
solution/lib/st/            rules.py state.py match.py guard.py
```

Rule file `.still-true/rules/<id>.json`:
`id, text, why, who, when, session, source (prompt|claude-md|failure), quote (agent-reported),
scope {commands, paths, words}, mode (tell|block), use, check[], until[], replaced[]`

Checks and end conditions: script, path, absent, contains, tag, date; later `merged`, `dep`.
State (live, stale, ended, unknown) is computed every time. Only live rules are delivered or enforced.

| Event | Does |
|---|---|
| SessionStart | Capture contract, unscoped rules, stale or ended notices, dead references in CLAUDE.md |
| SubagentStart | Unscoped rules |
| UserPromptSubmit | One capture line; word-scoped rules; the prompt is not stored |
| PreToolUse | Auto-approve the record command; deny; deliver path rules |
| PostToolUseFailure, PostToolUse | Failure then success: ask the agent to record how the project works |
| Stop | One nudge per prompt when nothing was recorded; honors `stop_hook_active` |

`record` returns overlapping rules and requires new, replaces ID, or duplicate.

## Six jobs
| Job | Path |
|---|---|
| Remember | contract or prompt line, `record`, committed file, delivered next session |
| Stop applying | state recomputed at delivery; stale and ended reported once |
| Only where it belongs | command, path or word scope |
| Learn from failure | failure, success, record with `source: failure` |
| Keep clean | new/replaces/duplicate forced; CLAUDE.md line replaced |
| Block repeats | command rule from a correction is denied with the replacement. CLAUDE.md lines of the form "use X, not Y" and "never run Y" are enforced without capture |

## Safety requirements
- One function guards every write, including retained old text. A suspected secret rejects the whole
  record; input is never echoed. Sources: token patterns, `key=value` forms, long random strings,
  `.env*` values, secret-named environment variables.
- Auto-approve only the exact `still-true record` command with single-quoted values: no newline,
  operator, redirect, substitution, env prefix, background or sandbox override. Never in plan mode.
- Match command tokens per segment, never substrings. `grep "npm test"`, a commit message and
  `npm run test:unit` must pass. Unparsable commands are allowed.
- Hooks fail open. `record` fails closed with an atomic write.
- Known limit for the README: a short unlabelled secret that is in no `.env` can pass.

## Capture test (before the rule format is fixed)
10 remarks buried in real furlong tasks, 6 that must record nothing (one with a canary secret).
Score files only. Pass: captured 8/10, well formed 7/10, false captures at most 1/6, leaks 0.
At 7 or 8, run the positives twice more and judge on 21/30.
The 16 prompts are in the agentic-engineering report; save them to `tests/capture/` in block B1.

## Roadmap
| Block | When (Türkiye), hours | Done when |
|---|---|---|
| B1 Capture test, write probes | Sat 12:00–13:00, 1.0 | Miss count and write results noted |
| B2 Rule format, `record`, secret guard | Sat 13:00–13:30, Sun 13:00–14:15, 1.75 | Rule written without a prompt; planted secret nowhere |
| B3 Remember, scope, clean | Sun 14:15–17:00, 2.75 | Teach then probe works; unrelated path silent |
| B4 Stale/end, block, failure | Mon 10:00–13:00, 3.0 | One end-to-end pass per job |
| B5 Deepen on commander.js, long run | Mon 13:00–15:00, 2.0 | Six results; feature freeze at 15:00 |
| B6 README, demo prep | Mon evening, 1.0 | `./check` has no FAIL |
| B7 Video | Tue 12:00–13:00, 1.0 | Link plays signed out, 3 min or less |
| B8 Submit | Tue 13:00–14:00, 1.0 | Entry visible in the app |
| Buffer | Tue 10:00–11:00, 14:00–14:30, 1.5 | |

Cut first: extensions and showcase; CI, selftest verb, stats, audit agents, status and decision
logs; native rule mirror; `merged` and `dep`; compaction and subagent extras; dead-reference scan.
Never cut: six thin jobs, secret safety, tests for deny and record, install, README, video, work log.
