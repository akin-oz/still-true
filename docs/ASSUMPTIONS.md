# Assumptions register

Started 2 Dec; re-checked 4 Dec against the brief and the starter kit
(`proxify-hackathons/never-say-it-twice-starter`, commit dea90b7). Rule: nothing moves to
"Settled" without a source or a run, dated.

## False: the plan must change

| # | What we assumed | What is true (source) | Change |
|---|---|---|---|
| F1 | A rule shown at the matching command stops that command's first mistake | PreToolUse `additionalContext` arrives with the tool result, after the call (hooks reference) | First delivery must come earlier: session start, project CLAUDE.md or a path-scoped rule, the Read before an Edit, or a deny |
| F2 | The capture check can find the person's words in the transcript | The transcript is written in the background and can miss the current turn (hooks reference) | Record prompts with a UserPromptSubmit hook into the plugin's own file |
| F3 | There is a practice app, and the demo runs on it | No practice app: the final round uses "a project you haven't seen"; the demo is "on a project of your own" (kit README, FAQ) | Pick a public repo to try and demo on; build nothing around one app |
| F4 | The final round loads no CLAUDE.md or settings (`--setting-sources ""`) | `try-plugin` mirrors the final round: `--setting-sources project,local`, auto memory off, claude.ai connectors off, MCP left on. The project's own CLAUDE.md and `.claude/` load (kit `try-plugin`) | The plugin may write into project CLAUDE.md or `.claude/rules/` and they will load. "Your plugin may edit CLAUDE.md" (kit rules) |
| F5 | Judges score the work with the 26-practice framework | Score is automatic: Scenarios 70, Long run 20, Careful read 10; must-pass: installs and runs, plain code, no client code or data (hackathon page) | Scenario performance first. Process work counts for the badge and feedback, not the score |
| F6 | The starter kit is proxify-dev/agentic-kit | It is `proxify-hackathons/never-say-it-twice-starter` | Repo layout follows it: plugin in `solution/`, marketplace at the root |
| F7 | Nobody is present to confirm a rule | "In the final round, the person accepts every change your plugin proposes" (kit rules) | Proposing and confirming is fine |
| F8 | Session logs are submitted and must be redacted | Logs are optional; the hand-in is `.worklog/`, written by Claude after every reply through the kit's CLAUDE.md | Drop the redaction script; keep the kit's work-log section unchanged |
| F9 | The plugin should make no model call | Model calls are allowed if the README explains them; the submission form asks (hackathon page) | Still a choice: decide at kick-off decision 3 |

## Open

| # | Assumption | Check |
|---|---|---|
| A2 | Scenario sessions share one working copy, are headless or interactive, on a git repo with history | Asked in Slack by another entrant (4 Dec); no answer yet. Design for both modes and for no git history. Partly answered in Slack (seen 5 Dec): the plugin is run the way `./try-plugin` does, the plugin plus the test project's own settings, with no auto-approve; a plugin should not depend on a tool call being approved. The plugin's own hook approves its `record` command, which a run in that mode confirmed |
| A5 | The scoring machine has `python3` (or `node`, `uv`, `jq`) on the hook's PATH | Asked in Slack by another entrant (4 Dec). Only git and Claude Code are required. On macOS git comes with the Command Line Tools, which also give `/usr/bin/python3` (3.9). Answered in Slack (seen 5 Dec, to other entrants): no list of runtimes is fixed and plain `sh` is the safest; a plugin that uses `python3` should check for it and fail gracefully and name it in the README. One organiser also said `python3` will be there. Done: `hooks/run.sh` |
| P1 | `--plugin-dir` loads the plugin under `-p` with these settings, and `system/init` lists it | First hour of the build: run `./try-plugin` and a `-p` run |
| P3 | A CLI the agent runs through Bash can tell which session it is in | Same: a PreToolUse hook on that command gets `session_id` |
| P4 | After a deny that names the replacement, the agent runs the replacement | Measure on the try project |
| P5 | The agent proposes a rule after a plain correction or a passing decision, unprompted | Measure; this is scenario points |
| P6 | Hook payloads say which agent or subagent is calling | Check the payload |
| B1 | A deny on Read keeps build sessions out of `evals/sealed/` | False for Bash and subagents (lie row H4.2): add Bash patterns, or drop sealing |
| B3 | The work fits the remaining hours | Write actual vs planned at the end of each block |
| R2 | "Not found in any tool" novelty claims | Word as "not found in the tools checked on 1 Dec" |
| R3 | Trail-Code has no expiry and no tool-call deny | Grep its source before the README cites it |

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
