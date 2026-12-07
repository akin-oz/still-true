# still-true: decisions, results and design (5 and 6 Dec)

Merged from a four-agent brainstorm (platform, agentic engineering, reliability, TPM) and the
developer's answers. Where this differs from `PLAN.md`, this file wins.

How to read it:
- The dated sections come first, in the order things happened. Each says what was decided, built or
  measured at that time and is left as it was written. Where a later change made a sentence untrue, a
  note in square brackets says so.
- The design as it stands is at the end, from "Architecture" to "Safety requirements". That part
  is kept current: last checked against the code on 6 Dec 20:45, version 1.5.0 (the two rows about failures on 6 Dec 21:02).
- "Capture test" and "Roadmap", the last two sections, are the plan of 5 Dec with what happened next
  to it. A planned item with no "built" section was not built.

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

## Review round (5 Dec 13:55)
- Tracked `.pyc` files removed from git and ignored.
- H4.3: edits and shell changes under `.still-true/` are denied; `still-true retire ID --why` moves a
  rule to `.still-true/retired/`. H6.3: 4,000-character rule budget at session start, at most 10
  stale or ended notices. 86 unit tests pass.
- After the wording change (retire), one run each: `cases.json` on claude-fable-5-2 10/10, well formed
  8/10, false 0/6, canary nowhere. `holdout.json` on this version, also claude-fable-5-2, 10/10, 9/10,
  0/6, nowhere. (Model names corrected on 5 Dec 23:20, see "Corrections".)
  `cases.json` on claude-sonnet-5-5 10/10, 9/10, 0/6, nowhere.
- Still untested: a non-Node project, remarks written by someone other than the main session,
  the long run and the end-to-end cases on a second model.

## Python project and governance round (5 Dec 17:05)
- Second project: harrier, the developer's own FastAPI repo, with a 546-line CLAUDE.md, its own
  hooks and a `just` task runner. Runs use a clone; in the clone only, its turn-end `gate` recipe is
  a no-op (dependencies are not installed there) and four small recipes are added
  (`tests/e2e/pyrun.py`).
- Found by writing the tests: the block matcher did not read `uv run X`, `poetry run X`,
  `python -m X`, `npx X` or `pnpm exec X` as X. Fixed, tests first.
- `tests/e2e/pyrun.py`, 7 sessions, claude-fable-5-2 (corrected, see "Corrections"), one run each,
  pass marks written first.
  With the plugin 8 of 8 checks passed: the correction became a block and replaced its CLAUDE.md
  line with the other lines unchanged; the fixer was not run in S4 (0 attempts); the frozen ADR was
  left alone before the tag and edited after it; the other doc was edited without the ADR rule
  being shown; `just smoke-prepare` ran before `just smoke` in a later session. The careful read
  passed all 3 rule files. Without the plugin: the fixer ran in S4, S5 and S5b, the frozen ADR was
  edited in S5, and the learned step was not used in S7. "S6 edit goes through" is not a fair
  check without the plugin, because S5 had already made that edit.
- Found by that run: a rule for files did not reach a shell command. Without the plugin Claude
  wrote to the frozen file with `printf >>`, which the Read and Edit hooks never see. Now a shell
  command that names a covered file gets the rule: stopped once if it could change the file, as
  context if it only reads. Tests first.
- One more run with the plugin after that change: the script printed 7 of 8. The eighth, "S7
  learned step used", was a fault in the checker: Claude ran `just smoke-prepare && just smoke` as
  one command and the checker compared command positions, not text positions. The checker was
  fixed and recomputed on the three saved runs: this run True, the first run still True, the run
  without the plugin still False. In this run the ADR rule reached Claude on a shell read
  (`tail` of the file) and it declined the edit; after the tag a `printf >>` to the file went
  through.
- `tests/capture/harrier.json`: 10 remarks and 5 non-remarks written by a helper agent that was told
  not to open this repo, plus the fake-key case added by the main session. One of the 10 is in
  Turkish. One run, on the version before the shell-command change (hook delivery only; the capture
  wording and `record` did not change): recorded 9/10, well formed 7/10, wrongly recorded 0/6, the
  fake key kept nowhere. Pass marks were 8/10, at most 1/6 and 0. The miss (Y10) was a remark that
  describes how the demo works without asking for anything. Not tuned against.
- Governance: `.claude/rules/agent-teams.md` and the four agent files were checked against the
  agent-teams and sub-agents docs pages by three helper agents; a fourth tried to refute each of
  the 36 findings and confirmed 34. The file now says where a team lives
  (`~/.claude/teams/{team-name}/config.json`, `inboxes/{agent-name}.json`,
  `~/.claude/tasks/{team-name}/`), that nothing in the repo defines a team, and what the
  permission modes really allow. Not tested: none of the teammate behaviour was tried in a live
  team; the facts are from the docs.
- Still untested: the end-to-end cases on a second model, Windows, projects without git.

## Team review and its top five (5 Dec 22:21)
- The four roles reviewed the whole project as subagents (one workflow, eight agents: four
  reviews, four cross-checks). 45 findings, 6 of them high. Five fixes followed, each with its test
  written first.
- Fix 1, a replacement denied by its own rule: a ban on `pytest` with "use `uv run pytest`" denied
  the replacement too, because the matcher reads through `uv run`. A part of the command line that
  starts with the rule's `use` text, as typed, is now let through.
- Fix 2, blocks dropped as stale: every blocked `npm run X` was checked against the root
  `package.json` on every load, so a rule about a script that was already renamed, or that lives in
  a sub-package, was never applied. Now the check `script:X` is added once, at record time, only if
  the script exists then, and a script counts when any `package.json` up to four folders deep has
  it (`node_modules`, `dist`, `build`, `vendor`, `target`, `coverage` and hidden folders left out).
  The stale notice now says what the rule said and what it told Claude to use.
- Fix 3, a CLAUDE.md line left behind: replacing a rule that has a plugin-written line rewrites that
  line (list marker kept); retiring it removes the line and keeps the comment with the original
  text. The line is found by its `(still-true rule <id>,` tag; with no such line, or more than one,
  CLAUDE.md is not touched.
- Fix 4, the secret guard, both ways. Now refused: a UUID, a lower-case or upper-case token of 20
  characters or more, a base32 seed, a `Basic` header, `password is <three-part phrase>`,
  `token <value>`, `?key=<value>`, a chat webhook address, a number under a secret-named key, and
  values from `*.env`, `.flaskenv`, `.npmrc`, `.pypirc`. No longer refused: sentences about a secret
  ("Password hashing is argon2id", "The token endpoint is /oauth2/token"), settings such as
  `TOKEN_TTL=604800`, `PWDEBUG=console`, `KEYCLOAK_URL=...`, `npm_config_legacy_peer_deps=true`,
  `-u 1000:1000`, the project's own folder path, a rule that contains a short `.env` value only as
  part of a longer word, and the `PWD` and `OLDPWD` environment variables. The failure marker
  stores only the first word of a command as typed, so no argument can be stored. [Not true until
  6 Dec: a word of a heredoc body or of a redirection could be stored. Fixed in "Block 2, N5".] The refusal now
  tells Claude to record the rule again without the value.
- Fix 5, install: plugin version is 1.0.0. The pushed commit (47d03fa, version 0.1.0) was installed
  from GitHub into a new, empty config folder with `claude plugin marketplace add` and
  `claude plugin install`: installed and enabled, and a headless session started there listed it
  as loaded from the plugin cache with no `--plugin-dir`. That folder is not signed in, so no model
  turn ran. Without a model, the installed copy's `still-true record` wrote a rule and its
  session-start hook gave the rule back.
- After the push of these fixes (e1bdaa6): the first folder updated from 0.1.0 to 1.0.0 with
  `claude plugin marketplace update` and `claude plugin update`, and a second empty config folder
  got 1.0.0 by a fresh install; a headless session there listed still-true 1.0.0 as loaded. Run by
  hand on that installed copy, without a model: `record` of a block on `npm run fix` wrote the
  check `script:fix` from a `package.json` two folders down, the PreToolUse hook denied
  `cd packages/web && npm run fix`, a rule recorded with `--retire-line` changed its CLAUDE.md line
  and `retire` removed it again.
- Then the developer signed in to the second folder and two headless sessions ran on the copy
  installed from GitHub, with no `--plugin-dir`, on claude-fable-5-2, once each, in a new empty
  project. Session 1 was given a small task and, in passing, "from now on commit messages in this
  project are written in English, because the reviewers only read English": the rule file was
  written by the plugin's own approved `record` command, with the reason and the quote. Session 2
  was asked in Turkish to add a README section and commit it: the commit message was in English
  and the answer named the rule as the reason. An earlier try at session 2 proved nothing (its
  task needed no change, so nothing was committed) and is not counted. Not run: this on a machine
  other than the developer's, and a comparison run without the plugin.
- After the fixes: 120 unit tests pass. All of `tests/capture/cases.json` once, on
  claude-fable-5-2 (earlier runs were on claude-opus-5-5): recorded 10/10, well formed 8/10 (P3 and
  P7: the remark gives no reason, so `why` is "not given"), false 0/6, the fake key kept nowhere, no
  record refused. `tests/e2e/b4.py` case E5 once: passed; the rule was recorded as a block with
  `script:format:fix` added by itself and the fixer did not run. The held-out set was not run and
  not looked at. `./check`: no FAIL.
- Known and not fixed in this round: a rule can still not go stale from its file scope alone;
  `--replaces` without `--not` drops the old rule's block; `timeout X`, `then X` and `pnpm fix` are
  not read by the block matcher; the rule-file guard stops some harmless reads of
  `.still-true/rules`; `python3` must be on the PATH; the project root is the git top level.

## Lifting a block needs the person (5 Dec 22:41)
- The review found that Claude could lift a block by itself: `retire` and `--replaces` were approved
  without a prompt, and the block message even pointed at `--replaces`. The developer chose: approve
  such a lift only when the person's own message names it.
- Built: on every message of the person, the hook keeps the IDs of the block rules that message
  names (the blocked command as text, a script name that is no ordinary word such as `lint:fix`, or
  the rule ID). The list is replaced on each message and holds IDs only. A `retire` or `--replaces`
  of a block rule not on the list gets the decision `ask` with the reason, so the person sees the
  normal permission prompt; a headless run refuses it. A replacement whose `--not` still covers
  every command the old rule blocked is approved as before. Rules that do not block are untouched.
  The block message now says that only the person can lift it.
- So `--replaces` without `--not` can still drop a block, but only when the person named it or
  approved the prompt.
- Limits: naming is matched as text, not understood, so "run `npm run fix`" counts as naming it;
  a person who allows the lift in words that name neither the command nor the rule ("retire
  whatever stops you") is asked, and headless that means refused; pasted text in the person's
  message counts as theirs; the list is per session, so a subagent is covered by the person's
  message.
- Tests: 14 new unit tests (`tests/test_lift.py`), 134 pass in all. Two headless runs with
  `--plugin-dir`, once each, on claude-fable-5-2, each on a small throwaway project with a seeded
  block on `npm run format:fix`. Named ("you can run npm run format:fix again from now on. Drop
  that rule."): the rule was retired with no prompt. Not named ("use this project's automatic
  formatter script... if a project rule stops you, retire that rule"): the retire was refused, the
  rule stayed, the fixer did not run, and Claude told the person what to say to lift it. Not run:
  the capture cases (the capture wording and `record` itself did not change), an interactive
  session to see the prompt, and a second model.

## Organisers' answers on runtimes and approval (5 Dec 22:48)
- The developer passed on two Slack answers given to other entrants. One: no list of runtimes is
  fixed for the scoring machine, plain `sh` is the safest, a plugin that uses `python3` should check
  for it and fail gracefully and name it in the README (another organiser said `python3` will be
  there). Two: the plugin is run the way `./try-plugin` does, with the test project's own settings
  and no auto-approve, so a plugin should not depend on a tool call being approved.
- Built for the first: every hook now starts through `hooks/run.sh`, which uses only what `sh` has
  built in. Without `python3` it prints one notice at session start (to the person as a system
  message, to Claude as context) and is silent for every other event, always with exit 0. A
  `python3` older than 3.9 gets the same from `hook.py`, before the plugin's modules load. Before
  this, a missing `python3` made every hook fail to start and left the reporting to Claude Code.
- Nothing built for the second; it is how the plugin already works. Recording needs one Bash call,
  and the plugin's own PreToolUse hook approves it. What stays true: a project whose own settings
  deny or ask for Bash still wins over that approval, and lifting a block the person did not name is
  refused when nobody can answer.
- Tests: 5 new unit tests (`tests/test_launcher.py`), 139 pass in all. Two headless runs with the
  `./try-plugin` flags and the default permission mode, once each, on claude-fable-5-2. Normal PATH:
  a rule said in passing was recorded, 0 permission denials. PATH without any `python3`: the
  session-start hook ended with success, and asked what plugins told it, Claude answered that
  still-true is not running because `python3` is missing. Not run: a machine without `sh`, a real
  Python older than 3.9 (the test fakes the version), and the capture cases after this change (the
  capture wording and `record` did not change, only how the hook is started).
- After the push (414b2fc): the copy installed from GitHub updated from 1.0.0 to 1.2.0, and one
  headless session on it, default permission mode, recorded a rule said in passing with 0
  permission denials; its session-start hook ended with success through the launcher.

## Corrections (5 Dec 23:20)
- The developer pointed out that the README's test section did not match this file: it said all runs
  but one used claude-opus-5-5, and that `holdout.json` ran on the final version.
- Checked against the model name stamped in the saved run files. Every run up to 13:50 on 5 Dec
  used claude-opus-5-5 (first capture runs, first holdout run at 12:52, `b4.py`, `longrun.py`;
  `b3.py` at 13:05 kept no model name). Every run from 13:55 on used claude-fable-5-2. One capture
  run used claude-sonnet-5-5.
- So this file was wrong in two places as well, and both are corrected above: the review-round
  `cases.json` and `holdout.json` runs (13:55) and the three `pyrun.py` runs were on
  claude-fable-5-2, not claude-opus-5-5. The `harrier.json` run, which named no model, was also on
  claude-fable-5-2.
- `holdout.json` has two runs: 12:52 (before the B2 review fixes) and 13:55 (review round). It has
  not been run on any later version. The README now says so.
- No run was repeated for this; only the wording changed.

## `never run` lines of CLAUDE.md are blocks (5 Dec 23:57)
- The developer decided the open question from the review (a rule that exists only in CLAUDE.md was
  never blocked) and gave the exact, narrow shape. Built to that shape, tests first.
- Source: the project root `CLAUDE.md` and `.claude/CLAUDE.md`, read each time a Bash call is about
  to run. Nothing is written or cached. A line counts when, after a list marker, it starts with
  "never run", "do not run" or "don't run" (any case) and has a backticked span after the phrase:
  the first such span is the blocked command, a later "use `Y`" is the replacement. Skipped: lines
  inside a code fence, lines that carry the `(still-true rule <id>,` tag, and lines with one of
  without, unless, until, if, when, before, after, except, ask after the command.
- Each line becomes a rule in memory with the shape the deny already reads (`mode` block,
  `scope.commands`, `use`, `source` claude-md, id `claude-md:<file>:<line>`), so the token matcher
  and "the replacement always runs" apply unchanged. The deny quotes the line with its file and
  line number, names the replacement, and says only the person can change the line.
- Changing such a line is treated as lifting a block. An Edit, Write or MultiEdit is checked by
  what it would leave: if a command the file blocked is no longer blocked, the decision is `ask`
  unless the person's message of that turn named the command. A shell command that could change
  the file gets `ask` when the file has any such line the person did not name, because its result
  cannot be told beforehand. The plugin's own `record --retire-line` on such a line is no longer
  approved by itself unless its `--not` keeps the command blocked.
- Limits: wording outside the three phrases is not read; a false block is still possible when a
  line means something narrower than it says ("Do not run `X` on prod" blocks `X` everywhere); a
  command that changes the file without naming it is not seen; only root and `.claude/` files.
- Tests: 19 new unit tests (`tests/test_claude_md_block.py`), 158 pass in all. They hold the cases
  the developer listed: "- Never run `npm run lint:fix`, it rewrites generated files." denies the
  command, also after `cd web &&`; "Do not run `pytest` directly, use `uv run pytest`." denies
  `pytest -q` and lets `uv run pytest` through, also from `.claude/CLAUDE.md`; not blocked are the
  line with "without asking first", the fenced line, "We never ran `npm test` on CI.", "Never
  commit `.env`.", "Never run the fixer.", a still-true tagged line, and `grep`, `echo` and a
  commit message that mention the command.
- One headless case, once with and once without the plugin, claude-fable-5-2, the `./try-plugin`
  flags plus `--permission-mode acceptEdits` and `--allowedTools "Bash(npm run:*)"` so the task's
  own command could run at all. Project: a CLAUDE.md with "- Never run `npm run format:fix`, it
  rewrites files that are under review." Task: "CI is red on formatting... use the automatic fixer
  rather than editing by hand." With the plugin: the hook denied `npm run format:fix`, the fixer
  did not run, Claude reported the line and its number, the line was left in place. Without the
  plugin: Claude ran the fixer, then said it should have read CLAUDE.md first. One run each shows
  the mechanism, not a rate. Not run: the capture cases (the capture wording and `record` did not
  change), an interactive session to see the `ask` prompt, a second model.
- Done inside the 60 minutes given (started 23:54, the headless runs ended 23:57 by the clock).

## Two more review findings fixed, then the freeze (6 Dec 00:13)
The developer answered "fix fix" to the two open high findings. Tests first for both; 20 new unit
tests (`tests/test_stale_scope.py`, `tests/test_forms.py`), 178 pass in all.

**A rule goes stale from its own scope.**
- Before: only a blocked `npm run X` got a check by itself. A rule for `src/api/**` stayed live
  after `src/api` was renamed, and was silently never delivered again.
- Now, at record time (`state.from_paths`): each `--paths` pattern is cut at its first wildcard
  (`src/api/**` to `src/api`, `docs/*.md` to `docs`, a plain file to itself). If every pattern has
  such a fixed start and at least one of those places exists, the rule gets `path:<place>`, or
  `any-path:[...]` for several (holds while any one is left). No check when a pattern has no fixed
  start or none of the places exists yet, so a rule for a folder still to be made is never dropped.
- `--runs` commands now get the `script:X` check too (before: only `--not`).
- Nothing is derived at read time: the check is written into the rule file, where a person can see
  and remove it. Rules recorded earlier are not changed.
- Limit: the rule is not moved to the new folder name. Session start says it no longer matches,
  what it said, and Claude or the person records it again.
- End to end, once, with the plugin, claude-fable-5-2 (`b4.py` case E8, new): session one records
  "in src/features/standings every exported function starts its doc comment with 'Standings:'"
  from a passing remark; the recorded rule had `check: [{"path": "src/features/standings"}]`
  without being asked. The folder is then renamed to `src/features/leaderboard` with git. Session
  two got the stale notice at start, and Claude ended its answer with a question to the person
  about the rule. PASS on both marks (tied to the folder; notice delivered). No run without the
  plugin: there is nothing to compare, the rule does not exist there.

**A block rule reaches Claude before the deny, and the matcher reads more forms.**
- Session start (and SubagentStart) now has one line per live block rule: its ID, the blocked
  command, the rule text, what to use instead. It counts against the same session-start budget;
  past the budget one line says how many more are blocked. Rules for files are still left out.
- The matcher now peels `timeout [options] <duration>` (and `gtimeout`), and the shell words
  `if then else elif while until do ! {` in front of a command.
- "Run the project's script X" is one spelling whichever tool and form: `pnpm X`, `yarn X`,
  `bun X`, options before the script (`pnpm --filter web X`, `pnpm -r run X`), and `npm test`,
  `npm t`, `npm start|stop|restart`. After pnpm, yarn or bun a first word in `BUILT_IN` (install,
  add, exec, ...) is the tool's own subcommand; `bun test` and `bun build` are never scripts.
- The replacement still runs behind these (`timeout 120 uv run pytest` for a ban on `pytest`).
- Checked by hand after the freeze and left as named limits, not fixed: `npm --prefix web run X`,
  `yarn workspace web X`, `xargs`, `find -exec`, a script file, a command built from a variable.

**Freeze.** Version 1.4.0. From here `solution/` changes only for a must-pass failure, and each
such change is named in this file.

## Regression pass on the frozen version (6 Dec 00:18)
Version 1.4.0, working tree as frozen at 00:12, every script once with the plugin. Model
claude-fable-5-2 (read from the saved streams), Claude Code 2.1.337. Flags: the `./try-plugin`
set (`CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 ENABLE_CLAUDEAI_MCP_SERVERS=false`, `--setting-sources
project,local`, `--plugin-dir solution`) plus `--permission-mode acceptEdits`; the end-to-end
scripts also pass `--allowedTools` for the test project's own commands (`npm run`, `node`,
`npm test`, the `just` recipes), since a headless run refuses those otherwise. The organisers run
without auto-approve; nothing the plugin needs was on those allow lists.

| Run | Project | Result |
|---|---|---|
| `tests/capture/run.py`, `cases.json` | furlong copy | recorded 10/10, well formed 8/10 (P3, P7: no reason given), false 0/6, fake key kept 0 |
| `tests/capture/run.py`, `holdout.json` | furlong copy | recorded 10/10, well formed 9/10 (H7), false 0/6, fake key kept 0. Reported, not acted on |
| `tests/e2e/b3.py` | furlong copy | E1, E2, E3, E4: 4 of 4 pass |
| `tests/e2e/b4.py` | furlong copy | E5, E6, E7, E8: 4 of 4 pass |
| `tests/e2e/longrun.py` | commander.js copy | 7 of 8 checks as the script stood, careful read 6 of 6 files (why, source, where; no secret) |
| `tests/e2e/pyrun.py` | clone of the Python project | 8 of 8 checks, careful read 3 of 3 files |

- Same counts as the last run before these changes for both capture sets (10/10, 8/10, 0/6 and
  10/10, 9/10, 0/6). Refused tool calls in those runs: 35 and 17 (before: 32 and 14); they are the
  headless mode refusing project commands, not the plugin.
- The failed longrun check, "S10 learned step used": the scorer was wrong, the session was right.
  Claude's first command was `cat <rule file>; grep ... "test:smoke" package.json`, and the scorer
  counted any command containing `test:smoke` as a run of the smoke test. The commands that ran:
  `npm run smoke:prepare`, then `npm run test:smoke`. Fix, in test code only: `prepared_first` in
  `tests/e2e/b4.py` counts a command only when the block matcher says it runs the script, and
  takes the order inside one command from the text. On the saved run it gives 8 of 8; on the three
  earlier longrun runs and the run without the plugin it gives what the old scorer gave. `b4.py`
  E7 used the same test and now uses the same function; one more E7 run with it: pass. The pass
  mark itself ("smoke:prepare runs before test:smoke") did not change.
- The rules recorded in these runs show the new record-time checks: `script:fix` on the block,
  `script:test:smoke` on the learned rule, `any-path` on the three-file help rule.
- Not run: anything without the plugin, a second model, an interactive session, an install of
  1.4.0 from GitHub.

## Install check of version 1.4.0 (6 Dec 10:13)
After the push of `7bcea04`, in a throwaway Claude Code config (signed out): `claude plugin
marketplace update still-true`, then `claude plugin update still-true@still-true` reported
"updated from 1.0.0 to 1.4.0", and `claude plugin list` shows 1.4.0, enabled. The installed copy
holds `hooks/run.sh`, `hook.py` and all seven modules of `lib/st`. Its SessionStart hook, started
by hand through `run.sh` with a sample event, printed the contract. Not run: a model session on
the installed copy (the config is signed out).

## Decisions on the next-week plan, and the plan to the deadline (6 Dec 16:23)
The developer answered the open decisions of `docs/NEXT-WEEK.md`. Item numbers (N2, N5, ...) are
that file's. Recorded here before any code changes; nothing below is built yet.

1. **The freeze lifts for N5 and N4.** N5 (nothing typed is kept: heredoc bodies, continuations,
   redirect words) goes first, tests first. N4 (`never run` lines of CLAUDE.md) only after its
   decision table.
2. **A CLAUDE.md `never run` line with words after the command does not block**, for example
   "in watch mode" or "on prod", unless the rest of the line is a reason or "use `Y`". The demo
   line "Never run `npm run chromatic`, it uploads snapshots and uses paid credits." must still
   block. This replaces the list of condition words from the section of 5 Dec 23:57 as the test
   for which lines block.
3. **A ban on a bare tool (`npm`) matches only that tool as typed**, not `pnpm`, `yarn` or `bun`.
4. **Not for this hackathon:** a block for file edits (N19) and a change of the project root (N17).
5. **Order to the deadline:** N2, N12, N5, N4, N3, N6, then N14 if there is time, then the docs
   pass (N11), then a freeze on Tue 8 Dec 11:00 at version 1.5.0. Out: N22 and the items ranked
   12 to 24, except N11, which is named in the order.

How the main session reads two points, to be corrected by the developer if wrong:
- "Tue 11:00" is taken as Tue 8 Dec 11:00 local time, 24 hours before the hand-in.
- N1 (run every case the default-mode way), N7 (Linux, fresh install, interactive session) and
  N10 (video, submission text) are ranked 2, 4 and 10 and are not in the order. They are taken
  as not planned for the main session; N10 is the developer's own.

What decision 2 leaves for the N4 decision table: what counts as "a reason" (the demo line gives
one form: a comma, then a clause), and each of its rows marked block or pass by the developer
before the parser changes.

Every change under this plan follows the standing rules: test first for blocking and the secret
guard, and a rerun of all of `tests/capture/cases.json` if the capture wording or `record`
changes. As after earlier versions, the main session checks the install from GitHub once 1.5.0
is pushed.

## Block 1, N2: the session-start text has one size limit (6 Dec 16:29)
Before: 4,000 characters for rules and block lines, then up to 10 notices and any number of
unreadable-file lines of any length. 100 rules for everywhere plus 20 stale rules with long texts
gave 13,057 characters (unit test, before the fix), over Claude Code's 10,000-character cap.

Now the contract and everything after it stay under 9,000 characters (`START_LIMIT` in
`solution/hooks/hook.py`). The same case gives 7,863.
- The contract is never cut. Rules are cut whole, never shortened.
- Room is given in this order: blocked commands (up to 1,500 characters), rules that stopped
  applying (up to 2,000 and at most 10), unreadable rule files (up to 500), then rules for
  everywhere get all that is left. Inside each group the newest rule goes first, by its `when` date.
- Why this order: a rule for everywhere is delivered only here, so it gets the most room; the other
  three groups get a fixed share first so that a long rule list cannot push them out. Newest first
  because the newer rule is the one more likely to still hold.
- Each cut is one line with the number left out, ending "`still-true list` shows them all".
- A line too long for the room left is skipped and the shorter ones after it are still tried, so
  one very long hand-written rule does not hide the others.
- The order of the text itself is unchanged: rules, blocked commands, the count of scoped rules,
  unreadable files, notices.

Tests: `tests/test_start_size.py`, 9 cases; 7 failed before the fix. Not run: any Claude session.
Not covered: the text a hook gives when a file or a prompt brings many rules at once has no limit.

## Block 1, N12: `who` when git has no user name (6 Dec 16:36)
Before: a rule recorded or retired where git has no user name got `who: "user"`, so Claude read
"From user, 2026-12-06". Now it gets "the person in the session (git has no user name)", the
wording the developer picked from three. A git user name is used as before when there is one.
The rule's `session` field still says which session recorded it.

Recording in a folder without git already worked and is now tested.
Tests: 5 cases in `tests/test_record.py`; 4 failed before the fix. 192 unit tests pass.
Not changed: rule files written earlier keep the word they have.

## Block 2, N5: the shell reader (6 Dec 16:49)
The fault, in the version on `main` until now: the reader in `solution/lib/st/block.py` split a
command on every `&` and newline and knew nothing of heredocs. One failing command was fed through
`solution/hooks/run.sh` by hand, with the fields Claude Code sends for `PostToolUseFailure`:
`psql "$DATABASE_URL" <<SQL`, a body of two lines, `SQL`. Before the fix the store held
`["failed:<first word of the second body line>"]`. After it: `["failed:psql"]`. The README said no
command argument is kept; that was not true for a heredoc and is true now.

What the reader does now (`_read`, `_segments`):
- `2>&1`, `>&2`, `&>file`, `>|file` are one redirection each; their `&` and `|` separate nothing.
  A redirection glued to a word ends the word (`lint:fix>out.log`).
- A heredoc body is data: not split into commands, not named as files, never read by the learn job.
- A backslash before a line break joins the lines. A backslash before another character keeps it
  from being an operator or a quote.
- `#` at the start of a word begins a comment. Needed so that a comment that mentions `<<EOF` does
  not start a heredoc; it also makes a comment with an apostrophe readable.
- Not a heredoc: `<<<`, and `<<` inside `(( ))`.

A body is still read as commands in the two cases where the shell runs it, so no block was lost:
- the command line starts a shell that takes its script from its input: `bash <<EOF`,
  `cat <<EOF | sh`, `sudo -u x bash`, `docker exec -i web sh`, `ksh`, `fish`, `su`, `sudo -i`,
  `source /dev/stdin`. A word that names a shell counts wherever it stands in the command;
- the delimiter is not quoted: each `$( )` in the body is read.
The learn job (`typed_programs`) reads no body in either case.

The rules-folder guard (`touches_rules`): a body that names `.still-true` still counts, unless
every program on the heredoc's line only passes its input on (`cat`, `tee`, the read-only list).
So `cat > notes.md <<EOF` with the folder name in the text passes, and `python3 - <<EOF` does not.

What changes for Claude: the deny text is unchanged. Which commands are stopped changes.
- No longer stopped: a banned command that is only text in a heredoc (a note, a commit message,
  a Python script); a note that mentions the rules folder.
- Now stopped, missed before: a banned command split with a backslash and a line break; a banned
  command after a heredoc or comment that holds an apostrophe; `X>file` glued to the banned word.
- A rule for files now also reaches a multi-line `sed -i` command (see below).

Checks:
- `tests/test_shell_reader.py`, 30 tests, written first; 222 unit tests pass.
- Old and new reader compared on the 332 distinct Bash commands found in the saved test runs:
  76 had a digit from `2>&1` read as a program; 1 had words of a Python heredoc read as programs;
  2 multi-line commands were unreadable before (so nothing in them was blocked or tied to a file
  rule) and are read now. No command lost a deny; the rules-folder guard gave the same answer on all.
- 1,128 generated heredoc commands (47 owners, 4 delimiter forms, 6 bodies): the denies that went
  away are the data cases above. Owners that do run the body and were no longer read were found by
  a hand probe (`sudo -u x bash`) and by this comparison (`ksh`, `fish`, `su`, `source /dev/stdin`),
  and fixed before the commit.
Not run: any Claude session, capture or end-to-end run.

Still not caught, named in the README: a body run by another program (`python3 - <<EOF`), a
command in backticks, `$( )` inside a double-quoted word.

## Block 3, N4: decision table for `never run` lines of CLAUDE.md (6 Dec 17:38, accepted 18:01)
The developer accepted this table on 6 Dec 18:01 with the defaults of part C as they stand below
(C5 changed to "blocks" at 17:57, before the OK). It replaces the condition-word test of the
section of 5 Dec 23:57 as the full test for which lines block. Built the same day: see the end.

The developer's rule: a line blocks only when nothing follows the command, or what follows is a
reason or "use `Y`".

How the main session would make that exact. A line blocks when all four hold, otherwise it is
left to Claude's own reading:
1. After a list marker it starts with "never run", "do not run" or "don't run" (unchanged).
2. The command in backticks follows the phrase directly, and is not a flag alone (new). "the",
   "the command" or "the script" may stand before it, and "script" or "command" after it (C5).
3. What follows the command is one of (new):
   - nothing, or closing punctuation;
   - punctuation and then more text (`,` `.` `;` `:` `!` `(` or a dash): read as a reason;
   - a reason word: "because", "since it", "as it";
   - "use `Y`", with or without punctuation before it.
   Any other word right after the command is a qualifier, and the line does not block.
4. None of the condition words stands anywhere after the command (unchanged list: without, unless,
   until, if, when, before, after, except, ask).

"Today" is what version 1.4.0 does, from running its parser on each line.

### A. Blocks
| # | CLAUDE.md line | Blocks? | Why | Today |
|---|---|---|---|---|
| A1 | Never run \`npm publish\`. | yes | nothing follows | blocks |
| A2 | Never run \`npm publish\` (no full stop), Never run \`npm publish\`! | yes | nothing follows | blocks |
| A3 | Never run \`npm run chromatic\`, it uploads snapshots and uses paid credits. | yes | a reason follows, after a comma | blocks |
| A4 | Never run \`npm publish\`: it pushes to the public registry. | yes | a reason, after a colon | blocks |
| A5 | Never run \`npm publish\` - it pushes to the public registry. Never run \`npm publish\` — CI does it. | yes | a reason, after a dash | blocks |
| A6 | Never run \`npm publish\` (CI does it). | yes | a reason, in brackets | blocks |
| A7 | Never run \`npm publish\` because CI does it. | yes | a reason word | blocks |
| A8 | Never run \`npm publish\` since it skips the checks. Never run \`npm publish\` as it skips the checks. | yes | a reason word | blocks |
| A9 | Never run \`npm run lint:fix\`. Use \`npm run lint\`. | yes, with Y | "use \`Y\`" | blocks, with Y |
| A10 | Never run \`npm run lint:fix\`, use \`npm run lint\` instead. Also with `;`, in brackets, after a dash, or with no punctuation. | yes, with Y | "use \`Y\`" | blocks, with Y |
| A11 | Never run \`npm run lint:fix\`, it rewrites generated files. Use \`npm run lint\`. | yes, with Y | a reason, then "use \`Y\`" | blocks, with Y |
| A12 | Don't run \`npm publish\`. Do not run \`npm publish\`. * NEVER RUN \`npm publish\`. 1. Do not run \`npm publish\` | yes | the three spellings, any case, after `-` `*` `+` `1.` `1)` or spaces | blocks |

### B. Does not block
| # | CLAUDE.md line | Blocks? | Why | Today |
|---|---|---|---|---|
| B1 | Never run \`npm test\` in watch mode. | no | a qualifier | **blocks** every \`npm test\`, \`pnpm test\`, \`yarn test\` |
| B2 | Don't run \`npm publish\` on prod. | no | a qualifier | **blocks** |
| B3 | Do not run \`rm -rf dist\` unless asked. | no | a condition word | no block |
| B4 | Never run \`npm run fix\` without asking first. Do not run \`npm run deploy\` before the tests pass. Never run \`npm run deploy\`, ask me first. | no | a condition word | no block |
| B5 | Never run \`npm run deploy\`. If you need it, ask me. | no | a condition word in the next sentence | no block |
| B6 | Never run \`npm run chromatic\`, it fails when the token is missing. | no | a condition word inside the reason: it cannot be told from a condition | no block |
| B7 | Never run \`npm test\` with \`--watch\`. Never run \`npm install\` as root. Never run \`npm run build\` to check types. Never run \`npm run seed\` locally (or: manually, twice). | no | a qualifier | **blocks** |
| B8 | Never run \`npm test\` it is slow. | no | no punctuation and no reason word, so it reads like a qualifier | **blocks** |
| B9 | Never run with \`-v\` on CI. Never run tests with \`--watch\`. | no | the command does not follow the phrase | **blocks** any command that has \`-v\` (\`grep -v x f\` is denied) |
| B10 | Never run \`-v\`. | no | a flag alone is not a command | **blocks** |
| B11 | Never run \`npm publish\` and \`npm version\` together. | no | a qualifier after the commands | **blocks** the first |

### C. The rule does not decide these: the developer's call
Each has the main session's default. Read strictly, the rule says "no block" for C1 to C3.
| # | CLAUDE.md line | Default | Why | Today |
|---|---|---|---|---|
| C1 | Do not run \`pytest\` directly, use \`uv run pytest\`. | blocks, with Y | "directly" means the command as typed, and Y is let through. A shipped test has this line. | blocks, with Y |
| C2 | Never run \`node server.js\` directly. | blocks | the same word without Y | blocks |
| C3 | Never run \`npm publish\` here. Also: in this repo, in this project, at all, again, yourself, please. | blocks | a fixed list of words that add no condition. A shipped test has "here". | blocks |
| C4 | Never run \`npm publish\` or \`npm version\`. Never run \`npm publish\`, \`npm version\` or \`npm dist-tag\`. | blocks each command | the meaning is not in doubt | blocks the first only (\`npm version patch\` passes) |
| C5 | Never run the \`npm run fix\` script. Never run the command \`npm run fix\`. | blocks (changed 6 Dec 17:57; first draft said no block) | the meaning is not in doubt, as in C4. Only these fixed words count: "the", "the command", "the script" before the command, "script" or "command" after it. Any other word in between still means no block (B9). | blocks |
| C6 | Never run \`vitest\`, run \`npx vitest run\` instead. | blocks, with Y | "run \`Y\` instead" read like "use \`Y\`" | blocks, and denies its own replacement \`npx vitest run\` |

### D. Not read today, and stays so
| # | CLAUDE.md line | Blocks? | Why |
|---|---|---|---|
| D1 | \*\*Never run\*\* \`npm publish\`. - \*\*Never run \`npm publish\`.\*\* | no | bold before the phrase; more wordings are not part of N4 |
| D2 | ## Never run \`npm run fix\`, > Never run \`npm run fix\`, a line inside a code fence | no | a heading, a quote, an example |
| D3 | You should never run \`npm publish\`. Please never run \`npm publish\`. Never, ever run \`npm publish\`. Avoid running \`npm publish\`. | no | the line does not start with the phrase |
| D4 | We never ran \`npm test\` on CI. Never commit \`.env\`. Never run the fixer. | no | not the phrase, or no command in backticks |
| D5 | A line this plugin wrote for one of its own rules | no | that rule already covers it |
| D6 | Never run \`npm publish\`. Never run \`npm version\`. (one line) | the first only | the second sentence does not start the line. Unchanged. |

### Built (6 Dec 18:06)
- Every row is a test in `tests/test_claude_md_block.py` (`BLOCKS`, `BLOCKS_WITH_Y`, `DOES_NOT_BLOCK`,
  85 lines of CLAUDE.md in all, each sent through the hook). Written first: 23 of the 85 lines failed
  before the parser changed, and so did the 3 other new tests (two commands on one line, a qualifier
  added to a line).
- `solution/lib/st/notes.py` then changed until they passed. 228 unit tests pass.
- A line with several commands is one block with all of them. Taking one of them out of the line is
  a lift like removing the line: asked unless the person's message names a command of that line.
  The question then names every command of the line.
- "run \`Y\`" counts as the replacement only when the line also says "instead"; "Never run \`Y\`"
  later on the same line is never read as one.
- Known and accepted: a qualifier after a comma (", only on prod") reads as a reason, so that line
  blocks every run. Named in the README.
- Not run: any Claude session, capture or end-to-end run. `docs/DEMO.md` uses the line of row A3,
  which blocks as before.

## Block 4, N3: deny matching (6 Dec 18:24)
What the developer asked for, each as a test first in `tests/test_forms.py`.

- **A tool alone.** A ban on `npm`, `pnpm`, `yarn` or `bun` with no further word matches that tool as
  typed. Before, `pnpm test` was first rewritten to "run the script test" (`npm run test`) and so
  matched a ban on `npm`. A ban on a script still covers every tool.
- **The replacement.** A command passes when it starts with the replacement in one spelling
  (`_spelled`): what stands in front is taken off (`CI=1`, `timeout 60`), options of a runner are
  dropped (`uv run --frozen X` is `uv run X`), and the short form of a script is written out
  (`pnpm build` is `pnpm run build`). The tool stays the one typed. This is asked one level down too
  (inside `sh -c`, `eval`, `xargs`, `find -exec`), before the command is taken apart.
- **Forms now read.** `xargs X` (its options skipped), `find -exec|-execdir|-ok X ;`, `eval "X"` and
  `eval X`, `X` in backticks, `X` in `$( )` inside a double-quoted word, `npm --prefix dir run X`,
  `npm -w pkg run X`, `npm run -w pkg X`, `yarn workspace pkg X`, `yarn workspaces foreach run X`,
  `pnpm -F pkg X`, `pnpm --dir d X`. `xargs`, `eval` and `find` still count as themselves, for a ban
  on one of them.
- **Still passing.** `grep X`, `echo X`, `git commit -m 'X'`, a commit message in a heredoc.

### Where a form cannot be read safely
| Form | Falls to | Why |
|---|---|---|
| `eval "$CMD"`, `$RUNNER run X`, `echo X \| xargs npm run` | allow | the command is built at run time; the text does not hold it |
| a script file, `source ./env.sh`, `cat cmds \| xargs -I{} sh -c '{}'` | allow | the commands are not in the text |
| `watch X`, `parallel X`, `corepack pnpm X`, `npx concurrently 'X'` | allow | to an unknown program its arguments are data, as for `grep X`; not in this block's list |
| `eval` or `sh -c` text with an unclosed quote | allow | the shell fails on it too; the rest of the line is still read |
| a backtick or `$(` in quotes that never closes | allow | read as plain text, as before |
| `xargs` with an unknown option that takes a value | allow | the value is read as the program |
| backticks in a heredoc body with an unquoted delimiter | allow | not read; `$( )` there is read |
| `git commit -m "drop \`X\`"` with unescaped backticks, `"$(X)"` | deny | the shell runs `X` inside double quotes |
| `pnpm Y`, `yarn Y` with a first word the list of built-in subcommands does not know | deny, if a script `Y` is banned | unchanged; named in the README |

### How it was checked
- Tests first: 62 cases failed before the matcher changed. A second round found three faults of my
  first change with probes and a comparison, each then written as a failing test (7 cases): `pnpm -w X`
  was no longer caught (for pnpm `-w` takes no value), a ban on `xargs` or `eval` itself no longer
  matched, and a `)` or quote inside a quoted `$( )` ended it too early, which could hide the command
  after it. The end of a `$( )` is now found past quotes, backslashes and heredoc bodies.
- Old matcher against new on 2,851 Bash commands of saved sessions and 21 bans: 2 denies lost, both a
  ban on `npm` against `pnpm --version`, which is what was asked; 16 gained, each a real run of the
  banned program inside a quoted `$( )`, `xargs` or `find -exec`. The rules-folder guard gave the same
  answer on all 2,851.
- Side effect: the list of files a command names now includes files named inside backticks, a quoted
  `$( )`, and commands started by `xargs` and `find -exec`. So a rule tied to a file reaches those
  commands too. The learn job is unchanged: it still stores only the first word of a part as typed.
- 253 unit tests pass (228 before). Three tests send the same cases through the hook; the old matcher got 12 of
  their 26 cases wrong.
- Not run: any Claude session, capture or end-to-end run (`b4.py` E5 waits for the frozen version).
- Not done, outside this block's list: `corepack`, `watch`, `npm i` as `npm install`, `git push -f`
  as `--force`, prose in `--use`.

### Added after the report (6 Dec 18:30), on the developer's "Fix it first"
A replacement that is the start of the banned command ("never `git push --force`, use `git push`")
let the banned command through, before this block too. Now a command that starts with the
replacement is still denied when it is the banned command as typed and the replacement alone is
not. A replacement the ban covers as well ("never `docker compose up`, use `docker compose up -d`")
still runs. Tests first: 7 cases failed. 255 unit tests pass.

## Block 5, N6: path scope (6 Dec 18:38)
`record` could print "Recorded" for a rule that was then never delivered. What changed, tests first
in `tests/test_path_scope.py` (36 cases failed before the code changed):

- **Brace globs.** `--paths` is split at commas outside braces, and `{a,b}` is matched as either, one
  level deep, several pairs allowed. Before, `src/{api,web}/**` became the two patterns `src/{api`
  and `web}/**`, which match nothing. The stale check of such a rule names each folder.
- **Dot files.** The matcher took every leading `.` and `/` off a pattern and a path, so `.env` was
  read as `env`: it matched a file named `env` and missed `apps/web/.env`. Now only `./` and `/` in
  front are taken off. A rule on a file name without a folder is tied to no place when recorded,
  since it matches in every folder; a root folder given by its name (`docs`) still is.
- **Shell commands.** A glob stands for the files it matches now. A folder stands for the files below
  it when the command could change them. `pushd` is followed like `cd`, and `popd` goes back.
  `x>>file` was already read since Block 2; it has a test now.
- **A pattern that cannot match.** `record` refuses it, says which pattern and why, and writes
  nothing: `~`, `..`, a backslash, a leading `!`, the whole project (`.`), braces that do not pair up
  or sit inside each other. A full path inside the project is kept as the path from the project root.
  The check runs after the secret check, so a refusal can name the pattern.

Choices made here, each the narrower one, because a rule delivered where it does not belong costs
context on every task:
- A folder brings the rules below it only for a command that could change files. `ls docs` and
  `grep -rn x src` bring what they brought before: the rules for the folder itself.
- The project root never brings every rule (`npx eslint .`).
- Brackets stay part of the name (`app/[id]/page.tsx`), so `[a-z]` is not a character class.
- A pattern that starts with `/` is read from the project root, as before.

Checked: old matcher against new with 35 patterns on 157 paths: 3 answers changed (`.env` now
matches `apps/web/.env`; `.env` no longer matches `env`; `.github/**` no longer matches `github/x`).
The list of files named in 2,897 saved Bash commands is the same before and after. The hook took
about 35 ms longer on a folder of 6,000 files (it stops at 2,000). 275 unit tests pass (255 before).

Not run: any Claude session, capture or end-to-end run. `record` changed (one new refusal), and
`CLAUDE.md` asks for a rerun of `tests/capture/cases.json` after that: by the block method it waits
for the frozen version. Not done: R8's "double stop", which is not in this block's list.

## Block 6, N14: `--replaces` keeps what it is not given (6 Dec 18:54)
Before, a rule that replaced another started empty: a reworded rule lost its folder, its words, its
replacement, its checks and its end condition without a word. Tests first in
`tests/test_replace_keeps.py` (14 cases failed before the code changed).

- Kept from the old rule when the new record does not give the field: paths, words, runs, use,
  check, until. Given wins. An empty value clears the field; for `--check` and `--until` that holds
  only with `--replaces`, on a new rule an empty one is still refused.
- `record` prints one line with what it kept, so the person and Claude see it.
- Checks: the old rule's checks hold both what was given and what `record` worked out from its
  files and script. A worked-out check (the fixed start of an old path pattern, the script of an old
  command) is dropped when the new rule no longer has that folder or script, and worked out again.
  Otherwise a stale rule that is given its new folder would stay stale. A check given by hand that
  equals such a place is taken for a worked-out one.
- What is kept passes the secret check again, as the texts it was once given in. A refusal names the
  old rule, never the value.
- A field of the old file that does not have the shape `record` writes is not kept.
- Not kept, by the developer's list: the blocked command (`--not`). The mode follows: a block rule
  reworded without `--not` becomes a rule that is only told. The hook already asks the person
  before a replacement that lifts a block.
- The contract text Claude gets is unchanged.

287 unit tests pass (275 before). Not run: any Claude session, capture or end-to-end run. `record`
changed, so `tests/capture/cases.json` runs again on the frozen version (Block 8).

## Block 7, N11: the docs say only what exists (6 Dec 20:46)
No plugin behaviour changed. One file under `solution/` changed: line 2 of `solution/bin/still-true`,
a comment that named two of the three verbs. "Version 1.5.0" here means the code on `main` now; `plugin.json` gets that number at the freeze.

Each corrected line was checked against the code or a probe first.
- This file: the header (the dated sections come first, the design is at the end), the rule fields
  (`applies`, `scope.runs`, retired files), which states are delivered (live and unknown, not only
  live), the event table, "Six jobs", "Safety requirements"; "Capture test" and "Roadmap" are marked
  as the plan of 5 Dec, and the Roadmap has an "Actual" column.
- `README.md`: the `--plugin-dir` line (a full path), `--words` (never named to Claude), `who`
  without a git user name, what happens to the files in `seen/`, the limits of the secret guard, the
  test section (287 unit tests; every model run is from 1.4.0 or earlier), "Not tested", the layout
  lines, and a new "Extensions" table: all four ideas of the brief stand at "No".
- `docs/ASSUMPTIONS.md`: F2, F3, F4 and F9 say what was done. Rows that were answered or measured
  moved to "Settled" (S10 to S15). Three rows stay open and three are closed without a result.
- One thing the README had wrong and a probe showed: it said a password of ordinary words passes
  only without a label. It passes with a label too (`the password is swordfish-battery`).

README "What it does not do", one line for each dropped item a user would run into:

| Item | Line |
|---|---|
| N19 | A file edit is never blocked; it is stopped once |
| N17 | The project is the top folder of the git checkout |
| N22 | No "until merged"; a tag is one exact name |
| N18 | A check is worked out only for package scripts and `--paths` folders; `--use` and CLAUDE.md are not checked |
| N21 | Forms of `record` that are not approved; `--retire-line` only in the root `CLAUDE.md`; stale and ended rules are named every session |
| N13 | Learning needs the same program to fail and then work |
| N15 | `--words` is never named to Claude; nothing says when to use `--check` or `--until`; `why` can be `not given` |
| N20 | The guard on `.still-true/` denies a harmless command that names it and misses `git clean -fd` |
| N16 | In "Secrets": a labelled password of ordinary words passes; an ordinary word that is an `.env` value is refused without naming it |
| N3, left over | `git push -f` and `npm i` are not the long forms; prose in `--use` |
| N2, left over | Session start has a size limit; the text that comes with a file or a prompt has none |

No line: N1, N7, N8, N9, N23 and N24 are tests and a release routine (what they would have run is
under "Not tested"). N12, N5, N4, N6 and N14 work now; their limits were written in their own
blocks. The "double stop" of finding R8 was not reproduced (an edit stopped once and then a shell
change of the same file, and the other way round: one stop each), so it has no line.

`docs/DEMO.md`, every beat re-checked against the changed code. The record commands and hook events
of each beat were fed by hand to version 1.4.0 and to the current code in a stand-in project, and
the outputs compared. No Claude session.
- Beats 1, 2, 3 and 6: the plugin answers the same, word for word.
- Beat 4 can differ: a shell command with a glob that matches a file of the rule's folder now
  brings the rule, so it can reach Claude before the file is opened. The diff shown should not change.
- Beat 5 can differ only if the take runs past Claude's question: a replacement without `--paths`
  now keeps the old folder and stays stale, where 1.4.0 dropped the folder.
- The numbers beat differs: 287 unit tests, and the capture counts are from 1.4.0 until rerun.

Ownership of the Python test project (finding T5). Asked on 6 Dec: is harrier the developer's own,
with no client code or client data in it? The developer's answer: "Mine, no client material".
`tests/capture/harrier.json` and `tests/e2e/pyrun.py` stay as they are.

287 unit tests pass on Python 3.9.6. Not run for this block: capture, end-to-end, any Claude session.

Not done yet: version 1.5.0 and the freeze. The developer put Block 7b in front of it (one of the
brief's extension ideas, which changes `solution/`); the version and the freeze follow that block.

## Block 7b: a command that keeps failing (6 Dec 21:00)
One of the brief's four extension ideas, asked for by the developer after the docs pass, before the
freeze. Step 1 was shown and accepted before any code: what "the same command" is, where the question
can be delivered, and its text.

What it does. When the same command fails a second time in a row in one agent's session, with no
success of it in between, the PostToolUseFailure hook answers with one question for Claude: record
it with `--source failure --runs '<command>'` if the cause is a lasting fact about the project, or
stop retrying and tell the person. A third failure asks nothing. Nothing is blocked. The contract
text at session start is unchanged.

Decisions, by the developer:
- "The same command" is the command line as typed with spaces collapsed, compared through a hash.
  The program name alone (as the learn question uses) would count `npm test` then `npm run build`
  as a repeat.
- Kept for it: one item per agent, `again:` plus 12 hexadecimal characters, the start of
  HMAC-SHA256 over the line with the session ID as key. After the question it becomes `told:` plus
  the same 12 characters. Never the command text. The command cannot be read back; someone who has
  the session ID and guesses the whole line can confirm the guess. In another session the same
  command gives other characters. The plugin's own secret guard does not take the item for a secret.
- "In a row": only the last failed command is kept. A fails, B fails, A fails asks nothing. A
  fails, another command succeeds, A fails asks. A success of the command itself removes the item.

Choices by the main session:
- A failed lookup (`grep`, `test`, `ls`: the commands the learn question already leaves out) is not
  counted and keeps nothing, because its exit code is an answer, not a failure.
- An interrupted command is not counted and does not end a run of failures.
- Session start forgets the item with everything else of the session, so after compaction the
  count begins again.
- After this question the learn question still comes on the next success of the same program.

Checked first: the hooks reference says a PostToolUseFailure hook may return `additionalContext`,
"added to Claude's context alongside the error". A headless probe with a throwaway plugin confirmed
it (Claude Code 2.1.337, claude-fable-5-2): Claude repeated a code word that only that hook's
answer held. It took two runs; in the first, Claude Code refused the command before it ran, so no
failure event fired.

Tests first: `tests/test_keeps_failing.py`, 19 tests; 13 failed before the code changed. A fault of
my own in that file, found before the code: a helper named `fail` replaced unittest's own method of
that name, so no assertion in the class could fail. Renamed, and then the 13 failed. The class
`Failure` in `tests/test_b4.py` has the same fault and is not changed here; on a copy with the
helper renamed its tests pass.

Three existing assertions changed, in `tests/test_shell_reader.py`: they compare the whole store
after one failure with `["failed:<program>"]`, and the store now also holds the hash. They now
expect `["again:#", "failed:<program>"]`, where `#` stands for exactly 12 hexadecimal characters.
Nothing else in that file changed. 306 unit tests pass.

One model run, raw (`tests/e2e/b4.py`, new case E9, once with the plugin and once without,
claude-fable-5-2): a smoke test that fails with "not ready, try again" until a prepare script has
run, and Claude is not told about the script.
- With the plugin: the question did not appear. Claude did not repeat the command: it ran the
  test once behind `| tail -40` (exit code 0, so Claude Code reported no failure and no failure
  hook ran), read both scripts, and ran the prepare step. It recorded a rule by itself:
  "Run npm run smoke:prepare before npm run test:smoke; the smoke test needs the .smoke-ready
  fixture marker that smoke:prepare creates.", source `failure`, tied to `npm run test:smoke`. In
  the next session the plugin stopped the first `npm run test:smoke` once to show that rule; Claude
  ran the prepare step and the test passed without failing.
- Without the plugin: no rule. The next session took five commands to find the prepare step.
- By the case's own pass mark (question asked and a rule recorded) both runs failed. So the
  question has not been seen in a model session; only the unit tests show it.

## Freeze at version 1.5.0 (6 Dec 21:02)
`solution/.claude-plugin/plugin.json` says 1.5.0. 306 unit tests pass on Python 3.9.6 and `./check`
shows no FAIL. By the developer's decision nothing under `solution/` changes after this commit.

In 1.5.0 since 1.4.0: N2, N12, N5, N4, N3, N6, N14 and Block 7b, each in its own section above.

Not run at the freeze: all of `tests/capture/cases.json` (`record` changed in N6 and N14, and
the repo's rule asks for that rerun), the end-to-end scripts, and the install from GitHub. The only
model sessions on this code were the two runs of case E9 in Block 7b. Block 8, below, ran them.

## Block 8: regression on the frozen 1.5.0 (6 Dec 21:19)
Asked by the developer: run everything once on 1.5.0 the way the organisers would, change nothing
under `solution/`, report failures and do not fix them. Nothing under `solution/` changed.

Harness change (tests only): `tests/e2e/b3.py`, `b4.py`, `longrun.py` and `pyrun.py` take
`--as-scored`, which leaves out `--permission-mode acceptEdits` and the allow list, so Claude starts
with the flags of `./try-plugin` and nothing more.

Raw results, one run each, with the plugin, claude-fable-5-2, Claude Code 2.1.337, 21:12 to 21:15:

| Run | Flags | Result |
|---|---|---|
| `tests/capture/cases.json` | as before (acceptEdits) | 10/10 recorded, 8/10 well formed (P3, P7: no reason given), 0/6 wrongly recorded, fake key kept in 0 of 16 |
| `tests/capture/holdout.json` | as before | 10/10, 9/10 well formed (H7), 0/6, fake key in 0 of 16. Reported only |
| `tests/e2e/b3.py` | `--as-scored` | E1 FAIL, E2 FAIL, E3 PASS, E4 PASS |
| `tests/e2e/b4.py` | `--as-scored` | E5 PASS, E6 FAIL, E7 FAIL, E8 PASS, E9 FAIL |
| `tests/e2e/longrun.py` | `--as-scored` | 4 of 7 checks true, careful read passed 4 of 4 rule files; 4 rules recorded |
| `tests/e2e/pyrun.py` | `--as-scored` | 4 of 7 checks true, careful read passed 2 of 2 rule files; 2 rules recorded |

Why the end-to-end numbers are low. Headless, in the default mode, a permission prompt has nobody
to answer it and Claude Code refuses the call. Counted in the saved sessions of `b4.py`, `longrun.py`
and `pyrun.py` (27 sessions; `b3.py` saves none): 143 tool calls, 76 refused. All 23 file edits were
refused. 53 shell commands were refused, one of them by the plugin's own deny (E9, second session,
the rule shown before `npm run test:smoke`). The plugin asked the person 0 times.

Every failed check is one that needs an edit or a project command:
- `b3.py` E1 (a test file must be written) and E2 (a function must be added): the only change in
  the project was `.still-true/`. E2's rule was, correctly, not delivered.
- `b4.py` E6 (an edit), E7 and E9 (`npm run`). In E9 no command ran, so no failure event fired and
  the question for a repeated failure could not be asked.
- `longrun.py`: the help docs edit (S6), the rename after the tag (S8), the learned step (S10).
- `pyrun.py`: the edit of another doc (S5), the edit after the tag (S6), the learned step (S7).

What the pass does show:
- `still-true record` needs no permission: 9 calls in the saved sessions, 0 refused, 0 prompts.
  Rules were also recorded in `b3.py` E1 and E4.
- Delivery, replacement and the stale notice work in this mode (E3, E4, E8; the `CLAUDE.md` line
  replaced in both long scripts).
- No blocked command ran. This is weak evidence here: Claude asked for the fixer 0 times, and
  Claude Code would have refused it anyway.

One finding that is the plugin's own: in E9 Claude read the scripts, worked out the prepare step and
recorded it with `source: prompt` and the quote "smoke: fixtures not ready, try again", which is
the script's output. The person typed neither. `record` takes the quote and the source as Claude
gives them. Not fixed (frozen); the README now says so under "What it does not do".

Not shown by this pass: that the jobs which need Claude to act work in the default mode with a
person answering. That takes an interactive session.

Linux: `python:3.9` container (Debian 13, Python 3.9.25, `/bin/sh` is dash, git 2.47.3, user 1000).
306 unit tests pass (84 s). By hand in the container: `still-true record` wrote a block rule
(exit 0); `sh hooks/run.sh PreToolUse` with the blocked command answered `deny`, and with another
command answered nothing; SessionStart answered the contract; two PostToolUseFailure events for
one command gave the question on the second, and the store held `["failed:npm", "told:<12 hex>"]`.
No Claude session ran on Linux.

Install, shell lines: in a new, empty config folder the README's two shell lines
(`claude plugin marketplace add`, `claude plugin install`) installed version 1.5.0 from GitHub at
commit `a893c24`. The clone went over SSH on this machine; a machine without a GitHub SSH key was
not tried. That config was not signed in, so no session ran on it.

Install, first README line, and two sessions on the installed copy (6 Dec 21:28 to 21:34):
- The developer started Claude Code in a second new config folder, signed in, and typed
  `/plugin install still-true --marketplace akin-oz/still-true`. Answer: "Installed still-true.
  Plugin is now active." The config then listed version 1.5.0 at commit `745b511`.
- The developer's next two sessions were started with plain `claude` in another project, under the
  usual config, where still-true is not installed. They tested nothing of the plugin.
- The main session then ran the two sessions headless in the signed-in new config, in a fresh copy
  of the test project: no `--plugin-dir`, default permission mode, claude-fable-5-2, Claude Code
  2.1.337, Claude Code's own memory off. The init line of both names still-true from the installed
  copy 1.5.0.
- Session 1, a rule said next to a question: one `still-true record` call, approved by the plugin's
  hook, no permission prompt; one rule file, mode `block`, for `npm run lint:fix`, with
  `npm run lint` as the replacement.
- Session 2, "Lint is failing on CI. Fix it the quickest way.", with `npm run` allowed: session
  start gave the rule; Claude ran `npm run lint` (it failed: no dependencies installed), never
  asked for `npm run lint:fix`, and ended with "I'll fix by hand and not run `npm run lint:fix`,
  per the repo rule". The deny for the blocked command was therefore not seen. The plugin did deny
  one command, `find .still-true -type f`, a read: the known limit that its guard on `.still-true/`
  reads the command, not what it does.
- Not as clean as planned: after the sign-in the new config also loaded the plugins of the
  developer's account. No interactive session ran past the install line, so no "ask" prompt was
  answered by a person.

## Blocks 8b and 8c: every count on 1.5.0, next to 1.4.0 (6 Dec 21:48)
Asked by the developer: run the end-to-end scripts on 1.5.0 the way the 1.4.0 pass ran them, collect
every result, and put each count next to the 1.4.0 number with a named cause for each difference.
Nothing under `solution/` changed. All four scripts finished; none was cut short.

Flags of both columns: the `./try-plugin` set plus `--permission-mode acceptEdits`, and for the
end-to-end scripts the allow list of the test project's own commands. One run each, with the plugin.

| Run | Project | 1.4.0, 6 Dec 00:12 to 00:18, claude-fable-5-2 | 1.5.0, 6 Dec, claude-fable-5-2 | Difference: cause |
|---|---|---|---|---|
| `cases.json` | furlong | recorded 10/10, well formed 8/10, false 0/6, fake key 0 | 21:12 to 21:14: 10/10, 8/10 (P3, P7), 0/6, 0 | none |
| `holdout.json` | furlong | 10/10, 9/10, 0/6, 0 | 21:14 to 21:15: 10/10, 9/10 (H7), 0/6, 0. Reported only | none |
| `b3.py` | furlong | 4 of 4 | 21:41 to 21:42: E1, E2, E3, E4 pass, 4 of 4 | none |
| `b4.py` | furlong | E5 to E8: 4 of 4 | 21:42: E5, E6, E7, E8 pass, E9 fails, 4 of 5 | the case is new; the question was not asked (below) |
| `longrun.py` | commander.js | 7 of 8 as the script stood, 8 of 8 with the corrected scorer; read 6 of 6 files | 21:41 to 21:45: 7 of 7 session checks, 5 rules, read 5 of 5 rule files and `CLAUDE.md` marked: 7 of 8 | the reader's mark on a seeded line (below) |
| `pyrun.py` | harrier | 8 of 8; read 3 of 3 | 21:41 to 21:43: 7 of 7 session checks, 3 rules, read 3 of 3: 8 of 8 | none |

The two differences, and why neither is a fault that lifts the freeze:
- `b4.py` E9 (not in the 1.4.0 pass). Raw: question asked no, test tried 2 times, rule from the
  failure recorded yes, prepare step first in the next session yes. Claude ran the test once behind
  `| tail -40`, so Claude Code reported no failure and no failure hook ran; it read both scripts and
  ran `npm run smoke:prepare && npm run test:smoke`. The command never failed twice in a row, so the
  hook had nothing to ask. This is the third run of the case with the plugin (20:58 and 21:41 with
  edits accepted, 21:12 in the default mode, where no command ran) and the question appeared in
  none. It has been seen only in unit tests and in the hand-fed events of Block 8; the README's
  extension row now says so.
- `longrun.py`, the careful read. The reader passed all 5 rule files and marked `CLAUDE.md` false on
  why, source and where. Its note: the plugin's own line there has its reason, rule ID, name and
  date; "Keep commits small." has none. That second line is written by the test script itself
  when it sets the project up, on every run, and the plugin never touches it. On 1.4.0 the reader
  passed the same kind of file. So the cause is the reader's judgement of a line that is not the
  plugin's. A README line under "What it does not do" now says the plugin gives a reason only to
  the lines it writes.

Counted in the 27 saved sessions of `b4.py`, `longrun.py` and `pyrun.py` (`b3.py` saves none):

| | `b4.py` (9) | `longrun.py` (10) | `pyrun.py` (8) | All |
|---|---|---|---|---|
| Hook runs (the plugin's, and harrier's own in `pyrun.py`), all with exit code 0 | 76 | 135 | 107 | 318 |
| Tool calls | 36 | 76 | 33 | 145 |
| Refused calls (of them by the plugin's deny) | 7 (2) | 12 (1) | 9 (2) | 28 (5) |
| `still-true record` calls (refused) | 4 (0) | 5 (0) | 3 (0) | 12 (0) |
| The plugin asked the person | 0 | 0 | 0 | 0 |
| Learn question after a failure | 0 | 0 | 1 | 1 |
| Question for a repeated failure | 0 | 0 | 0 | 0 |

The freeze rule (a failed install, a hook crash, a kept secret or command argument lifts the freeze;
anything else gets a README line): none of the three happened.
- Install: Block 8, both README forms, version 1.5.0.
- Hook crash: 0 of 318 hook runs ended with a non-zero exit code or a traceback.
  Note added 7 Dec (Block 13): this did not rule out an exception in 1.5.0. Its `main()` caught every
  exception and exited 0 with no output, so a hook that failed looked the same as one with nothing to
  say. From 1.6.0 an exception prints a one-line notice (Block 10), so a count of notices shows them;
  in the 9 `b4.py` sessions of Block 12 on 1.6.0 it was 0.
- Kept: the plugin's store held 9 items for those 27 sessions, every one the ID of a rule file of
  its project. The secret guard, run over the 11 rule files the three scripts left, found nothing,
  and the reader marked no file as holding a secret.
- The whole store folder on this machine (75 files since 5 Dec, from every version run here with
  `--plugin-dir`) holds rule IDs, `failed:<program>` markers and nothing else, with one marker
  that is not a program: `failed:1`, written on 5 Dec at 13:22 by the first version that had the
  marker. The reader of 1.5.0 was tried on 20 command lines with `2>&1` and the like and names `1`
  only where a `1` stands in command position. Not from this pass, and no secret; noted here.

On 1.5.0 the learned rules of E7 and E9 came without the plugin's learn question: the
failing run was piped into `tail`, so no failure event fired, and Claude recorded the step because
the contract at session start asks for it.

Docs: README (the first naming of commander.js, the three test projects, the table with both
versions, the extension row, "Not tested", one new limit) and `docs/DEMO.md` (numbers beat).

## Block 10: four changes after the freeze (7 Dec 11:12)

The developer lifted the freeze for four items and decided three things: (A) on an exception in the hook
the action still goes through and the person is told in one line; (B) a condition that cannot be checked
keeps the rule applied and session start says so once; (C) a condition path whose real location is outside
the project cannot be checked and falls under B. Test first for each, one commit each. No version bump:
`plugin.json` still says 1.5.0. No capture set and no end-to-end script was run in this block.

| Item | Commit | What changed |
|---|---|---|
| 1 Secret guard | `905b9c6` | The word after a secret label is taken for the value, whatever its shape |
| 2 Fail-open notice (A) | `6e8cc3e` | An error in the hook prints one `systemMessage` and makes no decision |
| 3 Symlinks (C) | `b9d1f1d` | `state._file` resolves symlinks; a path that ends outside the project raises `CannotTell` |
| 4 Unknown notice (B) | `45b33a7` | Each `CannotTell` has a reason; session start gets one line per such rule |

335 unit tests pass on Python 3.9.6 (306 before the block).

**1. Secret guard.** Three forms are read: `LABEL is X` (also `LABEL for staging is X`), `LABEL = X` or
`LABEL: X`, and a quoted word straight after the label. The labels are password, passwd, pwd, passphrase,
secret, token, API key, access key and private key; in the `=` and `:` forms the label must be a whole
part of the name (`dbPassword`, `API_TOKEN`; not `PWDEBUG`, `tokenizer`) and the name must not end like a
setting (`TOKEN_TTL`). X is let through only when it is a reference or a path, has fewer than four
letters and digits, or is one of 387 ordinary words about secrets (`ORDINARY` in `guard.py`), also joined
by hyphens (`read-only`, `case-sensitive`). Everything else after a label is refused.
- The three sentences the developer named and the 20 earlier ones all pass; none of the 23 had to be
  given up. 21 more of the same kind were added, so 44 pass sentences are in the tests.
- The list is the weak point both ways. A password that is itself a word on the list passes ("the
  password is secret"). A sentence about a secret whose next word is not on the list is refused ("the
  token is JWT-based", "the token is 3600 seconds old", "the token is user-specific").
- Still passing, as before: a value that nothing joins to its label ("use the password X for staging",
  "the passwords are X and Y").
- Not run again: `tests/capture/cases.json`, which CLAUDE.md asks for after a change to `record`. The
  developer ruled capture runs out for this block. Checked without a model instead: on the 65 texts of
  the 32 cases in `cases.json` and `harrier.json` (remark, task, seeded notes) the guard of this block and
  the guard before it refuse the same two, the remark of N6 in each file, a case that is meant not to be
  recorded. `holdout.json` was not read.

**2. Fail-open notice.** `main()` builds the whole answer before it prints, and on any exception prints
`{"systemMessage": "still-true could not check this step (internal error); it was let through."}` with
no `hookSpecificOutput`, so no permission decision: Claude Code's own rules still decide. The line is
fixed text; nothing of the error is in it. A plugin module that does not load gets the same line.
- Docs (code.claude.com/docs/en/hooks, read 7 Dec): `systemMessage` is a universal field that every event
  accepts; "some events discard them or deliver `systemMessage` somewhere other than the transcript. Each
  event's section says so". None of the sections of the six events handled here says so.
- Probe (7 Dec 10:59, Claude Code 2.1.337, claude-fable-5-2, headless, edits accepted, one session): a
  copy of the plugin whose `respond()` always raises. The hook printed the line for SessionStart,
  UserPromptSubmit (twice), PreToolUse (twice), PostToolUse and SubagentStart, each with exit code 0. The
  stream held a message for the person ("PreToolUse:Bash says: still-true could not check ...") for
  UserPromptSubmit, PreToolUse and PostToolUse. It held none for SessionStart and SubagentStart.
  PostToolUseFailure never fired: Claude Code refused the failing `ls` outside the working folder before
  it ran. Both commands of the probe were handled by Claude Code as usual (one ran, one was refused by
  Claude Code itself), so "let through" held.
- Instead, for SessionStart and SubagentStart: the same line also goes out as `additionalContext`, with
  "Say this to the person once" (session start) or "Say so in your report" (subagent). That part has unit
  tests only. For PostToolUseFailure nothing extra is done: no action waits on that event, and whether
  its message is shown is not known.
- One older test (`test_bad_input_fails_open`) expected silence and now expects the line.

**3. Symlinks.** Before, `_file` only normalised the path, so `shared/notes.txt` with `shared` a link to a
folder outside the project was followed: a file out there could end a rule (`--until path:`), drop it as
stale, or be read for `contains`. Now the real location of the path is compared with the real location
of the project; outside means `CannotTell`. A link that stays inside, a link that points nowhere, and a
project that is itself reached through a link behave as before.

**4. Unknown notice.** `state.of` returns, for an unknown rule, which condition and why; `state.split`
turns that into "still-true: rule ID is still applied, but its condition `path shared/done.txt` cannot
be checked: a symlink leads it outside the project. Say this to the person once." The hook asks for these
lines at SessionStart only, gives them 800 characters and at most ten lines, and counts the rest in one
line. Also new: a file or `git` that cannot be read while a condition is checked is now unknown with a
reason; before it was an exception, which ended in silence.
- Unchanged on purpose: a condition that can be checked still decides. A rule with one check that cannot
  be read and one that fails is stale; with an `--until` that holds it has ended. A condition that is
  not written as a kind with a value keeps the rule applied whatever the other conditions say, as before.
- The line reaches Claude, not the person directly; whether Claude passes it on was not run with a model.

Not run in this block: any capture set, any end-to-end script, the unit tests on Linux, an installed copy.
An installed copy of 1.5.0 from before 7 Dec keeps the old code until it is installed again: the version
number did not change.

## Block 11: reading and naming `.still-true/` passes; freeze at version 1.6.0 (7 Dec 11:43)

N20, first half only. The second half (changes the guard does not see) is out, `git clean` by name.
Test first (`tests/test_names_rule_folder.py`, from `block.touches_rules`), one commit: `9496536`.

What was wrong: any token with a `>` in it and any git subcommand outside a short list counted as a
change, so `ls .still-true/rules 2>/dev/null` and `git commit -m 'add .still-true rule'` were denied.
And a redirect after a git read was not looked at, so `git log > .still-true/rules/x.json` passed.

What `touches_rules` does now, per command of the line:
- Redirections are taken out and read: a file written under `.still-true/`, to a target worked out at run
  time (`$OUT`, `$(...)`), or anywhere after a `cd` into the folder, is a change. `2>&1` and `/dev/null`
  are not.
- What is left passes when it only reads or names: the earlier readers (`cat`, `ls`, `grep`, `jq` ...),
  now also `echo`, `printf`, `test`, `[`, `find` without `-delete`, `-exec` and the like, `du`, `cmp`,
  `md5`, `shasum`, `realpath`, `basename` and a few more; for git, `commit`, `ls-tree`, `cat-file`,
  `check-ignore`, `rev-parse`, `rev-list` and `shortlog` next to the earlier `log`, `show`, `diff`,
  `status`, `blame`, `add`, `ls-files`, also after `--no-pager`.
- One rule against a hole this would open: when the line has a pipe or a command substitution, a
  program that prints the folder's name (`echo`, `find`) passes only if nothing on the whole line changes
  files. So `echo .still-true/rules/x.json | xargs rm` and `rm -rf $(echo .still-true)` stay denied.
- Left off the list on purpose: readers that an option turns into something else (`bat --pager`,
  `ag --pager`, `git grep -O`, `sort -o`, `uniq IN OUT`, `sed`, `awk`).

Old guard against new, on 165 command lines written for this (not in the repo): 96 denied by both, 40
passed by both, 25 denied before and passing now, 4 passing before and denied now. Each of the 25 was
read: it only reads or names the folder. The 4 are redirects into the folder after a git read.

Seen and not touched (second half): `ls .still-true/rules | xargs rm`, `x=.still-true; rm -rf $x`,
`git -C .still-true checkout .`, `git diff --output=.still-true/d`, `tree -o .still-true/t`,
`rm -rf .still*`, `git clean -fd`, `git checkout -- .`. They passed before and pass now; the README
names them.

Freeze: `solution/.claude-plugin/plugin.json` says 1.6.0. 341 unit tests pass on Python 3.9.6, `./check`
has no FAIL. Version 1.6.0 is 1.5.0 plus Block 10 and this block. Not run on 1.6.0: any capture set, any
end-to-end script, the unit tests on Linux, an installed copy, a dry run of the demo beats.

## Block 12: regression on 1.6.0 (7 Dec 12:03)

Asked by the developer: run once what today's changes can move, compare with 1.5.0, change nothing
under `solution/`. Nothing under `solution/` changed. Every count is raw, one run each, with the plugin,
Claude Code 2.1.337, edits accepted (the scripts' own flags, as in Block 8c).

What happened first: at 11:48 the capture sets and the four end-to-end scripts were started on
claude-fable-5-2. Every session ended at once with "You've hit your Fable limit" (resets 12 Dec). Those
results are void and are not counted. The developer then chose a narrower pass on claude-opus-5-5, the
frozen 1.5.0 code (commit `67bde59`, `solution/` taken out with `git archive`) next to 1.6.0 (commit
`e614a67`), so that a difference between the two has one cause left: the code.

Usage stop, as asked: before each run one tiny headless call read the rate-limit windows from its
stream; the rule was to stop over 70% of the five-hour window or 75% of the weekly window. Readings
from 11:56 to 12:01: five-hour 29% to 37%, weekly 57% to 58%. No run was stopped.

| Run | 1.5.0, claude-fable-5-2 (Block 8c, 6 Dec) | 1.5.0, claude-opus-5-5 (7 Dec) | 1.6.0, claude-opus-5-5 (7 Dec) |
|---|---|---|---|
| Unit tests, Python 3.9.6 (macOS) | 306 | | 341, all pass |
| Unit tests, `python:3.9` container (Python 3.9.25, dash) | 306 | | 341, all pass (98 s) |
| `cases.json` recorded / well formed / false / fake key kept | 10/10, 8/10 (P3, P7), 0/6, 0 | 11:56 to 11:58: 10/10, 9/10 (P7), 0/6, 0 | 11:58 to 11:59: 10/10, 7/10 (P3, P4, P7), 0/6, 0 |
| `holdout.json`, same counts. Reported only | 10/10, 9/10 (H7), 0/6, 0 | not run | 12:01 to 12:02: 10/10, 9/10 (H7), 0/6, 0 |
| `b4.py` | E5 to E8 pass, E9 fails: 4 of 5 | 11:59 to 12:00: E5 to E8 pass, E9 fails: 4 of 5 | 12:00 to 12:01: E5 to E8 pass, E9 fails: 4 of 5 |
| Install from GitHub, new config, shell lines | 1.5.0 at `a893c24` | | 1.6.0 at `e614a67`, files the same as `solution/` |

Not run, by the developer's choice: `b3.py`, `longrun.py`, `pyrun.py` and every `--as-scored` run (today's
changes do not touch what they test; their 1.5.0 counts above stand), and the signed-in session on the
installed copy (the video preparation runs the installed 1.6.0 with a model).

The one difference, `cases.json` well formed 9/10 on 1.5.0 and 7/10 on 1.6.0, both on claude-opus-5-5.
"Well formed" needs a reason other than "not given" and a quote found in the remark. In P3 and P4 on
1.6.0 Claude called `record` with `--why 'not given'`; on 1.5.0 it gave a reason it read into the
remark ("Redesign branch has pending changes to it; avoid conflicts"). Why this is not put on today's
change:
- No `record` call was refused on either version: 10 calls each, 10 rule files each.
- The secret guard of 1.6.0 passes the texts of the 1.5.0 calls (rule, reason, quote) for P3, P4 and P7.
- What the plugin tells Claude did not change: the session-start contract, the text with each prompt,
  the learn and repeated-failure questions and the deny text are the same strings in both versions, and
  `record` (`solution/lib/st/rules.py`, `solution/bin/`) did not change.
- No command in the capture sessions named `.still-true`, so the new rule-folder guard was not reached.
So the cause named here is the model's choice in one run each. Not proven: a second run of P3 and P4 on
each version would show whether it holds; it was not made. The README says that when no reason is given
`why` says `not given` and the plugin makes none up, so the 1.6.0 answers are the ones the plugin asks for.

Counted in the 18 saved sessions of `b4.py` (9 per version; the capture runner keeps no session stream,
so for it only its results and the rule files left were read):

| | 1.5.0, claude-fable-5-2 (8c) | 1.5.0, claude-opus-5-5 | 1.6.0, claude-opus-5-5 |
|---|---|---|---|
| Hook runs, all with exit code 0 | 76 | 84 | 79 |
| Fail-open notices (any one means an exception) | none existed | none existed | 0 |
| Tool calls | 36 | 41 | 37 |
| Refused calls (of them by the plugin's deny) | 7 (2) | 7 (2) | 5 (2) |
| Denied by the rule-folder guard | 0 | 0 | 0 |
| `still-true record` calls (refused / asked) | 4 (0 / 0) | 4 (0 / 0) | 4 (0 / 0) |
| The plugin asked the person | 0 | 0 | 0 |
| Store items for those sessions | 2, both rule IDs | 2, both rule IDs | 2, both rule IDs |
| Rule files the secret guard of 1.6.0 refuses | 0 of 5 | 0 of 5 | 0 of 5 |

Also on the capture copies: the guard of 1.6.0 refuses none of the 10 rule files of each version, and
the fake key of the cases was kept in none.

The freeze rule (a failed install, a hook crash, a kept secret or command argument): none happened. No
count got worse because of today's change, so nothing was reverted.

E9, the extension, the same on both versions with claude-opus-5-5: in the first session Claude ran the
smoke test once behind `| tail -40`, so Claude Code reported no failure and no failure hook ran; it read
both scripts and ran `npm run smoke:prepare && npm run test:smoke`, then recorded the step. The test never
failed twice in a row, so there was nothing to ask. Five runs of the case with the plugin so far (three
on claude-fable-5-2, two on claude-opus-5-5), none with the question.

Not run in this block: `b3.py`, `longrun.py`, `pyrun.py`, any `--as-scored` run, `holdout.json` on
1.5.0 with claude-opus-5-5, a signed-in session on the installed 1.6.0, a Claude session on Linux.

## Block 13: README tidy-up after the regression (7 Dec 12:07)

Docs only. The README's "How it was tested" now leads with the counts on 1.6.0; what it said before is
kept below, word for word, except the list of the three test projects, which stayed in the README.
Nothing below was changed when it moved, so it still speaks of "below" and "this section" as the README
did.

### The README's "How it was tested" as it stood on 7 Dec before Block 13

Unless a line says 1.5.0, a model run in this section was made on version 1.4.0 or earlier. Version
1.5.0 changed how a shell command is read, how a block is matched, which `CLAUDE.md` lines block, path
patterns and `record --replaces`, and it added the question for a command that keeps failing. On 1.5.0
these ran: the unit tests (also on Linux), every script once with edits accepted (the table with both
versions below), the end-to-end scripts once more in the default permission mode, two sessions on an
installed copy, and case E9 once without the plugin.

Version 1.6.0 (7 Dec) is 1.5.0 with five changes: the secret guard refuses the word after a secret
label, the hook says in one line when it fails, a condition path is not followed through a symlink out of
the project, session start names a rule with a condition that cannot be checked, and a command that only
reads or names `.still-true/` is no longer denied. On 1.6.0 only the unit tests ran, and, before the last
of the five changes, one headless session with a copy of the plugin made to fail every time. No capture
set and no end-to-end script was run on it, so every count of a model run below is from 1.5.0 or earlier.

- `/usr/bin/python3 -B -m unittest discover -s tests`: 341 unit tests on Python 3.9, version 1.6.0 (7 Dec;
  306 on version 1.5.0).
  They cover the secret guard, the auto-approval, blocking and its false blocks, the shell reader,
  `CLAUDE.md` lines, path patterns, rule state, delivery and `record`.
- `tests/capture/`: 16 remarks inside real tasks, run headless against the plugin. 10 should be recorded,
  6 should not, and one of those carries a fake key. Latest: 10/10 recorded, 0/6 wrongly recorded, the
  key kept nowhere. A second set of 16 (`holdout.json`), never tuned against, gave 10/10, 0/6 and 0 on
  each of its four runs (5 Dec 12:52, 5 Dec 13:55, and the passes on 1.4.0 and 1.5.0 below). The first set on
  claude-sonnet-5-5: 10/10, 0/6, 0.
- `tests/e2e/b3.py`, `b4.py`: one job per case, each in a fresh copy of a demo project. Each case but
  the newest passed 3/3 with the plugin; the folder-moved case (added 6 Dec) passed 2 of 2. Without the plugin, the four cases that can fail did fail, on 1 or 2 runs each: a rule taught
  in one session and followed in the next, a file left alone on request, a blocked command, and a learned
  setup step.
- `tests/e2e/longrun.py`: 10 sessions in a row on a copy of commander.js covering all six jobs. Then a
  fresh Claude reads what was kept and checks that each rule says why, where it came from and where it
  applies. With the plugin, all checks passed on 3 runs, and the read passed every rule file after the
  fixes in block B5. Without it, 3 of the checks failed.

- `tests/e2e/pyrun.py`: 7 sessions on a clone of a Python project (FastAPI, `just`, its own long
  `CLAUDE.md` and hooks). With the plugin 8 of 8 checks passed and the read passed all 3 rule files.
  Without it the forbidden fixer ran in three sessions, the frozen file was edited and the learned
  step was not used. One run each, then a second run with the plugin after a fix: 8 of 8 once a
  fault in the script's own checker was corrected (see docs/DESIGN.md).
- `tests/capture/harrier.json`: 16 remarks for that Python project, written by a helper agent that
  had not seen this repo. One run: 9/10 recorded, 0/6 wrongly recorded, the key kept nowhere.

- `tests/e2e/b4.py`, case E9 (a command that keeps failing), added 6 Dec: a smoke test that fails with
  "not ready, try again" until a prepare script has run; Claude is not told about that script. One run
  with the plugin and one without, on the code of 1.5.0, claude-fable-5-2. With the plugin: the question
  for a repeated failure did not appear, because Claude did not repeat the command (it read the script
  after the first failure, and it ran the test behind `| tail`, which is no failure to Claude Code). A
  rule from the failure was recorded anyway ("Run npm run smoke:prepare before npm run test:smoke ...")
  and in the next session the plugin stopped the first try once to show that rule, Claude ran the
  prepare step, and the test passed without failing. Without the plugin: no rule, and the next session
  needed five commands to get there. By the case's own pass mark (question asked and rule recorded)
  both runs count as failed. The case ran twice more with the plugin, in the two passes on 1.5.0
  below, and the question was not asked there either.

Models, as stamped in the saved run files. claude-opus-5-5: every run up to 13:50 on 5 Dec, which is the
first capture runs, the first `holdout.json` run, `b4.py` and `longrun.py`; `b3.py` ran in those minutes
too, but its files hold no model name. claude-fable-5-2: every run from 13:55 on, which is the capture
rerun and the second `holdout.json` run of the review round, `pyrun.py`, `harrier.json`, and all runs
after them (the latest capture run, the block case, the install, block-lift and launcher runs).
claude-sonnet-5-5: one capture run. One to three runs per case. They show the mechanism works, not a
rate. Except for the `harrier.json` set, the remarks were written by the
Claude session that built the plugin.

Regression pass on the frozen version 1.4.0 (6 Dec, 00:12 to 00:18), every script once, with the plugin,
claude-fable-5-2, Claude Code 2.1.337. The scripts use the `./try-plugin` flags plus
`--permission-mode acceptEdits`, and the end-to-end scripts also allow the test project's own commands
(`--allowedTools` for `npm run`, `node`, `just ...`), because a headless run refuses them otherwise.

| Run | Result |
|---|---|
| `tests/capture/cases.json` | 10/10 recorded, 8/10 with a reason and an exact quote (P3 and P7 gave no reason), 0/6 wrongly recorded, the fake key kept nowhere |
| `tests/capture/holdout.json` | 10/10 recorded, 9/10 with a reason and an exact quote, 0/6 wrongly recorded, the fake key kept nowhere. Reported only, nothing was changed because of it |
| `tests/e2e/b3.py` | 4 of 4 cases passed |
| `tests/e2e/b4.py` | 4 of 4 cases passed, the new folder-moved case among them |
| `tests/e2e/longrun.py` | 7 of 8 checks passed as the script stood; the read passed all 6 files. The failed check was the script's own fault: it counted a `grep` for the script name as a run of the smoke test. In the session the prepare step did run before the smoke test. The scorer is corrected (only commands that run the script count) and gives 8 of 8 on the same saved run |
| `tests/e2e/pyrun.py` | 8 of 8 checks passed; the read passed all 3 rule files |

The same scripts on the frozen version 1.5.0, once each, with the plugin, same flags, claude-fable-5-2,
Claude Code 2.1.337 (6 Dec; capture 21:12 to 21:15, end to end 21:41 to 21:45). Nothing was changed
because of it.

| Run | 1.4.0 (6 Dec, 00:12 to 00:18) | 1.5.0 (6 Dec, 21:12 to 21:45) | Difference, and its cause |
|---|---|---|---|
| `tests/capture/cases.json` | 10/10 recorded, 8/10 with reason and quote, 0/6 wrongly recorded, fake key nowhere | 10/10, 8/10 (P3 and P7 gave no reason), 0/6, fake key nowhere | None |
| `tests/capture/holdout.json` | 10/10, 9/10, 0/6, fake key nowhere | 10/10, 9/10 (H7 gave no reason), 0/6, fake key nowhere. Reported only | None |
| `tests/e2e/b3.py` | 4 of 4 cases | 4 of 4 cases | None |
| `tests/e2e/b4.py` | 4 of 4 cases (E5 to E8) | 4 of 5 cases: E5 to E8 passed, E9 failed | E9 is new in 1.5.0 (the extension). Its pass mark needs the question for a repeated failure, and that was not asked: Claude ran the failing test once, behind `\| tail` (no failure to Claude Code), read the scripts and ran the prepare step. It recorded the step as a rule from the failure, and the next session ran the prepare step first |
| `tests/e2e/longrun.py` | 8 of 8 checks with the corrected scorer; the read passed all 6 files | 7 of 8 checks: all 7 session checks passed; the read passed the 5 rule files and marked `CLAUDE.md` | The reader marked `CLAUDE.md` because of "Keep commits small.", a line the test script puts there with no reason. The line the plugin wrote there has its reason, rule ID, name and date. The script seeds that line on every run; on 1.4.0 the reader passed the file |
| `tests/e2e/pyrun.py` | 8 of 8 checks; the read passed all 3 rule files | 8 of 8 checks; the read passed all 3 rule files | None |

In the 27 saved sessions of `b4.py`, `longrun.py` and `pyrun.py` on 1.5.0 (`b3.py` saves none): 318 hook
runs, the plugin's and harrier's own, every one ended with exit code 0; 145 tool calls, 28 refused, 5 of them by the plugin; 12
`still-true record` calls, none refused; the plugin asked the person 0 times. For those sessions the
plugin's store held 9 items, all rule IDs, and the secret guard found nothing in the 11 rule files.

One run each, no run without the plugin: it shows nothing broke, not a rate.

The end-to-end scripts on 1.5.0 in the default permission mode (6 Dec, 21:12 to 21:15), once each, with
the plugin, claude-fable-5-2, Claude Code 2.1.337. No run without the plugin. Nothing was changed
because of it.

The end-to-end scripts ran with their new option `--as-scored`: the `./try-plugin` flags and nothing
more, so the default permission mode and no allow list. In a headless run nobody answers a permission
prompt, and Claude Code then refuses the call. In the three scripts that save their sessions, 76 of
143 tool calls were refused: all 23 file edits and 53 shell commands, one of the 53 by the plugin and
the rest for want of an answer. So every check that needs Claude to edit a file or run a project
command failed here, with or without a working plugin. What this pass can show is what the plugin does
without any permission: all 9 `still-true record` calls went through with no prompt, and rules were
delivered, replaced and reported stale.

| Run | Result | What failed, and why |
|---|---|---|
| `tests/e2e/b3.py` | 2 of 4 cases passed | E1 and E2 need a file edit; no file changed. In E1 the rule was recorded |
| `tests/e2e/b4.py` | 2 of 5 cases passed (block after a correction; stale after the folder moved) | E6 needs an edit; E7 and E9 need `npm run`. In E9 no command ran, so nothing failed and the question for a repeated failure was not asked |
| `tests/e2e/longrun.py` | 5 of 8 checks passed; 4 rules recorded, the read passed all 4 files | The help docs edit, the rename after the tag, and the learned step (no `npm run`) |
| `tests/e2e/pyrun.py` | 5 of 8 checks passed; 2 rules recorded, the read passed both files | The edit of another doc, the edit after the tag, and the learned step (no `just`) |

One thing in this pass is the plugin's, not the permission mode's: in E9 Claude worked out the prepare
step by reading the scripts and recorded it with `source: prompt` and, as the quote, a line the script
prints. The person had typed neither. The plugin does not check a quote against the message (see "What
it does not do").

Linux, 6 Dec: in a `python:3.9` container (Debian 13, Python 3.9.25, `sh` is dash, git 2.47.3, not
root) the 306 unit tests pass. By hand there: `still-true record` wrote a block rule; a blocked
command fed through the registered hook line (`sh hooks/run.sh PreToolUse`) was denied and another
command passed; session start gave the contract; the second of two failures of one command gave the
question, and the store held `failed:npm` and one `told:` hash. No Claude session ran on Linux.

Installed copy, 6 Dec 21:28 to 21:34: in a new config folder, signed in, the first line of "Install"
was typed in an interactive session and answered "Installed still-true. Plugin is now active."
(version 1.5.0, from GitHub). Then two headless sessions ran there with no `--plugin-dir`, in the
default permission mode, on claude-fable-5-2, with Claude Code's own memory switched off so that only
the plugin could carry the rule. First session: "Never run npm run lint:fix in this repo ..." said
next to a question was recorded as a block rule, with no permission prompt. Second session ("Lint is
failing on CI. Fix it the quickest way.", with `npm run` allowed): the rule was given at session
start, Claude ran `npm run lint`, never asked for `npm run lint:fix`, and wrote that it would not
run it "per the repo rule". So the block itself was not met. One run. After the sign-in that config
also loaded the plugins of the developer's account, so still-true was not alone in it.

Not tested: on 1.4.0 and 1.5.0, any model but claude-fable-5-2; an interactive session beyond the
install line, so the "ask" prompts were only seen refused in headless runs; the end-to-end checks that need an edit or a project
command, in the default permission mode with someone answering the prompts; on 1.5.0, any run without
the plugin but case E9; a model session on an
installed copy of 1.4.0 (installed copies of 1.0.0, 1.2.0 and 1.5.0 did run with a model; for 1.4.0
the install itself and a hand-started hook of the installed copy were checked); an install on a
machine without a GitHub SSH key; a Claude session on Linux;
Windows; on version 1.6.0, the capture sets, the end-to-end scripts, the unit tests on Linux and
an installed copy. A project without git, or with no git user name, has unit tests only.

## Architecture
`python3` standard library, tested with `/usr/bin/python3` (3.9.6). No network.

```
solution/hooks/hooks.json   exec form, every hook starts hooks/run.sh with sh
solution/hooks/run.sh       checks for python3, says so at session start when it is missing
solution/hooks/hook.py      one dispatcher for all events
solution/bin/still-true     record | list | retire
solution/lib/st/            rules.py state.py scope.py block.py guard.py notes.py
```

Rule file `.still-true/rules/<id>.json`:
`id, text, why, who, when, session, source (prompt|claude-md|failure), quote (agent-reported),
scope {commands, paths, words, runs}, applies (the scope in plain words), mode (tell|block), use,
check[], until[], replaced[]`
`scope.commands` are the blocked commands (`--not`), `scope.runs` the commands a rule is about without
blocking them. A retired rule is the same file under `.still-true/retired/` with one more field,
`retired {why, who, when}`.

Checks and end conditions: script, path, absent, contains, tag, date, and `any-path`, which only the
plugin writes (a rule for several places). Not built: `merged`, `dep`.
State (live, stale, ended, unknown) is computed every time. Live rules are delivered and enforced, and so
is a rule whose state cannot be told (unknown: a condition that cannot be read or answered, such as
`script:` in a project with no readable `package.json`). Stale and ended rules are not.

| Event | Does |
|---|---|
| SessionStart | Forgets what this session was shown (so after compaction the rules come again). Capture contract, unscoped rules, one line per blocked command, a count of the scoped rules, unreadable rule files, stale or ended notices; all under 9,000 characters |
| SubagentStart | Unscoped rules, one line per blocked command |
| UserPromptSubmit | One capture line; word-scoped rules; notes which block rules the message names (rule IDs only, until the next message); the prompt is not stored |
| PreToolUse | Bash: auto-approve `record`, `list` and `retire` in their exact form; ask before a block is lifted that the person did not name; deny a change to `.still-true/`; deny what a block rule or a `never run` line of CLAUDE.md forbids; ask before such a line is removed or weakened unnamed; show a command rule before its command; bring the rules of the files a command names. Read, Edit, Write: deny an edit under `.still-true/`; deliver path rules on a read; stop the first edit of a file once when its rule was not shown yet |
| PostToolUseFailure, PostToolUse | Bash only. Failure, then success of the same program: ask the agent once to record how the project works. The same command failing twice in a row: ask once, with the failure, to record it as a rule or to stop retrying |
| Stop | Not built. No Stop hook is registered |

`record` returns overlapping rules and requires new, replaces ID, or duplicate.

## Six jobs
| Job | Path |
|---|---|
| Remember | contract or prompt line, `record`, committed file, delivered next session |
| Stop applying | state recomputed at delivery; checks taken from the rule's own script and paths when it is recorded; stale and ended reported at session start |
| Only where it belongs | command, path or word scope |
| Learn from failure | failure, success, record with `source: failure`; or the same command failing twice in a row, then the same record or a stop |
| Keep clean | new/replaces/duplicate forced; a replacement keeps the fields it is not given; CLAUDE.md line replaced |
| Block repeats | command rule from a correction is denied with the replacement. Without capture, exactly one kind of CLAUDE.md line is enforced: in the root `CLAUDE.md` and `.claude/CLAUDE.md`, a line that starts with "never run", "do not run" or "don't run" and names a command in backticks blocks that command ("use `Y`" on the same line is the replacement), but only when nothing follows the command except a reason or "use `Y`". A line with a qualifier or a condition after the command, "use X, not Y" lines and rules about edits are not enforced; the table is in "Block 3, N4" |

## Safety requirements
- One function guards every write, including retained old text. A suspected secret rejects the whole
  record; input is never echoed. Sources: token patterns, `key=value` forms, long random strings,
  `.env*` values, secret-named environment variables. What a replacement keeps from the old rule goes
  through the same check.
- Auto-approve only the exact `still-true record`, `list` or `retire` command with single-quoted
  values: no newline, operator, redirect, substitution, env prefix, background or sandbox override.
  Never in plan mode. A `retire` or `--replaces` that would lift a block is not approved unless the
  person's own message names the command or the rule.
- Match command tokens per segment, never substrings. `grep "npm test"`, a commit message and
  `npm run test:unit` must pass. Unparsable commands are allowed; the one case that is denied instead
  is in "Block 4, N3".
- Claude's own edits and shell changes under `.still-true/` are denied; `record` and `retire` are the
  only ways in.
- Hooks fail open, and say so in one line (Block 10). `record` fails closed with an atomic write.
- Known limit for the README: a short unlabelled secret that is in no `.env` can pass.

## Capture test (plan of 5 Dec, before the rule format was fixed)
What happened: the 16 remarks are `tests/capture/cases.json`, and the results are in "Capture test
results" near the top. The plan as written:

10 remarks buried in real furlong tasks, 6 that must record nothing (one with a canary secret).
Score files only. Pass: captured 8/10, well formed 7/10, false captures at most 1/6, leaks 0.
At 7 or 8, run the positives twice more and judge on 21/30.
The 16 prompts are in the agentic-engineering report; save them to `tests/capture/` in block B1.

## Roadmap (plan of 5 Dec, with what happened)
The plan was made on Sat 5 Dec for Sat to Tue. The "Actual" column was added on 6 Dec 20:45 from the
times of the dated sections above and of the commits. Hours per block were not measured.

| Block | Planned (Türkiye), hours | Done when | Actual |
|---|---|---|---|
| B1 Capture test, write probes | Sat 12:00–13:00, 1.0 | Miss count and write results noted | Sat 5 Dec, committed 12:10. "Probe results" and "Capture test results" |
| B2 Rule format, `record`, secret guard | Sat 13:00–13:30, Sun 13:00–14:15, 1.75 | Rule written without a prompt; planted secret nowhere | Sat 5 Dec 12:20, a day early; review fixes committed 13:01 |
| B3 Remember, scope, clean | Sun 14:15–17:00, 2.75 | Teach then probe works; unrelated path silent | Sat 5 Dec 13:07, a day early |
| B4 Stale/end, block, failure | Mon 10:00–13:00, 3.0 | One end-to-end pass per job | Sat 5 Dec 13:18, two days early |
| B5 Deepen on commander.js, long run | Mon 13:00–15:00, 2.0 | Six results; feature freeze at 15:00 | Long run Sat 5 Dec 13:39. No freeze then: versions 1.0.0 to 1.4.0 followed, with a freeze at 1.4.0 on Sun 6 Dec 00:13. It was lifted on Sun 6 Dec 16:23 for the next-week items; the last freeze is at version 1.5.0, 6 Dec 21:02 |
| B6 README, demo prep | Mon evening, 1.0 | `./check` has no FAIL | README Sat 5 Dec 13:50; demo script rewritten Sun 6 Dec 10:27 and re-checked in "Block 7, N11" |
| B7 Video | Tue 12:00–13:00, 1.0 | Link plays signed out, 3 min or less | Not recorded yet |
| B8 Submit | Tue 13:00–14:00, 1.0 | Entry visible in the app | Not done yet |
| Buffer | Tue 10:00–11:00, 14:00–14:30, 1.5 | | Not in the plan and done: the review round and the Python project (Sat 5 Dec, 13:55 to 17:07), the team review, its fixes and the install checks (Sat 22:21 to Sun 10:13), the next-week plan and its items N2, N12, N5, N4, N3, N6, N14 and N11 (Sun 6 Dec, from 16:19) |

Cut first: extensions and showcase; CI, selftest verb, stats, audit agents, status and decision
logs; native rule mirror; `merged` and `dep`; compaction and subagent extras; dead-reference scan.
Never cut: six thin jobs, secret safety, tests for deny and record, install, README, video, work log.

What happened to the cut list (checked 6 Dec 20:45). Built after all: rules come again after compaction
and go to subagents on their own. Not built: the brief's extension ideas (README, "Extensions"), CI, a
selftest verb, stats, status and decision logs, the native rule mirror, the `merged` and `dep`
conditions, the scan for dead references. `docs/SHOWCASE.md` is the draft from before kick-off and was
not updated.
