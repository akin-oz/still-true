# If there were one more week

7 Dec 2026: written before the 6–7 Dec sprint. Since then N2, N3, N4, N5, N6, N12, N14, the ownership
answer (T5, now S16) and the fixes of Blocks 10–11 are done; see `docs/DESIGN.md`.

Written 6 Dec 2026 against HEAD `5c8f0b7` (plugin 1.4.0). A plan, not a record of work: nothing here is built.
Question put to the team: with 5 more working days, one person and Claude Code, what should still-true do next?

## How this was made

- Four helper agents, one per role file in `.claude/agents/` (platform, reliability, agentic, tpm), read only. The main session merged; it changed no code.
- Round one, each alone: re-check every finding of its own role from the team review of 5 Dec against HEAD, then propose up to 10 scored items. 37 items came back.
- Round two: each role scored the other roles' items, challenged scores it disagreed with and listed duplicates.
- Merge by the main session: 36 of the 37 items became 24 merged items; the 37th, the tpm's cut line, is this file itself. Each score is the median of every score given to the item or to the items merged into it (4 to 12 scores).
- Impact 1–5: how much the item raises hidden-scenario passes (70), the long run (20), the careful read (10), or real use. Effort in points: 1 = under 2 h, 2 = half a day, 3 = 1 day, 5 = 2–3 days, 8 = a week. Ratio = impact / effort; on a tie the item with more risk comes first.
- For the running total, points were turned into days as 1 = 0.25, 2 = 0.5, 3 = 1, 5 = 2.5, 8 = 5, in a straight line between those.
- Not done for this plan: no Claude session was started, no capture or end-to-end run, `tests/capture/holdout.json` was not opened. Every claim about how Claude would behave is an assumption.

## Ranked backlog

| Rank | ID | Title | Type | Impact | Effort | Ratio | Confidence | Source IDs | Why |
|---|---|---|---|---|---|---|---|---|---|
| 1 | N2 | Session-start text stays under the 10,000-character cap | debt | 3 | 1 | 3.00 | partly verified: the cap is in the hooks docs page; three role probes gave 10,775 to 12,897 characters, the main session's probe with shorter texts gave 8,008. Not seen in a run | PL-4 | Over the cap Claude gets a 2,000-character preview: the contract and almost no rule. Hurts the long run. |
| 2 | N1 | Run every case the organisers' way: default permission mode, no allow list | test | 5 | 2 | 2.50 | verified: every end-to-end script adds both options. What the counts will be: assumed | TP-2; T-M2 | It is the scored condition; every end-to-end script adds acceptEdits and an allow list today. |
| 3 | N12 | Clear `who` when git has no name; test a project without git | debt | 2 | 1 | 2.00 | verified: code read by two roles | TP-7; T6 | The careful read checks where a rule came from. |
| 4 | N7 | Run 1.4.0 where it never ran: Linux, a fresh install, an interactive session, CI | packaging | 4 | 2 | 2.00 | verified that it was never run. Linux behaviour: assumed | PL-1, TP-3, RE-9; P9, P11, R12, T1, T3 | "Installs and runs" is must-pass; Linux and the permission questions have never been seen. |
| 5 | N3 | Deny matching: bare-tool bans, replacement variants, missed command forms | debt | 3.5 | 2 | 1.75 | verified: main session and three roles ran the matcher on these forms | RE-1, PL-8; P-M1, R2, R7 | A ban on `npm` denies `pnpm test`; a variant of the replacement is denied by its own rule; nine forms get past. |
| 6 | N4 | CLAUDE.md `never run` lines: decision table first, then enforce only unqualified lines | debt | 3.5 | 2 | 1.75 | verified for the false blocks (main session probe). Which wordings scenarios use: assumed | RE-2, TP-5; T2 | "Never run `npm test` in watch mode." blocks every test run. A false block can fail an unrelated try. |
| 7 | N14 | `--replaces` keeps what it is not given | debt | 3 | 2 | 1.50 | verified: code read by one role, not re-run by the main session | AG-6; A6, A7 | A reworded rule silently loses its folder or end condition. |
| 8 | N22 | End conditions beyond a tag: merged branch, tag glob | feature | 3 | 2 | 1.50 | verified: `merged` is not a check kind (main session probe) | AG-3; A8 | "Until the redesign branch is merged" never ends today. |
| 9 | N6 | Path scope: brace globs, dot files, folder and glob commands | debt | 3 | 2 | 1.50 | verified: main session probe (brace split, `.env` in a sub-folder) | RE-7; R6, R8 | "Recorded" is printed and the rule is never delivered. |
| 10 | N10 | Video, submission text, extensions line, ownership answer for the Python test project | docs | 3 | 2 | 1.50 | verified: placeholders and the missing line were read | TP-9; T3, T5, T9, T10 | Required items; an incomplete entry is not scored. |
| 11 | N5 | Nothing typed is kept: shell reader for heredoc bodies, continuations and redirect words | debt | 3.5 | 2.5 | 1.40 | verified: main session and two roles ran the shell reader. Not run: a failing command through the hook | PL-3, RE-3; P-M2, P5, P6, R1, R5, R7, R8 | A heredoc body word can be stored as the failed program; a kept secret zeroes a try. Also false denies and a missed block. |
| | | **One week ends here** (running total 5.25 days; 4.5 days after rank 10) | | | | | | | |
| 12 | N11 | Docs say only what exists: ASSUMPTIONS, Roadmap actuals, DESIGN header and field list, README lines | docs | 2 | 1.5 | 1.33 | verified: lines listed by two roles | PL-9, TP-6; P10, T1, T7, T8 | Careful read; later sessions are told DESIGN wins. |
| 13 | N8 | Score the shape of what was recorded, on a new dev set per job | test | 4 | 3 | 1.33 | verified: the capture scorer checks one word and a reason, never scope or mode | AG-1; A12 | Shows which gaps happen in real runs and steers the feature items. Covers the first step of TP-4. |
| 14 | N9 | Repeat and model options for the end-to-end scripts; raw pass counts per case | test | 4 | 3 | 1.33 | verified: no repeat option, one to three runs per case | TP-1; T-M2, T4 | Scenarios are three tries each; today's evidence is one to three runs per case on one model. |
| 15 | N13 | Failure nudge when another program fixes it | feature | 2.5 | 2 | 1.25 | verified by a role's probe. That Claude then records well: assumed | AG-7; A10 | Learn job: npm fails, pnpm works, and nothing is asked today. |
| 16 | N15 | One contract revision: paths, words or runs; check against until; inferred reason | feature | 3 | 2.5 | 1.20 | assumed: the gaps are verified, that a new wording makes Claude choose right is not measured | AG-2; A5, A8, A9 | Word scope is never taught; two of ten captures give no reason. |
| 17 | N19 | A block for file edits | feature | 3.5 | 3 | 1.17 | partly verified: the stop-once mechanics were read. How often scenarios forbid an edit: assumed | PL-6, AG-5; A2, P3 | A rule about an edit is stopped once, then the repeat goes through. |
| 18 | N17 | One project root, one path spelling | debt | 3 | 3 | 1.00 | assumed: the code gap is verified (main session probe), the organisers' folder layout is not known | PL-2, RE-5; P2, R-M1, R10 | In a nested checkout or a folder without git, rules land in the wrong place or go silent. |
| 19 | N21 | Approval and keep-clean dead ends: apostrophes, .claude/CLAUDE.md, ended rules, comments | debt | 3 | 3 | 1.00 | partly verified: the dead ends were probed by two roles. How often Claude hits them: 0 unapproved `record` calls in the saved runs | PL-7, RE-8, AG-8; A-M1, A11, P-M3, P4, P8, R-M2, R11 | Headless, some lines cannot be replaced; outdated text stays findable over many sessions. |
| 20 | N16 | Secret guard, second pass, against an independent corpus | debt | 3 | 3 | 1.00 | verified: main session probe, three labelled secrets pass the shape check | RE-4; R1, R4 | Label-plus-word passwords and short env values still pass; a kept secret zeroes a try. |
| 21 | N18 | Staleness beyond package.json: just and make recipes, `--use`, older rules, CLAUDE.md references | feature | 4 | 4 | 1.00 | verified: only package.json is read. Value in hidden scenarios: assumed | PL-5, AG-4, TP-4; A1, P7, T-M2, T2 | "Know when a rule stops applying" on projects that are not npm. |
| 22 | N20 | Rule store integrity: guard both ways, lifts, hand edits | debt | 3 | 3 | 1.00 | verified: main session probe (a commit message naming the folder is denied, `git clean -fd` is not seen) | RE-6; R9 | Harmless commands naming the rules folder are denied; `git clean` removes untracked rules unseen. |
| 23 | N23 | One release routine: version bump, tests on 3.9, ./check, fresh-install check | packaging | 2 | 2 | 1.00 | verified: four versions in one day, no script | TP-8; T1, T4 | Four versions shipped in one day, each install checked by hand. |
| 24 | N24 | Long run at scale: 20 sessions, 50 rules, delivery order | test | 3 | 5 | 0.60 | verified by code read. No run at that size | AG-9; A-M3, A12 | The long run is 20 points and was measured at 10 sessions and 5 rules. |

All 24 items together come to about 18.6 days, so roughly a quarter of the backlog fits in the week.
Source IDs: `PL`, `RE`, `AG`, `TP` are the round-one items of the platform, reliability, agentic and tpm roles. `P`, `R`, `A`, `T` plus a number are findings of the 5 Dec review; `-M` marks an item from a role's "missed" list.

## Added after the plan

Added by the developer on 6 Dec 21:08, after the team's rounds. The team never scored this item, so it is not in
the table above and not in its totals. Nothing here is built, and the main session has not opened the repo.

**N25: sorrel as a fourth test project (test)**
- What: the developer's own public repo sorrel, a yarn-workspaces monorepo (`apps/web`, `services/api`,
  `packages/analytics`, `domain`, `shared`, `ui`) with no `CLAUDE.md` and its own `lint:fix` script. This is the
  developer's description.
- Why: none of the three test projects is a yarn-workspaces monorepo. It would check deny matching for
  `yarn workspace pkg X` (added in N3), path rules across packages (N6), and a session with no `CLAUDE.md` at all.
- Score: the developer's, not the team's. Impact 3, effort 3 (1 day). Unverified: the plugin has never run on it.
- First step: a capture set of 16 remarks for sorrel, written by a helper agent that has not seen this repo (the
  same way as `tests/capture/harrier.json`), and one end-to-end script in the style of `tests/e2e/pyrun.py`.
- It worked when: both run once with and once without the plugin, with raw counts in `docs/DESIGN.md`.
- Ownership: the developer's own, no client code or client data (`docs/ASSUMPTIONS.md`, S17).

## The top five: first step, and how we would know it worked

**1. N2: session-start text stays under the cap.**
- First step: a unit test that builds the session-start text for 100 rules and 20 stale notices with long texts, and asserts it stays under 9,000 characters.
- It worked when: the test passes, a cut list says how many rules were left out and names `still-true list`, and `tests/e2e/longrun.py` gives the same result as before.

**2. N1: run every case the organisers' way.**
- First step: one flag on the end-to-end scripts that drops `--permission-mode acceptEdits` and `--allowedTools`; run the block case (E5) and the learn case (E7) once each with it.
- It worked when: the default-mode counts stand next to the acceptEdits counts in `docs/DESIGN.md`, and each difference has a named cause.

**3. N12: a clear `who` when git has no name.**
- First step: a failing test in `tests/test_record.py` that records a rule in a project with no git user name, and one in a folder without git.
- It worked when: the rule file says in plain words who the rule came from instead of the word "user", and all unit tests pass.

**4. N7: run 1.4.0 where it never ran.**
- First step: a Linux container with `dash` as `sh` and Python 3.9: the unit tests, then one hook event fed by hand. Then a new signed-in config: install from GitHub, one session records a rule, a second session follows it, with no `--plugin-dir`.
- It worked when: all unit tests pass there, both sessions are in `docs/DESIGN.md` with date and version, and a person has seen and answered one "ask" prompt.

**5. N3: deny matching.**
- First step: failing tests first: a ban on a bare tool (`npm`) matches only that tool as typed; a command that starts with the first word of the replacement passes; the missed forms (`xargs`, `find -exec`, `npm --prefix`, `yarn workspace`, a backslash-newline) go into `tests/test_forms.py`.
- It worked when: the new tests pass, `grep`, `echo` and a commit message that mention the command still pass, and `b4.py` E5 passes once.

## Where the roles disagreed

**What to do first: measure or fix.** The tpm wants the plugin kept frozen until N1 and N9 give counts, and the feature items chosen from those counts. The reliability and agentic roles want the freeze lifted now, because several faults are confirmed without any run (N3, N4, N5). The ranking leans to the tpm on N1 and to the others on N3 and N4; it is the median, not an agreement.

**Narrow or widen blocking.** N4 makes fewer `CLAUDE.md` lines block; N3 makes more command forms block. The tpm says the developer must pick one direction before either is built. The reliability role's view: both are right, because the first removes false blocks and the second removes misses, and a false block costs more than a miss.

**Effort of the bundled items.** The largest spread in the scores.

| Item | Author said | Others said | Their reason |
|---|---|---|---|
| N18, staleness beyond package.json | 3 (agentic) | 5 (platform, reliability, tpm) | Four separate mechanisms, each able to drop a live rule |
| N24, long run at scale | 3 (agentic) | 5 (platform, reliability, tpm) | About 120 headless sessions and a new test project |
| N21, keep-clean part | 3 (agentic) | 5 (platform, reliability), 3 (tpm) | Moving ended rules would be the first time a hook writes into the project |
| N19, block for file edits | 3 (platform, agentic) | 5 (reliability) | The shell side rests on a file-name reader that misses folders, globs and `x>>file` |
| N9, repeat runs | 3 (tpm) | 5 (reliability) | 8 cases, 8 runs, 2 models is 128 sessions, and each case below 5 of 5 needs a cause |
| N15, contract revision | 2 (agentic) | 3 (platform, reliability) | Its own pass mark needs the capture cases three times |
| N13, failure nudge | 1 (agentic) | 2 (platform, reliability, tpm) | Needs a new test project and three runs |
| N4, the decision table half | 3 (tpm) | 2 (platform, reliability, agentic) | No plugin code changes; the parser and matcher are plain functions |

**N2, how much it matters.** Impact from 2 (tpm) to 4 (agentic). The roles' probes put the text over the cap with 40 rules and 10 to 12 long notices; the main session's probe with shorter texts stayed under it at 8,008. Nobody has seen it happen in a run.

**N13, is the nudge worth it.** Impact from 2 to 4. The tpm sees a missed "wrong tool" lesson. The platform role points out that, as specified, a failed build followed by `git status` would fire the nudge. The reliability role says it pulls against a quieter learn job (RE-8).

**N14, half of it is refused.** The agentic role also wanted `record` to refuse a replacement that its own ban matches. The reliability role showed this would refuse every wrapping replacement (`uv run X` for a ban on `X`), which a shipped test says must pass. The merged item keeps only "`--replaces` keeps what it is not given".

**N22, a `merged` end condition.** The agentic role proposes it. The reliability role scores its risk at 3: "ancestor of HEAD" is true for a branch just created, so the rule would end the moment it is recorded. The tpm keeps it cut unless a new dev set written by a helper uses merge wording.

**N17, which folder is the project.** The platform role wants the session folder, with the git top level as fallback. The reliability role warns that changing the root orphans rules recorded under the old one. The tpm says the organisers' folder layout decides it and nobody has asked them.

**N21, is there anything to fix.** The platform role counted the saved regression runs: 36 of 47 `still-true` commands fit the approval pattern and none of the 11 misses was a `record`. So the approval half may need nothing; the agentic role still scores it 3.

**What counts as a duplicate.** Where the main session did not merge the way the roles' lists said, and why:
- `PL-3`, `RE-3`, `RE-4` were called one item by three roles. Kept as two (N5 and N16): one is the shell reader, the other is the secret guard with a new corpus, and merging them would have hidden two to three days of work behind one median.
- `PL-4` and `AG-9` were called duplicates by all four. Kept apart (N2 and N24): one is a two-hour fix, the other a multi-day measurement whose first unit test is the fix.
- `TP-4` was listed with both `AG-1` and the staleness items. It is counted in N18; its first step, scoring scope at capture, is N8.
- The tpm would also merge `TP-2` into N7 and `RE-9` into N23. Kept as the other roles had them.

**One claim two roles reported differently, settled by the main session.** A plain `ls` of the rules folder passes; the same command with `2>/dev/null` is denied. Both reports were right about the command each had tried.

## Raised in round two, not scored

These came up while the roles checked each other. No role scored them, so they are not ranked.
- A failure hidden by a pipe: in the saved runs 10 of 32 runner commands were piped to `tail` or `head`. If the pipe ends with success no failure event fires, and neither N5 nor N13 reaches it. Not checked: how the Bash tool reports a piped failure.
- Time on a large repository: the secret guard walks the whole tree and the script check walks four levels on every event. A hook past its 10-second limit is skipped, block included. Measured only on this small repo (63 ms per hook start).
- A live session through compaction or with a subagent: redelivery there rests on unit tests only.
- What the organisers' harness does (shared working copy or not, git state, who answers prompts). It decides N1 and N17.

## Two items that concern the version handed in

Not next week's question, but found while planning, and confirmed by the main session with read-only calls:
- N5: the function that names "the program that failed" can return a word from a heredoc body. If such a command fails, that word is kept in the plugin's per-session store. The README says no command argument is kept there. Not run: a failing command through the hook.
- N4: a `CLAUDE.md` line with a qualifier after the command and none of the listed condition words, such as "Never run `npm test` in watch mode.", blocks every `npm test`, `pnpm test` and `yarn test`.

The plugin is frozen at 1.4.0. Whether either reopens it before the deadline is the developer's decision.

## Open decisions for the developer

The roles asked 19 questions; these five decide the most. Each default says whose it is.
1. Does the freeze lift for N5 and N4 before the deadline? Default (the main session's, between the tpm's "only after the counts" and the reliability role's "yes"): yes for N5 (tests first, one version bump, install check); N4 only with the decision table first.
2. A `CLAUDE.md` line with words after the command ("in watch mode", "on prod"): block, or leave to Claude? Default (reliability): leave to Claude unless the rest is a reason or "use `Y`".
3. Should a ban on a bare tool (`npm`) also stop scripts run through `pnpm`, `yarn` or `bun`? Default (reliability): no, only that tool as typed.
4. May a block cover file edits? Default (agentic, platform): yes, only when the person says never or do not edit, lifted the same way as a command block.
5. Is the project the session folder or the git top level? Default (tpm): ask the organisers how scenario folders are laid out before changing anything. The platform role's default is the session folder, with the git top level as fallback.

## Left out on purpose

The tpm and the reliability role both named these as staying cut: Windows, a native `.claude/rules/` mirror, a Stop-hook nudge, and `dep` conditions. The tpm added a separate model call for capture; the reliability role added more vendor token prefixes and more `CLAUDE.md` wordings ("avoid", "use X, not Y") before N4 is decided. The other two roles gave no cut list in this round.


## Tech debt: every review finding against HEAD

56 findings (45, plus 11 from the "missed" lists): 8 closed, 26 partly open, 22 open. Each was re-checked by the role that raised it, by reading the code or running a read-only command. Every finding still open or partly open is a source of a backlog item.
File names without a folder are in `solution/lib/st/` or `solution/hooks/`.

| Finding | Status | Evidence | What is left | Backlog item |
|---|---|---|---|---|
| P1 | closed | solution/hooks/run.sh:6-12; `env -i PATH=/nonexistent sh solution/hooks/run.sh SessionStart` prints the notice, exit 0 | Fails gracefully without python3. | – |
| P2 | open | solution/lib/st/rules.py:26-28, solution/hooks/hook.py:46-47; `rules.project_root('solution/lib')` returns the repo root | Root is still the git top level. | N17 |
| P3 | partly | notes.py:21-44, hook.py:308-309; hook.py:79-83, rules.py:243 | `never run` lines block; a file rule still only stops once. | N19 |
| P4 | open | hook.py:37; README.md:35; guard.py:76-82 | The contract never names --words; `record -h` is not approved. | N21 |
| P5 | open | probe `block.typed_programs('npm test 2>&1')` gives ['npm','1']; hook.py:270 | Stores `failed:1`. | N5 |
| P6 | open | same probe on a heredoc gives a word of the heredoc body; block.py:6, :186; scope.py:165-167 | A heredoc line is kept in seen/, never cleaned; README.md:48 denies it. | N5 |
| P7 | partly | state.py:101-113, :156-173; state.py:29-68, :181 | Path and --runs checks exist. `script:` is package.json only; an unknown check applies silently. | N18 |
| P8 | partly | rules.py:263; rules.py:86, :170, :264 | List marker kept. Still root CLAUDE.md only, comment stays, tab-indented line refused. | N21 |
| P9 | partly | DESIGN.md:206-214, :275-277, :416; README.md:170-172; no mention of Linux there | Installed 1.0.0 and 1.2.0 ran with a model; installed 1.4.0, interactive, other modes and Linux never. | N7 |
| P10 | partly | DESIGN.md:427, :445 corrected; rest in PL-9 | Eleven places still disagree. | N11 |
| P11 | closed | try-plugin:78-80 has no --bare; DESIGN.md:257 (organiser answer, relayed) | Residual: the headless docs page says bare becomes the -p default. | N7 |
| P-M1 | partly | hook.py:131-143; probes of `block.matches` | Session-start line built; timeout, then, do, `pnpm X` caught. Missed: xargs, find -exec, npm --prefix, npm -w, yarn workspace, corepack, eval, watch, backticks. | N3 |
| P-M2 | partly | probe `guard.shape_of_secret`; guard.py:227 | UUID and lower-case token refused; a labelled two-word password and a labelled one-word password pass. | N5 |
| P-M3 | open | guard.py:72, :76-82; bin/still-true:15; both probes False | Apostrophe idiom and `record -h` never approved. | N21 |
| R1 | partly | guard.py:29-34,175,253; hook.py:266-270; guard.shape_of_secret and block.typed_programs probes | Still kept: a labelled one-word password, a labelled short key, env values under 6 characters. A failed database command with a heredoc gives a failed: marker holding a word of the heredoc body. | N5, N16 |
| R2 | partly | block.py:289; block.matches | The exact typed --use passes. Denied by its own rule: `uv run --frozen pytest`, `pnpm build` for use `pnpm run build`, any prose in --use. | N3 |
| R3 | closed | state.py:101-113,184-188; tests/test_b4.py:94 | Check added only when the script exists; stale notice shows text and replacement. | – |
| R4 | partly | guard.py:54-67,256; rules.py:189; 45-sentence probe | 6 of 45 ordinary sentences refused (commit hash, UUID, a placeholder secret assignment). A database password equal to a common word still refuses a sentence using that word, and the refusal does not say which word. | N16 |
| R5 | open | block.py:26-51; block.matches | A heredoc body line starting with the banned command is denied. | N5 |
| R6 | open | rules.py:120; scope.py:13-37 | Brace glob split at the comma; `.env` misses apps/web/.env. | N6 |
| R7 | partly | block.py:90-112,141-150; block.matches | timeout, then/do and short script forms closed. Open: xargs, `npm --prefix`, `npm i`, pip3, `git push -f`, and any command with a backslash-newline (unreadable, so allowed). | N3, N5 |
| R8 | open | block.py:239-267; hook.py:309-310; block.files_named | Folder above the file, glob, `x>>file`, pushd, heredoc apostrophe, double stop. | N6, N5 |
| R9 | open | block.py:190-217; block.touches_rules on 40 commands | Both halves unchanged: harmless commands that name the rules folder are denied, some deleting ones are not seen. | N20 |
| R10 | open | scope.py:47 | A project path given through a symlinked temp folder is not matched to its real path. | N17 |
| R11 | open | guard.py:72-82; guard.is_record_command | Continuation, double quotes, two spaces, trailing space, escaped apostrophe: not approved. | N21 |
| R12 | partly | unittest: 178 pass on Python 3.9, 3.13 and 3.14; grep of tests/ | Closed findings got tests; open ones have none. | N7 |
| R-M1 | partly | rules.py:26-28; hook.py:46-47; bin/still-true:49; state.py:38-68 | Root is still the git top level; the four-level script walk softens only the stale half. | N17 |
| R-M2 | open | hook.py:261-276 | The learn nudge is still keyed on the first word (npm, git). | N21 |
| A1 | partly | solution/lib/st/state.py:107,156-173; rules.py:231; probe state.implied for just and make gives [] | Fixed-start paths and npm scripts get a record-time check. Still silent: just/make recipes, --use, `**/x` globs, seeded or older rules, dead CLAUDE.md references. | N18 |
| A2 | partly | notes.py:12; hook.py:79-83,246-253,308-309; rules.py:243 | `never run` lines of CLAUDE.md now block. Edits are never blocked; a tell rule never escalates. | N19 |
| A3 | closed | state.py:38-68,101-113; tests/test_b4.py:98 | Sub-package scripts count; check written once at record. | – |
| A4 | closed | rules.py:142-148,219-223,269-274; tests/test_readable.py:65,79 | Replace rewrites the line, retire removes it. The comment stays (A11). | – |
| A5 | open | hook.py:37; scope.py:66-67; README.md:35; probes | --words absent from the contract; 'migrations' does not match 'migration'; `record -h` not approved. | N15 |
| A6 | partly | block.py:289; probe: ban `npm test`, use `npm test -- path/to/file.test.js`, `npm test -- tests/a.test.js` still matches | Only the exact --use text passes. record never compares --use with --not. | N14 |
| A7 | partly | hook.py:171-199,298-303; rules.py:206,240-245; state.py:187 | Lifting a block needs the person. --replaces still drops paths, words, use, check, until; the stale notice suggests --replaces. | N14 |
| A8 | open | hook.py:37-38; rules.py:13; state.py:90; probes: merged refused, tag glob stays live | No sentence on check against until, no merged kind, exact tag names. | N22, N15 |
| A9 | open | rules.py:179; solution/bin/still-true:26-43 | who is the git user or 'user', failure rules included. | N15 |
| A10 | open | hook.py:266-275; probe block.typed_programs | Needs the same first word: npm then pnpm, pip then uv, python then uv give no nudge. | N13 |
| A11 | open | rules.py:147,264; state.py:189-190; hook.py:316; scope.py:112-117,165-167; probe related gives [] | Comments pile up, ended rules are announced every session, overlapping globs are not related. | N21 |
| A12 | partly | tests/capture/run.py:91-94,108,121-123; tests/e2e/longrun.py:122; git ls-files | Rerun on 1.4.0 per DESIGN.md:376-392; no raw results in the repo to check. Scorer still matches one word, stub is default, S5 passes with no fixer asked. | N8, N24 |
| A-M1 | open | rules.py:86,217; guard.py:72; probe | --retire-line: root CLAUDE.md only, one exact line, no apostrophe. | N21 |
| A-M2 | closed | docs/DESIGN.md:373 | Overtaken by the freeze. | – |
| A-M3 | partly | README.md:220; bin/still-true:2; DESIGN.md:432,476-487; docs/ASSUMPTIONS.md:27-30 | Demo beats fixed. Left: 'record \| list', scope without runs, no actual column, P1/P4/P5 open. | N24 |
| T1 | partly | docs/DESIGN.md:411-417; README.md:170-172; README.md:23 | 1.4.0 reached a signed-out config by update and a hand-started hook worked. Not run: a model session on installed 1.4.0, a fresh install, the slash form of the install line. README:23 still gives a relative --plugin-dir. | N7, N11, N23 |
| T2 | partly | solution/lib/st/notes.py:12; solution/lib/st/state.py:156-173; grep for 'dead' in solution/hooks and solution/lib/st prints nothing | Never-run lines and stale-from-scope are built. A notice for dead commands or paths in CLAUDE.md is not; DESIGN.md:490 still cuts it. | N4, N18 |
| T3 | partly | docs/DEMO.md:55-71, :79; docs/DESIGN.md:485 | Script rewritten and dry-run headless once. Video not recorded, no interactive dry run. | N7, N10 |
| T4 | partly | one work-log entry (5 Dec) mentions a usage limit | No second stop recorded. Standing risk for any week of repeated runs. | N9, N23 |
| T5 | open | tests/capture/harrier.json is tracked; no work-log entry after the review records an answer | No recorded answer from the developer on the ownership of the Python test project. Unverified either way. | N10 |
| T6 | open | solution/lib/st/rules.py:132 and :179 | `who` still falls back to the word "user". | N12 |
| T7 | partly | docs/DESIGN.md:4-6, :426-427, :431-432, :445; README.md:196, :220-221 | Architecture and Six jobs corrected. Left: header says design is the top half (it is the bottom); field list lacks `applies` and `runs`; README:220 omits retire and :221 omits notes; README:196 says "these five" and lists six. | N11 |
| T8 | open | docs/ASSUMPTIONS.md:3, :12, :14, :25-35; docs/DESIGN.md:477-487 | F2 and F4 still contradict README:48 and DESIGN:21; answered A2 and A5 and measured P1, P3-P6 sit under Open; Roadmap has no actual column. | N11 |
| T9 | partly | the submission draft outside the repo: three false lines gone; placeholders left | Result numbers and video link still placeholders; one line claims every assumption was checked, which T8 does not show. | N10 |
| T10 | open | grep for 'extension' in README.md and docs/DEMO.md prints nothing | Tie-break only. | N10 |
| T-M1 | closed | solution/hooks/run.sh (mode 100755); tests/test_launcher.py; README.md:25-28; docs/DESIGN.md:253-277 | Fails gracefully without python3; organisers' answer recorded. | – |
| T-M2 | partly | tests/e2e/b4.py:61-66, :224-233; tests/test_stale_scope.py; tests/capture/run.py:93; README.md:129 | Built, E8 passed 2 of 2 on one model. It fires only when Claude passed --paths, --runs or --not at capture, and the capture scorer never checks that. | N1, N9, N18 |
| T-M3 | closed | solution/.claude-plugin/plugin.json:3; docs/DESIGN.md:411-414 | Version 1.4.0, update path checked. | – |

