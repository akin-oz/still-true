# Assumptions register

Started 2 Dec; re-checked 4 Dec against the brief and the starter kit
(`proxify-hackathons/never-say-it-twice-starter`, commit dea90b7). Re-checked 6 Dec against the code
of version 1.5.0 and `docs/DESIGN.md`: F2, F3, F4 and F9 say what was done in the end, and rows that
were answered or measured moved from "Open" to "Settled". Rule: nothing moves to "Settled" without a
source or a run, dated.

## False: the plan must change

| # | What we assumed | What is true (source) | Change |
|---|---|---|---|
| F1 | A rule shown at the matching command stops that command's first mistake | PreToolUse `additionalContext` arrives with the tool result, after the call (hooks reference) | First delivery must come earlier: session start, project CLAUDE.md or a path-scoped rule, the Read before an Edit, or a deny |
| F2 | The capture check can find the person's words in the transcript | The transcript is written in the background and can miss the current turn (hooks reference) | Planned on 4 Dec: record prompts with a UserPromptSubmit hook into the plugin's own file. Not built: no prompt text is kept anywhere (README, "What it writes, and where"). `quote` is what Claude reports the person said and is not checked against the prompt. The UserPromptSubmit hook keeps only the IDs of block rules the message names |
| F3 | There is a practice app, and the demo runs on it | No practice app: the final round uses "a project you haven't seen"; the demo is "on a project of your own" (kit README, FAQ) | Build nothing around one app. Done: test runs on copies of commander.js (public), furlong and harrier (the developer's own projects); the demo is on a copy of furlong |
| F4 | The final round loads no CLAUDE.md or settings (`--setting-sources ""`) | `try-plugin` mirrors the final round: `--setting-sources project,local`, auto memory off, claude.ai connectors off, MCP left on. The project's own CLAUDE.md and `.claude/` load (kit `try-plugin`) | "Your plugin may edit CLAUDE.md" (kit rules), and it does: one line at a time, with `--retire-line`. `.claude/rules/` is not written: in the probe of 5 Dec that write was denied in `acceptEdits` (DESIGN, "Probe results"), so there is no native rule mirror |
| F5 | Judges score the work with the 26-practice framework | Score is automatic: Scenarios 70, Long run 20, Careful read 10; must-pass: installs and runs, plain code, no client code or data (hackathon page) | Scenario performance first. Process work counts for the badge and feedback, not the score |
| F6 | The starter kit is proxify-dev/agentic-kit | It is `proxify-hackathons/never-say-it-twice-starter` | Repo layout follows it: plugin in `solution/`, marketplace at the root |
| F7 | Nobody is present to confirm a rule | "In the final round, the person accepts every change your plugin proposes" (kit rules) | Proposing and confirming is fine |
| F8 | Session logs are submitted and must be redacted | Logs are optional; the hand-in is `.worklog/`, written by Claude after every reply through the kit's CLAUDE.md | Drop the redaction script; keep the kit's work-log section unchanged |
| F9 | The plugin should make no model call | Model calls are allowed if the README explains them; the submission form asks (hackathon page) | Decided 5 Dec: no model call of the plugin's own; the capture gate passed without one (DESIGN, "Capture test results") |

## Open

| # | Assumption | Where it stands (6 Dec) |
|---|---|---|
| A2 | Scenario sessions share one working copy, are headless or interactive, on a git repo with history | Not answered for these three points (asked in Slack by another entrant, 4 Dec). The part that was answered is S10. Only headless sessions were run; a folder without git has unit tests only |
| P6 | Hook payloads say which agent or subagent is calling | The plugin reads `agent_id` and keeps what was shown per agent (`scope.Seen`). Unit tests feed the field by hand. Seen in a real payload on 6 Dec only for the main agent, where the field is missing; a real subagent payload was not looked at |
| B3 | The work fits the remaining hours | It did for the six jobs: all were built on 5 Dec. Hours were not written down per block as planned; DESIGN, "Roadmap", has the times of the sections and commits instead. Video and submission are still to do |

Closed without a result:

| # | Assumption | Why closed |
|---|---|---|
| B1 | A deny on Read keeps build sessions out of `evals/sealed/` | Dropped: no sealed cases were made, there is no `evals/` folder. The held-out set is `tests/capture/holdout.json`, kept apart by a rule in `CLAUDE.md` |
| R2 | "Not found in any tool" novelty claims | The README makes no such claim |
| R3 | Trail-Code has no expiry and no tool-call deny | The README does not cite it, so its source was not read |

## Settled

| # | Claim | Evidence | Date |
|---|---|---|---|
| S1 | Deadline Wed 9 Dec 09:00 CET = 11:00 Türkiye; main branch scored as it stands | Hackathon page, kit README | 4 Dec |
| S2 | Install: `/plugin install <name> --marketplace <owner>/<repo>`, plugin in `solution/` | Kit README | 4 Dec |
| S3 | Final round: unseen versions of the scenarios, three tries each, then one longer project start to end; a model then reads what the plugin kept for why, origin and where it applies | Hackathon page | 4 Dec |
| S4 | Any secret in what the plugin keeps scores that try 0 | Kit README | 4 Dec |
| S5 | Demo: up to 3 min, screen recording only, own project, hosted anywhere, link submitted | Kit README, FAQ | 4 Dec |
| S6 | Before hand-in, `./check` must show no FAIL; the form asks about it | Kit `check`, hackathon page | 4 Dec |
| S7 | Recorder (Cmd+Shift+5) and mic work | Developer's test | 2 Dec |
| S8 | Claude Code has native path-scoped rules: `.claude/rules/*.md` with `paths:` load when matching files are read | Memory docs | 4 Dec |
| S9 | `PostToolUseFailure` exists, for the "learn from what went wrong" job | Hooks reference | 4 Dec |
| S10 | (A2, the answered part) The plugin is run the way `./try-plugin` does: the plugin plus the test project's own settings, with no auto-approve. A plugin should not depend on a tool call being approved | Organisers in Slack, to other entrants (seen 5 Dec; DESIGN, "Organisers' answers on runtimes and approval"). The plugin's own hook approves its `record` command; a run in that mode confirmed it | 5 Dec |
| S11 | (A5) No list of runtimes is fixed and plain `sh` is the safest. A plugin that uses `python3` should check for it, fail gracefully and name it in the README. One organiser also said `python3` will be there | Organisers in Slack (seen 5 Dec). Done: `solution/hooks/run.sh`, `tests/test_launcher.py`, README "Install" | 5 Dec |
| S12 | (P1) `--plugin-dir` loads the plugin under `-p` with these settings | Every capture and end-to-end run started the plugin that way and its hooks ran. A probe on 6 Dec showed a `--plugin-dir` plugin in the `plugins` list of `system/init` | 6 Dec |
| S13 | (P3) The `record` command can tell which session it is in | Rule files from the test runs carry `session` (the README example leaves it out). It comes from the `CLAUDE_CODE_SESSION_ID` environment variable of the Bash tool, not from a hook | 5 Dec |
| S14 | (P4) After a deny that names the replacement, the agent runs the replacement | `tests/e2e/b4.py`, block case: passed 3 of 3 on 5 Dec (the hook denied once; in the other two runs Claude did not try the command) and 1 of 1 on version 1.4.0. Few runs: the mechanism, not a rate. Not rerun on 1.5.0 yet | 6 Dec |
| S15 | (P5) The agent records a plain correction or a passing decision, unprompted | Capture runs: 10/10 on `cases.json` and 10/10 on `holdout.json` (version 1.4.0, 6 Dec), 9/10 on `harrier.json` (5 Dec, an earlier version). Not rerun on 1.5.0 yet | 6 Dec |
| S16 | harrier, the Python project behind `tests/capture/harrier.json` and `tests/e2e/pyrun.py`, is the developer's own and holds no client code or client data | The developer's answer to the ownership question (finding T5), 6 Dec | 6 Dec |
| S17 | sorrel, the public repo named as a fourth test project in `docs/NEXT-WEEK.md` (N25), is the developer's own and holds no client code or client data | The developer's statement, 6 Dec. Nothing of sorrel is in this repo, and the plugin has not run on it | 6 Dec |
