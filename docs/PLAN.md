# Plan: "Never say it twice" (Proxify Agentic Engineering hackathon)

> **Status, 5 Dec: pre-kick-off draft, not updated.** It names things that were not built: `still-true stats`, `still-true selftest`, `docs/STATUS.md`, sealed eval cases in `evals/`, and `.md` rule files (rules are JSON). What exists is in `README.md` and `docs/DESIGN.md`.

## Kick-off changes (4 Dec): read this first, it overrides the rest

Source: the brief on the hackathon page and the starter kit. Details in `docs/ASSUMPTIONS.md`.

**How it is scored (automatic):** Scenarios 70, Long run 20, Careful read 10. Must pass: installs
and runs, plain code, no client code or data. Scenarios are unseen versions, three tries each, on a
project we haven't seen; the long run is one project from start to end; then a model reads what the
plugin kept and checks it says why, where it came from and where it applies. A kept secret scores 0.

**The six jobs against our loop:**

| Job | In the plan? |
|---|---|
| Remember what was agreed, and why (who, when, reason; back in a later session) | Was K6, low priority. **Promote** |
| Know when a rule stops applying (end condition; stale because code moved) | Core: checks and end conditions |
| Apply a rule only where it belongs (folder, task, moment; silent elsewhere) | Core, but see F1: first delivery can't be the PreToolUse line |
| Learn from what went wrong (a failure becomes how the project really works) | **Missing.** `PostToolUseFailure` plus the next success |
| Keep the instructions clean (replace, don't contradict; short; no duplicates) | **Missing.** Supersede on capture; dedupe; size budget |
| Stop a rule being broken again (block instead of remind) | Core: second strike |

**Repo:** clone the kit into our own public repo. Plugin in `solution/`; root marketplace already
points there. Keep `CLAUDE.md`'s work-log section as it came; Claude writes `.worklog/` after
every reply. No squash, rebase or force-push. `./try-plugin <other project>` is how we try it.

**Dropped:** the practice app, the log-redaction script, the separate decision log (the work log
replaces it), the "no CLAUDE.md in the final round" assumption.

**Decisions now:**
1. **Where rules live.** The final round loads project CLAUDE.md and `.claude/` (F4). Option A: our
   own rule files, delivered by hooks. Option B: write native files (`.claude/rules/*.md` with
   `paths:` for scope, a short CLAUDE.md section) and use hooks only for checks, staleness and the
   deny. B gets "only where it belongs" from Claude Code itself and is what the careful read sees.
2. **Hook language.** Only git and Claude Code are guaranteed. `python3` standard library, written
   for 3.9, started without `uv`, is the safest bet; confirm in Slack.
3. **Model calls.** Allowed if explained. Catching a decision "made in passing" may need one.
4. **Try projects (decided 4 Dec).** Cloned into `../try/`, outside this repo:
   - `furlong` (own, Vue 3 + TypeScript, npm, feature-sliced layers, `test:unit` and `test:e2e`, no
     CLAUDE.md): main try project and the demo. Built for a hiring case, not client work. No tags,
     so tag-based end conditions use a local tag.
   - `tj/commander.js` (MIT, npm, `lib/ tests/ typings/ examples/`, 127 tags): variations, and a
     stand-in for the unseen final-round project.
   - Neither has a CLAUDE.md in a parent folder, so nothing loads from above.

Written before kick-off, and revised on 1 Dec after the research in `docs/research/`.
Revise it again at kick-off, once the kit and the practice app are in hand.
All times are Türkiye time (UTC+3).

## Goal in one line

Say it once and it becomes a rule that is checked against the repository, shown at the moment
it applies, refused the second time it is broken, and ended when its reason is gone.

The name is **still-true** (picked 4 Dec; the working name before kick-off was different).

**Bar to clear:** the finished plugin should be good enough to propose for
[proxify-dev/agentic-kit](https://github.com/proxify-dev/agentic-kit). It fills a gap the kit has
(no code keeps a learned rule true) and follows the kit's conventions (`docs/research/kit-fit.md`).

**How the work is read (likely, not confirmed: `docs/ASSUMPTIONS.md` R1):** the organiser's framework has 26 practices in four areas (prompt, context,
harness, loop). `docs/SHOWCASE.md` maps each one to what the plugin or the build process shows, and where.
Most are read from the session logs, so how the work is done counts as much as what ships.

**The pitch leads with the enforcement moment:** "you told it, it is written down, it did it anyway".
That is the loudest pain in the issue trackers and forums (`docs/research/pain-community.md`).
Staleness comes second: it is what makes enforcement safe, because code should only enforce a rule
that is still true.

**What is new here (re-checked 1 Dec):** rule files a team reviews are no longer new: Trail-Code
(11.5k stars) commits learnings with author and date and checks a branch before the PR. Not found
in any tool: a rule that ends or stops being enforced on a repo condition (tag, merged branch,
`package.json` version); a deny re-checked against the repo at the tool call; expect-error rules;
and proof per rule that it fired and was followed. Position: "Trail remembers; still-true keeps each
rule true and enforced." Do not describe the plugin as "memory".

## The loop

A rule is one small file in the project (`.still-true/rules/<id>.md`), which a person can review and commit.
It holds:
- the situation (a command pattern or a path)
- the action
- the reason
- a check
- an end condition
- its origin (date, session, the person's words)

1. **Capture.** After a correction or an agreement, the agent proposes a rule through a CLI verb.
   Code confirms that the quoted words are in the person's prompts and that the check resolves today.
   The plugin makes no model call of its own.
2. **Deliver.** At a matching command or file, the agent gets one tagged line with the rule and its reason.
   It is sent once per agent, sent again after a compaction, and only while the check passes.
   Subagents get matching rules too, through SubagentStart. They don't receive the main session's memory.
3. **Check.** A rule's state is computed from the repository every time and never stored.
   The states are live, stale (the check fails), ended (the end condition is met) and "can't tell".
   A stale or ended rule is never delivered. It is reported once, with the reason.
4. **Second strike.** When the agent breaks a delivered rule, the plugin counts it.
   A command rule can then refuse the call (`deny`) and name the command to use instead.
   Never use `ask`: when no person is present, as in a headless run, `ask` silently becomes a deny
   with no replacement named.
   The command matcher must also catch a rule broken through Bash, such as reading a protected
   file with `cat`. Agents route around Read and Edit checks this way.
5. **Proof.** For every rule, a command lists how often it was delivered, followed and broken.
   Eval cases run each scenario with and without the plugin.

Checks and end conditions read local files only:
- a `package.json` script
- a path that exists
- a dependency version
- a git tag or a merged branch
- a date

A workaround rule ("do not do X while Y is broken") ends by itself when Y is fixed, in the same way
`@ts-expect-error` fails once the error is gone.

## Time budget

Matches the calendar as agreed on 1 Dec (study blocks moved out of these windows).

| Slot | Hours | Status |
|---|---|---|
| Fri 4 Dec, 11:00–15:00 | 4 | lost: kit read at 14:54; spent on the kick-off replan |
| Sat 5 Dec, 10:00–13:30 | 3.5 | core: Friday's milestone |
| Sun 6 Dec, 13:00–17:00 | 4 | core: Saturday's milestone (decided 4 Dec). No buffer left |
| Mon 7 Dec, 10:00–15:00 | 5 | core |
| Tue 8 Dec, 10:00–11:00 and 12:00–15:00 | 4 | core (11:00–12:00 is a quiz: no hackathon work) |
| Tue 8 Dec, 18:00–20:00 | 2 | self-audit and final check |
| Wed 9 Dec, 09:45–11:00 | 1.25 | last look and submit. **Hard deadline is 11:00.** No new work. |

The demo must work end to end by **Mon 15:00**.

## Milestones

Every guard in `docs/HOW-IT-COULD-LIE.md` gets its test in the same block that builds the part it guards.

### Sat 5 Dec (moved from Fri): skeleton, checks and sealed cases (3.5 h)

1. 10:00–10:45: Read the kit, map every practice situation to a kind in `docs/SCENARIOS.md`, make the
   kick-off decisions below, run `git init`, write CLAUDE.md v1, add the reviewer subagent and the
   project deny rules (`docs/SHOWCASE.md`). One deny rule blocks reading `evals/sealed/`.
2. 10:45–11:15: **Install spike.** Push an empty plugin with one SessionStart hook and check that the
   one-command install works from a fresh checkout, with the marketplace at the repo root. Also check
   that `--plugin-dir` loads it under `-p` in the clean profile (`system/init` lists it).
3. 11:15–12:45: Tests first: the rule file format, the checks, the end conditions and the computed
   state, run by a first `still-true selftest` that plants cases in a scratch repo (lie rows H1.2, H6.2).
4. 12:45–13:30: **Sealed eval cases.** Write the teach-and-probe cases and their variations into
   `evals/sealed/` before any delivery hook exists, and commit them. Build sessions never open
   that folder again; only the runner reads it.

**Done when:** `still-true selftest` shows a hand-written rule as live, stale when its script is
renamed, ended when its tag exists, and "can't tell" with no `package.json`; the sealed cases are
committed. Update CLAUDE.md and the decision log at the end of each step.

### Sun 6 Dec, 13:00–17:00 (moved from Sat): capture and delivery (4 h)

1. 13:00–14:15: Capture: the CLI verb and its evidence gate (lie row H4.5).
2. 14:15–15:30: Delivery at the matching command or file, once per agent, plus the session-start
   line (lie rows H3.1, H3.2, H4.1, H4.2).
3. 15:30–17:00: catch-up from Saturday, then the "learn from what went wrong" job if time is left.

**Done when:** a correction becomes a rule file, and a fresh session gets the rule at the matching
command. From here on, use the plugin on its own repo.

### Mon 7 Dec: the full loop and hardening (5 h)

1. 10:00–11:00: Second strike: count a broken rule, then refuse with the command to use instead;
   deny agent edits to rule files (lie rows H1.4, H4.3, H4.4).
2. 11:00–12:30: Eval runner `evals/run`: one command walks the sealed and open cases, with and without
   the plugin, fails any run where `system/init` doesn't list the plugin, keeps indicators apart from
   the score, and writes a results file.
3. 12:30–14:00: Hardening: a variation for every scenario, a headless run (`claude -p`) in the
   clean profile (`--setting-sources "" --strict-mcp-config --plugin-dir .`), one user-scope install,
   the fresh-checkout install test, `claude plugin validate . --strict`.
4. 14:00–15:00: CI workflow (tests and `still-true selftest` on every push), then a full dry run of
   `docs/DEMO.md`.

**Done when:** on the practice app, one correction becomes a rule file, a fresh session follows it,
a renamed script turns it stale, a second break is refused, `still-true selftest` passes every planted
row, and the demo runs end to end.

### Tue 8 Dec: ship (4 h + evening)

1. 10:00–11:00: Write the README and `docs/STATUS.md`. The README opens on a real stale rule caught,
   then covers what Claude is told and when, **where it writes**, network calls (none), and known
   limits. STATUS.md labels every claim **Verified** (run on the practice app, dated) or **Tested**
   (fixtures only). No number goes in without runs, both arms, model and versions.
2. 11:00–12:00: no hackathon work (quiz).
3. 12:00–13:00: Record the demo (3 min at most) on the practice app, following `docs/DEMO.md`.
4. 13:00–14:00: Write the decision log (150 lines at most), and add the redacted session logs and the
   Claude Code configuration.
5. 14:00–15:00: Buffer: fix whatever the demo or the logs turned up.
6. 18:00–20:00: Final check.
   - 18:00–18:45 **Self-audit:** three read-only reviewer agents, each given one disjoint part (hooks;
     checks and CLI; docs against evidence) and `docs/HOW-IT-COULD-LIE.md`. Findings go into
     `docs/audit/`, marked confirmed, plausible or weak.
   - 18:45–19:30: Fix confirmed H1, H4 and H6 findings; write the rest into STATUS.md as known limits.
   - 19:30–20:00: Check against the judging criteria and the kit's checklist; make sure `main` is
     what you want scored.

### Wed 9 Dec: submit (09:45–11:00)

Re-read the README, check `main` and the install command from a fresh checkout, submit. No new work.

## Decisions to make at kick-off

1. **Language for the hooks.** Every command hook in the kit is Python standard library started
   through `uv`, and a hook started with `node` can fail silently when Node is not on the hook's PATH.
   The developer's preference is TypeScript. Decide when the kit shows what the organisers' machine has.
2. **First delivery.** Context from a hook that runs before a tool call reaches the model after the
   call ran. Test which delivery stops the first mistake in a fresh session (a line at session start,
   a line at the read before an edit, or refusing a command with its replacement), and pick by eval result.
3. **Capture without a person.** The final round may run without anyone to confirm a rule.
   Decide how a proposed rule is stored and delivered in that case.
4. **Where rules live.** A folder of the plugin's own in the project is the default. In an isolated
   eval run, CLAUDE.md and `.claude/` are not loaded, so the plugin's own hooks must deliver the rules.
5. **Name.** Decided 4 Dec: `still-true`.

## Final round: build for variations

The organisers score the plugin on **new versions** of the situations in the practice kit, on their
own account. The practice app shows the kinds of situation, not the exact cases.

1. On Friday, list every practice situation and map it to a kind in `docs/SCENARIOS.md` (nine kinds,
   with the variation axes to use).
2. Write every scenario test with at least one variation: different names, commands and folders.
3. Hard-code nothing from the practice app: no file names, script names or phrases.
4. Test in both an interactive session and a headless run (`claude -p`).
5. Run practice scenarios and final checks in the clean profile the organisers use: no personal
   CLAUDE.md, plugins, skills, hooks or connectors (`docs/research/plugin-notes.md`, last section).
   The plugin must not depend on CLAUDE.md or settings files.

**Known platform limits, for the README:**
- `claude --bare` skips plugins and their hooks entirely, so the plugin does nothing there.
- A plugin installed at project scope loads only after the folder trust prompt is accepted.
- A rule whose reason ended while its checked file stayed the same is not caught.
  End conditions and dates cover only part of that.
- Hook output over 10,000 characters is moved to a file, so the session-start line stays short.

## Cut line (drop from the top first)

1. Shrink the self-audit to one reviewer agent over the whole repo.
2. Checking the lines already in CLAUDE.md and AGENTS.md on a repository the plugin has never seen.
3. A nudge to record a rule when the agent's own reply admits a mistake.
4. Re-checking a rule right after an edit breaks it. Keep the check at session start.
5. Dependency-version checks. Keep script, path, tag and date.

**Never cut:** capture → delivery in a fresh session → stale or ended → second strike. Also never cut
the tests, `still-true selftest`, the sealed eval cases with and without the plugin, the README and
STATUS.md, the demo, or the redacted logs.

**Out of scope:** a model call of the plugin's own, a store in the home folder, search over past
sessions, any network call, and anything that duplicates the kit's `observer`.

## Process (judges review this as closely as the code)

1. CLAUDE.md is kept current. Update it at the end of every work block.
2. Tests come before core logic. Hooks are tested the way Claude Code runs them: the exact command,
   a JSON payload on stdin, a throwaway home folder.
3. Small Conventional Commits, each reviewed before it's made.
4. The repo's own Claude Code setup: a hook that runs typecheck and tests, and a skill that appends
   entries to the decision log.
5. Nothing private goes into the build sessions: no client code or data, and nothing personal in
   CLAUDE.md or memory files, because both end up in the logs. Before committing a log, replace
   local paths, account emails and account IDs with placeholders, keep the conversation readable,
   and grep the result.

## Claude usage (Max plan through the hackathon)

Usage limits aren't the constraint. These rules stay because they keep the session logs
readable and focused, and the judges review those logs:

1. **Lean project config:** turn off the MCP servers and plugins the build doesn't need.
2. **Mostly one thread:** use parallel subagents only for clearly independent work, such as
   reviewing a milestone while writing docs.
3. **Short contexts:** run `/clear` after every milestone. CLAUDE.md and PLAN.md carry the state forward.
4. **Watch the weekly reset:** it is Sat 5 Dec at 02:00 Türkiye time. Check `/status`
   once a day.

**The one-time limit reset (expires Thu 11 Dec, 01:00 Türkiye time) is insurance, not extra budget.**
Use it only when a limit blocks the critical path:
- if the 5-hour limit is hit during a core block on Mon or Tue
- if the weekly limit is above 80% on Tue morning

If it hasn't been used by the deadline (Wed 11:00), it's free for other work until it expires.

## Open questions

Every unchecked assumption, with its check and date, is in `docs/ASSUMPTIONS.md`. Fri step 1
includes walking that file against the kit.

- [x] Logs: the organisers confirmed (30 Nov) that they expect local paths, account emails and
      account IDs to be redacted. Logs must stay readable enough to show how the work was done,
      and client code and data stay out.
- [x] Final round: the organisers test the plugin on new versions of the practice situations, on
      their account. Setup details come with the brief at kick-off.
- [ ] What the kit contains: the practice app's situations and the submission checklist.
- [x] Final-round profile: clean, no personal setup; launch flags in `plugin-notes.md` (Slack, 2 Dec).
- [ ] What the organisers' machine has: `uv`, Node on a hook's PATH, the Claude Code version.
- [ ] Whether one repo can be both marketplace and plugin (answered by the Fri spike).
- [x] Research claims: re-checked on 1 Dec. Platform claims in `plugin-notes.md`, papers in
      `science.md` (safest three numbers listed there), community numbers in `pain-community.md`,
      novelty in `prior-art-claude-code.md` (Trail-Code found; novelty claims narrowed).
