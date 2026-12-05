# Showcase: what each practice looks like in this build

> **Status, 5 Dec: pre-kick-off draft, not updated.** It names things that were not built: `still-true stats`, `still-true selftest`, `docs/STATUS.md`, sealed eval cases in `evals/`, and `.md` rule files (rules are JSON). What exists is in `README.md` and `docs/DESIGN.md`.

Written 1 Dec, before kick-off. It maps the organiser's four-area practice framework to concrete,
visible evidence in this repo and in its session logs.

Sources:
- The framework's labels and what each one detects: the agentic-kit `insights` plugin,
  `scripts/v13/substrate/practices.yaml` and `cues.yaml` (four areas: prompt, context, harness, loop).
- The playbook at https://agentic.proxify.io: Self-Improving Loop, System Evolution, Hooks Playbook,
  Session Management, Cost and Model Routing, Autonomous Tasks.
- The deeper v15 ladder and the judging inference: `docs/research/judging.md`.

## How the framework reads evidence

1. Most practices are detected from **what the person says and does** in the sessions: naming the file,
   naming the defect, asking for a plan, reading the plan before saying go. So the session logs are
   evidence, not just the code.
2. Harness and loop practices fire only for things **the person wrote and ran**. An installed plugin
   by someone else, built-in memory, or automatic compaction counts for nothing.
3. Say the real reason when it is true: "my review is the bottleneck", "my prompt was the problem",
   "this is the defect". Never stage it. The logs are read by people.

Legend: **P** = the plugin itself shows it. **B** = how it is built (process, repo setup, logs).

## Prompt engineering

| Practice | What shows it | Where | Type |
|---|---|---|---|
| Plan-first development | Plan mode (or `/plan`) before each milestone; PLAN.md written before code | logs, `docs/PLAN.md` | B |
| Prompt accountability | When output is wrong, name the defect, and say so when the cause was the prompt's wording | logs, decision log | B |
| Session management | Point at named files instead of "look around"; paste a real hook payload or a screenshot; resume a chat on purpose; `/clear` per milestone | logs | B |
| Prompt precision | One task per prompt, the exact file and function, what not to touch | logs | B |

## Context engineering

| Practice | What shows it | Where | Type |
|---|---|---|---|
| Instruction layer ownership | Corrections become rule files; the plugin **retires** a rule when its end condition is met | `.still-true/rules/`, git history (lines added **and** removed) | P + B |
| Instruction scoping | A rule is shown only at its matching command or path; CLAUDE.md stays short and routes; capture is a skill that loads on demand | hooks, `skills/`, `CLAUDE.md` | P + B |
| Memory across sessions | Rules arrive on their own at session start, in a shape a person designed (situation, action, reason, check, end, origin), with dated decisions | SessionStart hook, `docs/decisions.md` | P |
| Instruction reach | Rule files are committed, so every teammate and every agent that clones the repo gets them | `.still-true/` in git, README | P |

## Harness engineering

| Practice | What shows it | Where | Type |
|---|---|---|---|
| Daily agent practice | Claude Code for the whole build | logs | B |
| Multi-agent orchestration | A reviewer subagent with a narrow job; plan agreed first, then built in stages; at most one parallel worktree for independent work | `.claude/agents/`, logs | B |
| Builds machinery the agent runs inside | The plugin: hooks that add context and block, plus the eval runner that starts the agent with `claude -p` | `hooks/`, `evals/` | P |
| Custom tooling | The eval runner is our own program that drives the agent | `evals/run` | B |
| System integration | Reads git (tags, merged branches) and `package.json`. **No network by design.** CI on GitHub runs tests | checks, `.github/workflows/` | P + B |
| Model routing | A stronger model plans and reviews, a cheaper model does mechanical steps; the reviewer agent file names its model | agent files, `/model` in logs | B |
| Uses hooks | SessionStart, PreToolUse (deliver and deny), SubagentStart, PreCompact | `hooks/hooks.json` | P |
| Builds agent infrastructure | A packaged plugin someone else installs with one command | `.claude-plugin/` | P |
| Bounds and watches the run | Project deny rules; turn and budget caps on headless runs; the ledger of what each rule delivered, saw followed and blocked | project settings, `still-true stats` | P + B |

## Loop engineering

| Practice | What shows it | Where | Type |
|---|---|---|---|
| Review gates | Read the plan before "go"; check each step's result before the next; small tasks | logs | B |
| Independent verification | The reviewer subagent reads each milestone's diff; tests run by the agent and again by CI; a three-agent self-audit against `HOW-IT-COULD-LIE.md` before submission, findings in `docs/audit/` | logs, CI, `docs/audit/` | B |
| Output ownership | Read every diff before commit; try the plugin in a real Claude Code session; write some code by hand | logs, commits | B |
| Failure capture | Every bug found becomes a failing test first, then the fix; every eval miss becomes a new case | `tests/`, `evals/`, commits | B |
| Bottleneck awareness | The decision log says where the bottleneck is (review time, eval run time) and what was done about it | `docs/decisions.md` | B |
| Built the runner | `evals/run` invokes `claude -p` with and without the plugin | `evals/run` | B |
| Runs without being asked | Hooks fire on events with nobody typing; stale rules are reported at session start unasked; CI runs on every push | hooks, CI | P + B |
| Walks a set on its own | The runner walks every scenario and its variations; `still-true selftest` walks every planted lie case; the session-start check walks every rule | `evals/`, selftest, hooks | P + B |
| Recovers and improves itself | Rule state lives in files, so a restart picks up where it was; the **second strike** changes later behaviour from a recorded break, with no hand-written fix | ledger, deny | P |
| Runs evals | Committed cases, each with a pass condition, one command, a pass bar, a no-plugin baseline; sealed variation cases written before the code; a run counts only if the plugin loaded | `evals/` | P + B |

## What this changes in the plan

Most rows are already in `docs/PLAN.md`. Four additions, about 1.5 h in total:

1. **Eval runner** `evals/run`: one command that walks every case with and without the plugin and writes
   a results file. (Mon, inside the eval block.)
2. **CI**: a GitHub Actions workflow that runs the tests and `claude plugin validate` on every push.
   Evals run in CI only if an API key can be used safely; otherwise the README says so. (Mon 14:00, 30 min.)
3. **Reviewer subagent** `.claude/agents/reviewer.md`: read-only tools, its own model, criteria written
   before the work. Run it at the end of each milestone. (Fri setup, 15 min.)
4. **Bounds**: project deny rules for secret files and `git push --force`, and `--max-turns` plus a budget
   flag on every headless run. (Fri setup, 15 min.)

## Scepticism (added 1 Dec, borrowed from rust-anything)

The build assumes the agent, and the plugin itself, will say things that are false unless code
checks them. `docs/HOW-IT-COULD-LIE.md` lists the ways, each with a guard and a test. Four parts
come from it: `still-true selftest`, sealed eval cases, `docs/STATUS.md` with Verified and Tested
labels, and a self-audit before submission.
