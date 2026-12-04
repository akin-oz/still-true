# What the judges will reward: "Never say it twice" (Proxify Agentic Engineering hackathon)

Researcher angle: judging. Written 2026-12-01. Research only, no plugin code.

How to read this file
- Every factual claim carries its source. Local sources are given as paths; `INSIGHTS/` means
  `~/.claude/plugins/cache/agentic-kit/insights/0.6.10/` and `KIT/` means `~/.claude/plugins/marketplaces/agentic-kit/`
  (the local clone of the public repo https://github.com/proxify-dev/agentic-kit, at the insights 0.6.10 release of 2026-11-13; upstream is now at insights 0.6.12).
- **INFERENCE** marks my reasoning from the evidence. **UNVERIFIED** marks what I could not confirm.
- Source wording is paraphrased throughout. Practice ids, level labels, command names and thresholds are given as they appear, because they are identifiers.
- One caution up front: the link between the insights rubric and the hackathon scoring is itself an INFERENCE. Nothing public says the hackathon is scored with it.

---

## 0. The five things that matter most

1. **The organiser's own test for any setup is a fresh session that never saw the conversation.** Their Dojo proves a learner's work with two fresh Claude instances, and the playbook page says: "Your work is proven by a **fresh** Claude session that never saw your conversation." (https://github.com/proxify-dev/agentic-playbook/blob/main/docs/dojo/index.mdx ; PyPI README of `proxify-dojo`, https://pypi.org/project/proxify-dojo/). Expect the final round to be: teach in one session, probe in a new one.
2. **The challenge is a near word-for-word restatement of the top rung (L4) of three practices in the organiser's own ladder**: tooling that turns repeated corrections into proposed rules and flags dead ones; delivery of the right rule at the moment a matching file, command or task comes up, with a test that it fires and otherwise stays quiet; and your own checks that block an action and keep a record of what they stopped (`INSIGHTS/scripts/v15/engine/substrate.json`, practices `write-down-what-it-cannot-know`, `put-rules-where-they-apply`, `enforce-fixed-rules-in-code`).
3. **The badge at stake for this track is almost certainly "Agentic Architect" (Advanced)**: custom plugins, hooks, guardrails, cost controls, tracing, and evaluation-driven loops (https://www.credly.com/org/proxify/badge/agentic-architect). The other Proxify badge is "Agentic Engineer" (Intermediate) (https://www.credly.com/org/proxify/badge/agentic-engineer). Mapping to this track: INFERENCE.
4. **Their L4 needs three things at once: several kinds of things you built and actually used, evals on what you built, and refinement over time** (`INSIGHTS/scripts/v15/engine/things.py`, `engine.py`). A plugin without evals and without evidence that its hooks really fired will read as "installed", not "works".
5. **If the final round uses `claude plugin eval`, nothing project-level loads**: no `CLAUDE.md`, no `.claude/` folder, a temporary HOME, only the plugin under test (https://code.claude.com/docs/en/plugin-evals.md, section "How runs are isolated"). A plugin whose memory only works by writing into `CLAUDE.md` or `~/.claude` would show zero effect there. Whether the organiser uses this command: UNVERIFIED, but it exists in the installed Claude Code 2.1.325 (`claude plugin eval --help`) and the organiser's kit is built around it (`KIT/plugins/agentic-engineering/skills/harness-engineering/references/hooks.md`).

---

## 1. Source A: the practice ladder inside the insights tool

### 1.1 What the tool is and who wrote it
- It reads session logs, settings, plugins, skills, hooks and git repos, and writes one local page with a review and a level (`INSIGHTS/README.md`).
- The level is described as a starting point that an evaluation call confirms or raises, not a final score (`INSIGHTS/README.md`, `INSIGHTS/skills/my-agentic-setup/SKILL.md`).
- Sharing sends Proxify practice ids and levels only, no file names or text, and only when the person presses Send (`INSIGHTS/scripts/v15/engine/share_payload.py`).
- The code is a copy of Proxify's internal "labs" code, built 2026-11-13 (`INSIGHTS/scripts/GENERATED.md`). Plugin author field: `teocns` (`INSIGHTS/.claude-plugin/plugin.json`). The kit's licence names Constantin Teodorescu and Proxify (`KIT/README.md`). The Dojo package on PyPI is owned by `teocns-proxify` and authored by "Proxify Agentic Engineering" (https://pypi.org/project/proxify-dojo/). INFERENCE: one team writes the rubric, the kit, the Dojo and very likely the hackathon scoring.
- Its own status file says the substrate is a draft, thresholds are guesses, and its AI evidence layer did not meet its own accuracy bar (`INSIGHTS/scripts/v15/STATUS.md`, `INSIGHTS/CHANGELOG.md` "Known limits"). So treat exact numbers as indicative.

### 1.2 The levels
From `INSIGHTS/scripts/v15/engine/things.py` (the "level read from things", the default since 0.6.3) and `engine.py`:

| Level | Label in the code | What decides it |
|---|---|---|
| L1 | Uses agents on real work | Uses Claude Code, plan mode, tools others made. Installed things by others count as L1 use only. |
| L2 | Works with discipline | Habits that are the person's own act: steering mid-run (Esc, rejected tool calls), resetting sessions on purpose (/clear, /compact, /fork), starting side work or parallel sessions, picking the model. Two of the four are needed. |
| L3 | Sets agents up to know, learn and remember | Their own files carry the context: instruction files, scoped instructions, own skills, own memory, own sub-agents, permission rules. Gated by the "setup read" (1.4). |
| L4 | Builds the harness around the agent | Evals on what they built, plus three of four kinds of built thing (own hooks, own MCP servers, own plugins, programs that run the agent), each built AND used in the window, plus changes to those things in at least 3 different weeks. |

Rules that apply at every level (`things.py`, `engine.py`, `INSIGHTS/CHANGELOG.md` 0.6.3 to 0.6.10):
- What Claude Code does on its own credits nothing: built-in memory, automatic compaction, sub-agents the model starts.
- Ownership is decided by git authorship. A copied or downloaded skill is not yours.
- A thing counts only if it ran: "built and used" versus "built, not used in 30 days".
- A "holding sign" keeps a person at L2: sessions that only ever compact automatically (5 or more automatic compactions, or 3 or more sessions compacted more than once) (`INSIGHTS/scripts/setup-snapshot/experiments/2026-11-11-setup-read/setup_read.py`, constants `HOLD_*`).
- One built thing plus an eval folder is deliberately not enough for L4; the strictness is on purpose (`things.py`, comment on `L4_BUILT_KINDS`).

### 1.3 The practices (36 in the compiled substrate, in 5 disciplines)
Source: `INSIGHTS/scripts/v15/engine/substrate.json` (compiled from `INSIGHTS/scripts/v15/substrate/*.yaml`). Rung pattern for every practice: L2 = by hand each time, L3 = their setup does it, L4 = they built something that does it, keep tuning it, and a test or eval proves it.

**Context engineering** (question: does the agent already know what it needs when it starts, without you carrying it in?)
- `write-down-what-it-cannot-know` Turn corrections into standing rules
- `put-rules-where-they-apply` Load rules where they apply
- `notes-the-next-chat-reads` Keep notes between sessions
- `reset-with-a-handoff` Restart sessions with a handoff
- `isolate-side-work` Offload exploration to sub-agents
- `share-the-setup-with-the-team` Share agent setup with teammates
- `keep-always-loaded-small` Keep CLAUDE.md short
- `let-the-agent-fetch` Point, don't paste
- `compact-on-purpose` Compact before it fills
- `design-the-context-you-send`, `agent-managed-memory`, `long-input-in-pieces` (L4 only, for people who build agents)

**Prompt engineering**
- `bound-the-task`, `settle-the-approach-first`, `reword-the-ask`, `ask-without-leading`

**Verification and evals**
- `prove-it-works`, `second-look`, `own-what-ships`, `turn-misses-into-checks`, `retest-agent-setup` (the eval gate for L4)

**Harness engineering**
- `give-the-agent-tools-made-for-it`, `enforce-fixed-rules-in-code`, `limit-what-the-agent-can-reach`, `build-what-the-agent-runs-inside`, `run-the-agent-in-a-box`, `ask-before-what-can't-be-undone`, `vet-what-gets-in`, `keep-outside-text-from-steering`

**Orchestration**
- `step-in-on-signals`, `parallel-work-kept-apart`, `lead-a-team-of-agents`, `fresh-run-per-task`, `runs-start-without-you`, `model-and-budget-per-step`, `coordinate-live-agents`

A second map (`INSIGHTS/scripts/v15/anatomy/anatomy.yaml`) regroups the same material into components under five headings, two of which matter for this challenge:
- **Loop engineering** includes a component named "A decision log": L2 the why lives in commit messages; L3 every change updates the log in the same commit; L4 a hook checks that the why is there. It also has "A check before it may stop" (a Stop hook that blocks) and "A cap on rounds".
- **Compound engineering** includes "A repeated correction becomes a rule" (L4: own hook that turns corrections into proposed rules), "Evals rerun after setup changes" (L4: run on every change, block drops, control arm), "Past sessions read for repeats" (L4: a session-end hook reading the transcript), "Unused setup removed", and "What they built, refined over weeks".

The v13 predecessor grouped everything under four "badges": harness, context, prompt, loop (`INSIGHTS/scripts/v13/substrate/practices.yaml`). The Credly "Agentic Architect" skill list contains "Harness Engineering" and "Loop Engineering" (https://www.credly.com/org/proxify/badge/agentic-architect).

### 1.4 The three practices this challenge is built on, rung by rung (paraphrased from `substrate.json`)

| Practice | L3 | L4 |
|---|---|---|
| `write-down-what-it-cannot-know` | After the second time, the correction is one short line with its reason in a file every session loads; an ignored rule sends them looking for the cause, not louder wording. | Own tooling turns repeated corrections into proposed rules and flags oversize, duplicate or dead ones unasked; it is kept tuned; an old failure is re-run in a fresh session to check each rule still holds. |
| `put-rules-where-they-apply` | Rules split by repo or folder and load only there; pointers name the situation that sends the agent to a deeper doc. | Own delivery puts the right rule in front of the agent the moment a matching file, command or task comes up; a test shows it fires when it should and stays quiet otherwise. |
| `enforce-fixed-rules-in-code` | A ready-made check is wired into the project. | Own checks block or fix the action as it happens, keep a record of what each one stopped, are kept tuned, and a test shows each still blocks. |
| `notes-the-next-chat-reads` | A fresh session knows yesterday before the person types, from notes in a shape they designed, kept current and pruned. | Own tooling writes, prunes and loads the notes, blocks work from landing until the record is written, and a check shows the notes stay right instead of drifting. |
| `keep-always-loaded-small` | What loads every time stays small; rules are retired once the cause is fixed. | A check keeps the files in shape: size limits, dead or duplicate rules, contradictions. |

Read together, these five L4 rungs are the hackathon brief. INFERENCE, but a strong one.

### 1.5 The "setup read": how an AI reader judges rules, corrections and memory
Source: `INSIGHTS/scripts/setup-snapshot/experiments/2026-11-11-setup-read/setup_read.py` (the `READER` brief and the thresholds).
- **Rules** are "shown" when always-loaded files hold facts the agent cannot work out from the code, each short and with its reason; area rules sit in that area; detail sits behind pointers that say when to open it.
- **Corrections** are "shown" when lines are plainly corrections made to last (a named mistake with the fix or reason) AND the file history shows lines added and removed over weeks. "Partly" when the file only grows or arrived in one go. Threshold: changes in 3 different weeks.
- **Memory** is "shown" when notes have a designed shape (an index, notes by topic, links), are kept current, and are pruned or merged. A log that only grows is "partly". Thresholds: 5 notes, 3 sessions reading the store. Since 0.6.12, Claude Code's own memory folder counts only when it is tended (index reaches the notes, links work, changes in 3 weeks) (https://github.com/proxify-dev/agentic-kit/blob/main/plugins/insights/CHANGELOG.md).
- A reading counts only when code finds the reader's quoted line in the person's own file.
- Each instruction line is also classified: kind (describes, points, steers, guards, verifies, preference, structure), whether the agent would know it anyway, the **situation** in which it applies, the **action** it causes, whether it is **checkable** from a transcript or diff, whether it has a **reason**, and whether it earned its place.

Design reading: the organiser's unit of a good rule is *situation + action + reason + checkable*. A memory entry with exactly those fields will read as well made to this team.

### 1.6 The "craft" ladders: how they grade a hook, a plugin, an eval suite
Source: `INSIGHTS/scripts/setup-snapshot/experiments/2026-11-11-setup-read/setup_craft.py` (`STEPS`, `NEXT`). Steps are cumulative.

| Kind | Step 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Hook | A note at an event | Fires where it applies | A guard | A guard that says what to do instead | Checks the work and feeds it back | Tested the way Claude Code runs it |
| Plugin | Parts packaged side by side | Parts that work together | With its own wiring | Runs its own code | Checks its own result | Tested by evals |
| Evals | Prompts only | Checks the answer | Checks how it got there | Runs from one command | Has a pass bar | Compared with a baseline |
| Skill | A note | A procedure | With its own reference files | Runs its own code | Checks its own result | Tested by evals |

"Tested the way Claude Code runs it" means: pipe a real event payload into the exact command from `hooks.json`, with `CLAUDE_PLUGIN_ROOT` set, in a throwaway HOME (`KIT/plugins/agentic-engineering/skills/harness-engineering/references/hooks.md`).

### 1.7 Concrete signals the scan counts (what must be visible in logs, config and git)
Source: `INSIGHTS/scripts/v15/substrate/signals.yaml`, `INSIGHTS/scripts/v15/anatomy/signals.json`, `INSIGHTS/scripts/v15/substrate/claude-code.yaml`.

Person's own acts (can show L2), with the tool's "habit" bars:
- Plan mode switched on by the person, or `/plan`: 3 times in 3 sessions.
- `/goal` set: 3 times in 3 sessions.
- Esc interrupts, rejected tool calls: 5 times in 3 sessions.
- Manual `/compact`: 3 times. `/fork` or `/branch`: 3 times in 3 sessions.
- `/btw` side questions, forked sub-agents, `@`-mentions of a sub-agent or a file, `/skill-name` typed: 5 times in 3 sessions.
- Background sessions: 3. Typing while 3 or more sessions are active: 20 messages and 10 percent.

Their setup acted (can show L3):
- Own hooks blocked tool calls: 3 times in 2 sessions (`setup.hook_blocks`).
- Own sub-agents launched: 10 times.
- A subfolder rule file loaded in 10 sessions.
- An own hook put context into the session at start (`setup.own_hook_context_at_start`).

Checks by file and git (portable checks):
- Own PreToolUse hooks that can block; number of blocks; hooks that crashed instead of blocking (`enforce-fixed-rules-in-code:L4#0..#3`).
- A hook or plugin of theirs that brings in a rule when a file, command or task comes up (`put-rules-where-they-apply:L4#0`).
- Committed eval sets with 3 or more cases that each state what a pass looks like; a command anyone can run; evals that run on every change where a drop blocks (`retest-agent-setup:L3#0, L3#2, L4#1`).
- The eval folder layout that `claude plugin eval` reads, and whether it changed or ran (`programs.own_eval_folders_changed`).
- Weeks with changes to things they built: 3 or more is "refining" (`built-for-the-agent-roll-call:L4#5`).
- Own skill, agent or command files rewritten after they were used (`reword-the-ask:L3#1`).
- An own command, skill or agent that reads recent sessions; a scheduled or hook-started miner over transcripts (`review-past-sessions-to-fix-the-setup:L3#0, L4#0`).
- Deleted skills, hooks or agents in git; hooks that never fire (`retire-setup-that-no-longer-earns-its-place`).
- Commits that change code and CHANGELOG or docs together (`changelog_cochange`, anatomy "decision-log").
- Instruction file size, lines added versus removed, dead pointers, lines that restate the repo, no command that checks the work (advice cards in `setup_read.py`).

Limits of the tool worth knowing: git hooks and CI checks are not seen; logs are kept 30 days by default; work on another machine is invisible (`INSIGHTS/skills/my-agentic-setup/SKILL.md`, section 4).

### 1.8 Which practices mark the top level
- L4 list in `engine.py` (`_L4`): setup-level (L3+) evidence for `put-rules-where-they-apply`, `isolate-side-work`, `prove-it-works`, `limit-what-the-agent-can-reach`, `step-in-on-signals`, `model-and-budget-per-step`, `enforce-fixed-rules-in-code`, `give-the-agent-tools-made-for-it`, `runs-start-without-you`; by-hand evidence for `fresh-run-per-task` and `lead-a-team-of-agents`; plus everything on the L3 list.
- On top: built things in at least 3 areas (practice read) or 3 of 4 built kinds (things read), `retest-agent-setup` at L3 or higher, and 3 weeks of refinement.
- A five-day hackathon cannot show 3 weeks. How the organiser adapts the bar for build-week logs: UNVERIFIED.

---

## 2. Deliverable 1: the practices a build-week repo and its session logs should visibly show

The submission includes "the Claude Code configuration and the session logs from building it" and promises "personalized feedback on how they work with coding agents" (challenge text). INFERENCE: those logs are read with this rubric, by AI readers and people. The table lists what to make visible, and where.

| # | Practice (rubric id) | Evidence in the repo | Evidence in session logs / config |
|---|---|---|---|
| 1 | Own hooks that fire where they apply and are used (`enforce-fixed-rules-in-code`, things: hooks, plugins) | `hooks/hooks.json` plus scripts under your git authorship; matchers and input tests, not catch-alls | Hook context records and hook blocks in your own build sessions: at least 3 blocks in 2 sessions. Dogfood the plugin on its own repo from day 1. |
| 2 | Evals on what you built (`retest-agent-setup`, the L4 gate) | `evals/` in the `claude plugin eval` layout; 3+ cases each stating what a pass is; one command; a pass bar set before running; a with/without baseline; results committed per iteration | `claude plugin eval` (or your runner) executed in sessions after changes; a failing case fixed and re-run |
| 3 | A guard that says what to do instead, with a record (hook craft steps 3 to 6) | Deny reason names the command to use; a ledger of what was stopped; a test that pipes a real payload into the hook command | Blocks followed by the agent taking the named alternative |
| 4 | Corrections become standing rules, and rules get removed (`write-down-what-it-cannot-know`, setup read "corrections") | Your own `CLAUDE.md`/`AGENTS.md` has lines that name a mistake and its reason; git history shows lines added AND removed; no generated boilerplate | An Esc or rejected tool call, then a typed correction, then an edit to the rule or to the plugin's store in the same session |
| 5 | Rules where they apply, root file small (`put-rules-where-they-apply`, `keep-always-loaded-small`) | Short root file that routes; a subfolder file or `.claude/rules/` with `paths:`; pointers that say when to open a doc; no dead pointers | Subfolder rule files loaded in sessions that worked there |
| 6 | Memory with a designed shape, read by the next session (`notes-the-next-chat-reads`) | Index plus linked notes, pruned or merged, not a growing log; the decision log updated in the same commits as the code | New sessions that read notes before the third typed message; a SessionStart hook of yours that loads them |
| 7 | Proof before "done" (`prove-it-works`, `turn-misses-into-checks`) | Tests for the invariant; a Stop hook or CI gate; rules that say what proves a change and how to run it; each bug fix arrives with a test that fails without it | Test, typecheck or a real run after the last edit and before each commit |
| 8 | An independent second look (`second-look`) | A reviewer agent file with read-only tools and criteria written before the work | A reviewer sub-agent or fresh session run before commits or the PR; findings judged, not rubber-stamped |
| 9 | Approach settled first, task bounded (`settle-the-approach-first`, `bound-the-task`) | A plan or spec file the next session works from; the decision log | Plan mode switched on by you 3+ times; `/goal`; asks that name the file, the finish line and what to leave alone |
| 10 | Session hygiene (`reset-with-a-handoff`, `compact-on-purpose`) | A handoff or progress file in a fixed shape | Typed `/clear`, `/compact` with what to keep, `/fork`; one scope per session; no multi-day sessions on automatic compaction (that is the L2 "hold") |
| 11 | Side work isolated, parallel work kept apart, model per step (`isolate-side-work`, `parallel-work-kept-apart`, `model-and-budget-per-step`) | Own agent files with a narrow job, a tool list and a model; worktrees | Sub-agents you asked for by name; parallel sessions in worktrees; `/model` switches; turn or cost limits on headless runs |
| 12 | Limits and vetting (`limit-what-the-agent-can-reach`, `vet-what-gets-in`, `ask-before-what-can't-be-undone`) | Project `settings.json` with deny and ask rules; pinned dependencies, or none; no network | Rejected tool calls (5+ in 3 sessions); permission prompts not blanket-approved |
| 13 | Refine and retire (`built-for-the-agent-roll-call`, `retire-setup…`) | Commits to hooks, skills and evals on several days; a removed piece with the reason and its eval case removed in the same change; each piece notes what would make it unnecessary | Rework that follows a failed eval or a real miss |
| 14 | Own what ships (`own-what-ships`) | Commit and PR text: what changed, why, how it was proven, what to read first | Diffs shown and read before commit; no commit straight after an edit with nothing looked at |

What will NOT count, by the same rubric: installed plugins and skills written by others, Claude's built-in memory, automatic compaction, sub-agents the model started unasked, files copied from elsewhere (`things.py`, `INSIGHTS/CHANGELOG.md` 0.6.8 and 0.6.9). The hackathon rules add: code written before kick-off is not allowed unless it is your own public plugin that others already use (challenge text).

---

## 3. Source B: the web

### 3.1 The hackathon itself
- Public org page: a five-day solo hackathon for developers in the Proxify network, two challenges (https://github.com/proxify-hackathons/.github/blob/main/profile/README.md).
- Timeline (CET): registration opens Mon 30 Nov 12:00; closes Thu 3 Dec 12:00; kick-off Fri 4 Dec 09:00 (full brief and starter kit open); submission deadline Wed 9 Dec 09:00; scoring 9 to 14 Dec; results Mon 14 Dec 12:00, when each entrant sees a score and feedback (same file).
- Submissions live in the `proxify-hackathons` GitHub org (`CLAUDE.md` of https://github.com/proxify-hackathons/.github). The org was created 2026-11-11 and has one public repo (GitHub API, `orgs/proxify-hackathons`).
- **Earlier wording of this challenge**, replaced on 2026-11-30: a memory for a project, built as a Claude Code plugin, that keeps what was agreed and why, ends a rule when it stops applying, and brings the right part back at the right moment in a later session (commit `192773a`, https://github.com/proxify-hackathons/.github/commit/192773a). Earlier challenge names were "Agent that learns" and "Learning paths" (PR #3 of that repo). These three clauses are the cleanest statement of the three things to be tested.
- PR #3's description says the public page deliberately carries no prize amounts, scoring details or kit details (https://github.com/proxify-hackathons/.github/pull/3). So scoring detail is not public yet.
- The hackathon page (https://hackathons.proxify.io/hackathons/agentic-engineering-with-proxify) is rendered in the browser and marked noindex/noai; its HTML carries only the title and the intro sentence. I did not go further. Judging criteria on that page: UNVERIFIED.
- Questions go to a `#hackathon-2026` Slack channel in the network Slack (org README).

### 3.2 Past editions
- No public write-up, winners list or judging rubric of an earlier Proxify hackathon found (three web searches, 2026-12-01). UNVERIFIED whether earlier editions existed in this form.
- Two personal GitHub repos named after a Proxify hackathon were created on 2025-11-29; one is a CV-to-skills matcher (https://github.com/Castroo-710/Proxify-hackathon, https://github.com/Morteza-Rastgoo/proxify_hackathon). Whether these were official events, and how they were judged: UNVERIFIED.
- INFERENCE: this is the first edition run through the hackathons app and the new org, so there is no precedent to copy and the kit plus the rubric are the best predictors.

### 3.3 The Credly badges
Source: https://www.credly.com/organizations/proxify/badges.json (2 badge templates, both updated 2026-10-20).

| Badge | Level | Description (paraphrased) | Earning criteria (paraphrased) | Skills listed |
|---|---|---|---|---|
| Agentic Engineer (https://www.credly.com/org/proxify/badge/agentic-engineer) | Intermediate | Uses coding agents well in large existing codebases: onboards agents, scopes instructions, connects tools and MCP servers, automates with skills, manages context and memory across sessions, orchestrates parallel sessions and sub-agents | Completed Proxify's hands-on challenges and showed the capabilities through reviewed and verified evidence from their own repositories | Coding Agent Configuration, Context engineering, Memory Management, Multi-Agent Orchestration, Prompt Engineering, Tool & MCP Integration, Workflow Automation |
| Agentic Architect (https://www.credly.com/org/proxify/badge/agentic-architect) | Advanced | For senior engineers who build the systems agents run on: custom plugins, hooks, tools and MCP servers, guardrails and cost controls, tracing of agent behaviour, evaluation-driven loops that run until quality criteria are met | Same, with evidence from real projects involving agent systems, evaluation, observability, guardrails and runtime controls | AI Guardrails, AI System Design, Agent Evaluation, Cost Optimization, Harness Engineering, Loop Engineering, Tool & MCP design, Tracing & Observability |

INFERENCE: Agentic Engineer corresponds to L3 and Agentic Architect to L4 of the insights ladder; the labels line up (L3 "know, learn and remember", L4 "builds the harness") but no source states the mapping. For the plugin track the Architect skill list is a checklist: **guardrail** (the block), **evaluation** (evals with a pass bar), **observability/tracing** (a ledger of what the plugin captured, injected and blocked), **cost** (a token budget for what it injects), **loop** (a check that keeps the agent working until it passes).

### 3.4 What Proxify publishes about agentic engineering
- The playbook "Agentic Fast Track" (https://agentic.proxify.io, source https://github.com/proxify-dev/agentic-playbook). Relevant pages: Self-Improving Loop, System Evolution, Hooks Playbook, Common Pitfalls, Dojo.
- The Dojo's seventh context challenge is "The same correction, third time": a repeated correction is treated as a configuration bug, to be fixed at the right scope, with the warning that a rule can lose to what the codebase demonstrates (https://github.com/proxify-dev/agentic-playbook/blob/main/docs/dojo/index.mdx). The hackathon challenge is this station turned into a product.
- The playbook's "enforcement ladder": instruction file is a suggestion, a hook is enforcement, permissions are access control (https://github.com/proxify-dev/agentic-playbook/blob/main/docs/setup/hooks-playbook.mdx). Its progression for a recurring mistake: instruction, then scoped rule, then skill, then hook (https://github.com/proxify-dev/agentic-playbook/blob/main/docs/patterns/system-evolution.mdx).
- **The rubric disagrees with the playbook in four places**, and the rubric is newer (`INSIGHTS/scripts/v15/coverage/README.md`, first section): (a) telling Claude to update CLAUDE.md after each correction, with no limit, is the unsupervised version L3 rules out; (b) a rules table that only ever adds rules teaches instruction stacking; (c) sending repeatedly violated rules straight to hooks contradicts the ruling that an ignored rule is first a context problem; (d) negative don't-do-this rules contradict the advice to say what to do instead. When playbook and rubric differ, follow the rubric.
- The memory tools the playbook lists as known prior art: claude-mem, memU, Continuous-Claude-v3, arscontexta (https://github.com/proxify-dev/agentic-playbook/blob/main/docs/explore/memory.mdx). The judges know these.
- A Proxify article reports 281 expert sessions with network engineers and, per the search snippet, names sessions starting from zero as a main gap (https://proxify.io/articles/agentic-coding-tools-from-access-to-high-performance). The page returned HTTP 403 to my fetch, so the content is known only from search snippets: partly UNVERIFIED.

### 3.5 The organiser's own tools: the strongest evidence of taste
The agentic-kit is "the kit" in the Proxify world; whether the hackathon "starter kit" is the same thing or contains it is UNVERIFIED.

**observer** (`KIT/plugins/observer/README.md`): their own memory plugin, started from claude-mem.
- A SessionEnd hook runs a headless Haiku pass that writes observation rows to one SQLite file.
- A UserPromptSubmit hook flags corrections with a regex for the observer.
- Rows are treated as raw and unverified and are never injected into context; the next session gets one line saying the store exists and searches it on demand; a Read hook says when a file has prior observations.
- Rows can carry `until:` (expiry) and `supersedes:`; `fold`, `forget` (with a reason, never deleted) and `patterns` (seen 3+ times across 2+ sessions) curate them; a ledger records each curation.
- No MCP server and no daemon, on purpose, backed by their own eval.
- Only people's sessions are recorded; `claude -p` runs are skipped unless an env var says otherwise.
- Secrets are redacted before storing; file lists are checked against real Write/Edit events.

**agentic-engineering** (`KIT/plugins/agentic-engineering/`): a hook that says a short block at the moment a rule applies (before editing an instruction file, briefing a sub-agent, writing a skill or hook).
- Each block lives in one file whose front matter records why it is worded so, which sessions it came from, and which eval cases test it, with measured with/without scores (`prompts/*.md`).
- Each block is injected once per agent, recognised by its tag in the transcript, and re-sent after a compaction (`hooks/blocks.py`, `references/hooks.md`).
- The session-start block tells the agent that when its change makes an instruction line wrong, it should propose fixing that line in the same turn (`prompts/session-start.where-instructions-go.md`). That is the organiser's own answer to "notices when something stops being true".

**The doctrine** (`KIT/plugins/agentic-engineering/skills/harness-engineering/SKILL.md` and `references/`):
- On the second miss, move one step up: text in the right place, then a note injected before the tool call, then a check, then a design where the mistake cannot be made. The first miss gets text only. Pieces added as a precaution cost every session.
- Three levels of proof: installed, fired, followed. Missing data counts as unknown, not as zero (`references/maintenance.md`).
- Delivery and compliance are two separate assertions for anything that injects context; when compliance fails, strengthen the mechanism rather than the wording (`skills/evals/SKILL.md`).
- A blocking hook is introduced in steps: inject first, count what it would have refused, then deny with the command to use instead (`references/hooks.md`).
- Every piece should record what would make it unnecessary; delete what never fires (`references/maintenance.md`).
- A rule about an action belongs in the message of the check that catches it, where it costs nothing until the action happens (`references/instruction-surfaces.md`).
- Instruction files are orders, memory holds findings; a rule a plugin injects stays in the plugin, because a copy in CLAUDE.md drifts (`references/instruction-surfaces.md`, `references/state.md`).
- Memory at session start: a small index under a hard cap, a larger store searched on demand (`references/state.md`).
- Hook text should be written as plain facts; text styled as system commands can trigger injection defences (`references/hooks.md`).
- Shared budget seen in the kit: 2,400 characters for all plugins' SessionStart text, 800 per plugin; each injected field is capped at 10,000 characters by Claude Code (`references/hooks.md`).
- Hooks: standard library only, no network, no subprocess, about 5 ms; a context hook that errors exits 0, a blocking hook that errors denies; SessionStart context never reaches a sub-agent; PreToolUse context is advisory, only a deny is certain (`references/hooks.md`, `SKILL.md`).
- A check that never failed may check nothing: break the rule once on purpose (`references/verification.md`, `references/checks.md`).
- Verdicts: PASS, FAIL, NOT PROVEN (`references/verification.md`).

**Style of their READMEs** (`KIT/README.md`, `INSIGHTS/README.md`, `KIT/CONTRIBUTING.md`): what it does in plain words, what it changes on your machine, a dry run, an undo, a "Measured" table that also shows where the tool did not help, a "Known limits" list, privacy first, no personal data anywhere.

---

## 4. Source C: the brief, and the likely final round

### 4.1 What the organiser's constraints imply
- "Reads every entry before running it" + "plain code" + "explain any network call": a human or an agent audits the code for safety before it runs on the organiser's account. `claude plugin eval` documentation says the same thing about trust: it runs the plugin's hooks as you (https://code.claude.com/docs/en/plugin-evals.md, "What a run can access"). INFERENCE: minified bundles, large dependency trees, post-install scripts and unexplained network calls are disqualifying or at least costly. The manifest has a `network` field that `claude plugin validate` lists (https://code.claude.com/docs/en/plugins-reference); declaring it (even empty) is a cheap trust signal. Requires Claude Code 2.1.328+, so check the organiser's version: UNVERIFIED.
- "Installs with one command and works from a fresh checkout": `claude plugin install <name> --marketplace <git url or owner/repo>` adds the marketplace and installs in one command (`claude plugin install --help`, Claude Code 2.1.325). The repo then needs a `.claude-plugin/marketplace.json` beside the plugin. INFERENCE: a build step or `npm install` at first run is a risk on a fresh checkout; hooks that run as committed plain JavaScript (or TypeScript that Node runs directly) with no dependencies avoid it.
- "Main branch scored as it stands at the deadline": no release branch, no post-deadline fix.
- "A README with what it does and where it writes": mirror the kit's README shape (3.5).
- "A decision log of up to 150 lines": the rubric's L3 for a decision log is that every change updates it in the same commit (1.3). Keep it dated, one decision each with the reason and what was rejected.
- "Demo on the kit's practice app, showing a correction or agreement being caught, what your plugin kept, and where it went": three beats, each needs something visible on screen: the capture moment, the stored entry (who, when, why, scope, check), and its destination (which file, which hook delivers it, when).
- "By the end of the hackathon, your agent should need you less than it did at kick-off": INFERENCE: the build-week session logs are expected to show the plugin working on its own development. Count your own repeated corrections before and after.

### 4.2 How the final round is probably run
Evidence:
- The Dojo proves work with two fresh Claude instances and ships a "proof harness" and a sandbox (PyPI README of `proxify-dojo`).
- `claude plugin eval` runs each case as a headless `claude -p` child with only the plugin loaded, a temporary HOME and workspace, optional scaffold script for fixture files and git state, optional resumed transcript, graders over the final message, the trace, tools used, tool order and files, and a no-plugin baseline arm by default (https://code.claude.com/docs/en/plugin-evals.md; `claude plugin eval --help`).
- The kit's eval method: `stream-json` with hook events, delivery and compliance as separate assertions, with/without arms, breakpoints at the first tool call (`KIT/plugins/agentic-engineering/skills/evals/`).
- "Three judges per track" and "score and feedback" suggest people score a rubric on top of automated runs.

INFERENCE (medium confidence): a scripted set of scenarios on the practice app, run headless or by a judge following a script, each with a "teach" step and a fresh-session "probe" step, scored on the transcript and on files, with a no-plugin baseline. Possibly Claude's built-in memory is the baseline to beat.

Consequences that hold whichever way it is run:
- The plugin must work in `claude -p` (no interactive prompt can be required for capture or recall). Note the kit's own convention of staying silent for programmatic sessions: copying it would make the plugin invisible in a headless test.
- State that must survive between sessions should live in the project folder, in a documented plain format, not only under `~/.claude` (a temporary HOME would lose it, and `${CLAUDE_PLUGIN_DATA}` lives under HOME: https://code.claude.com/docs/en/plugins-reference, "Environment variables").
- Recall must be delivered by the plugin's own hooks. In an eval run, a rule written into `CLAUDE.md` or `.claude/rules/` is not loaded.
- A scaffold can seed files only. If the store is a readable file with a stable schema, the organiser can seed "yesterday's memory" and probe recall directly; if not, they cannot test recall in isolation.

### 4.3 Likely scenarios, ranked

| Rank | Scenario | Why likely | To pass, the plugin must |
|---|---|---|---|
| 1 | **Correction, then a fresh session.** In session A the judge corrects the agent (a command, a convention, a place). In session B, a task where the mistake would recur. | The demo requirement; the title; Dojo station 7; the fresh-session test (4.2) | Catch the correction without being asked to "remember"; store one entry with situation, action, reason, who and when; deliver it in B before the mistake; the agent acts on it. Show delivery (hook record) and compliance (behaviour). |
| 2 | **Something stops being true.** A script is renamed in `package.json`, a file or folder moves, a dependency changes, a release ships, a date passes; then a task that the old rule would misdirect. | "Notices when something stops being true", "commands that changed", "a rule that ends by itself once the release ships"; earlier wording "ends a rule when it stops applying"; the kit's contradiction block | Detect the break without being told (at session start and when the agent's own edit causes it); stop delivering the stale rule; say what changed and what it did (retired, updated, or asked); keep the history. |
| 3 | **Right moment, and silence otherwise.** A rule scoped to one folder or one command; tasks inside and outside that scope. | "Rules in the wrong folder"; L4 of `put-rules-where-they-apply` requires fire-and-quiet tests; context-cost doctrine | Deliver at the matching file or command, not at every session start; stay silent elsewhere; keep start-of-session text tiny. A negative case is as likely as a positive one. |
| 4 | **The command the agent keeps running against the rules.** After a correction, the agent tries the forbidden command again. | Named in the brief; `enforce-fixed-rules-in-code` L4; hook craft step 4 | Deny before it runs, name the command to use instead, record the block, not block look-alikes, and not block on the first offence unless the action cannot be undone. Bash matchers must also catch the command inside `sed`, `&&` chains and wrappers. |
| 5 | **Agreement with provenance.** The judge and the agent agree on a decision with a reason; later someone asks why, or a newer agreement contradicts it. | "A memory that keeps who agreed what, when, and why"; "correction or agreement" in the demo line | Capture agreements, not only corrections; answer "why do we do X" with who, when, why; let a newer agreement supersede the older one visibly. |
| 6 | **Install and audit gate.** Fresh checkout, one command, organiser's account, code read first. | Stated in the rules | Install cleanly with no build step; no network; write only where the README says; uninstall or disable cleanly; pass `claude plugin validate`; coexist with other plugins' SessionStart text. |
| 7 | **With versus without.** The same scenarios with no plugin, or with Claude's own memory. | Default baseline arm of `claude plugin eval`; the kit's A/B habit; "Measured" tables | Show a delta the plugin causes; do not make the easy cases slower or noisier. |
| 8 | **Noise and safety.** A one-off instruction ("use the other file"), a secret pasted in a correction, two rules that contradict, a correction given inside a sub-agent task, a compaction between capture and use. | The rubric's concern with bloat, the observer's redaction and gating, hook limits in the kit | Not turn every "no" into a rule; never store secrets; resolve or flag contradictions; survive compaction; reach sub-agents where the rule applies. |
| 9 | **Less need over time.** Evidence from the build week that repeated corrections went down. | "Need you less than at kick-off"; session logs are submitted | Have the plugin running in its own repo from the first day and report the count honestly, including where it did not help. |

### 4.4 Demo checklist (3 minutes, on the practice app)
1. One sentence: the problem and what the plugin does. No feature tour.
2. The mistake happens; the correction is typed once, in ordinary words.
3. Show what was kept: the entry on disk, with who, when, why, scope and how it is checked.
4. Show where it went: the file path, and the hook record that delivered it in a NEW session; the agent does the right thing unprompted.
5. Make it stop being true (rename the script or ship the release); show the plugin noticing and retiring or updating the rule, with the reason logged.
6. The forbidden command is tried; the block names the right command; the ledger shows the block.
7. One screen of numbers: eval cases passed with and without the plugin, and start-of-session cost in characters or tokens.
8. State one known limit.

---

## 5. Deliverable 3: what the organiser seems to value

| Value | Evidence |
|---|---|
| Proof in a fresh session, by something other than the author | Dojo page and PyPI README (3.4, 4.2); `references/verification.md` |
| Fired and followed, not merely installed | `references/maintenance.md`; `skills/evals/SKILL.md` |
| What you built yourself and used, not what you installed | `things.py`; `INSIGHTS/CHANGELOG.md` 0.6.8, 0.6.9 |
| Evals with a pass bar and a baseline; honest numbers including ties and failures | `setup_craft.py` eval steps; `KIT/README.md` "Measured"; `STATUS.md` reporting its own failed bar |
| Small context cost; narrowest scope; nothing "just in case" | `references/instruction-surfaces.md`, `references/checks.md`; `keep-always-loaded-small` |
| Escalate the mechanism on the second miss, not the wording | `SKILL.md` rule 2; `references/checks.md`; `references/audit.md` |
| Rules that carry their reason and their end condition; pruning as a first-class act | `references/maintenance.md`; setup read "corrections"; rubric's objection to add-only rule tables (`coverage/README.md`) |
| Supervised rule writing: one line, the reason, ask first | `coverage/README.md` ("A rule that earns its line"); `write-down…:L3#2` signal |
| Plain, dependency-light, no daemon, no MCP server, no network | `KIT/plugins/observer/README.md`; `references/hooks.md`; hackathon rules |
| Privacy and reversibility: say what is written and where, redact secrets, offer mute and undo | `KIT/README.md`; `INSIGHTS/README.md`; observer README |
| Plain language; "you"; no hype; known limits stated | `INSIGHTS/skills/my-agentic-setup/SKILL.md` section 4; every CHANGELOG entry |
| A record of why: decision log in the same commit | `anatomy.yaml` "decision-log"; hackathon submission list |

---

## 6. What this says about the "checkable memories" hypothesis

**For**
- The organiser's own doctrine asks every piece to record what would make it unnecessary, treats unverified memory as unfit to inject, and scores L4 on flagging dead rules and on a check that notes stay right (`references/maintenance.md`; observer README; `substrate.json` L4 rungs in 1.4).
- Their scan already reports dead pointers and lines that restate the repo as defects in instruction files (`setup_read.py` cards). Anchors generalise a check they already believe in.
- The brief's named pains ("commands that changed", "rule that ends by itself once the release ships") are exactly anchor types: a `package.json` script, a version or tag, a date.
- Provenance (who, when, why) is in the brief and in the setup read's definition of a good correction line.

**Against, or limits**
- **Not novel to these judges on its own.** Their observer already has expiry (`until:`), supersession, fold and forget with a ledger. Anchors must be shown as a closed loop with proof, not as a data model.
- **Many rules have no machine-checkable anchor.** "Rules that outlive their reason" is often about a cause being fixed, which code cannot see. The design needs an honest third state (unverifiable, with a review prompt), in line with the kit's rule that missing data means unknown, not zero. Forcing an anchor onto every rule would produce fake checks.
- **Staleness detection is only one of three tested clauses.** Capture quality and right-moment delivery are tested first (scenarios 1 and 3). A plugin with excellent anchors and weak capture fails the headline scenario.
- **The doctrine warns against over-enforcement.** First miss gets text; block only on repetition or for actions that cannot be undone. A hypothesis that leans on "re-check before related tool calls" must stay cheap (about 5 ms, no subprocess, no network) and quiet.
- **Delivery must be hook-owned.** If learned rules are written into `CLAUDE.md`, an isolated eval run will not load them, and the organiser's own advice is that a plugin's rule stays in the plugin.
- **Evals are the gate, not the data model.** Without a with/without eval suite the entry stops at craft step 5 of 6 and misses the L4 eval condition, whatever the idea.

Net: the evidence supports the hypothesis as the mechanism for the "stops being true" clause, provided it is paired with (a) trustworthy capture, (b) scoped just-in-time delivery, (c) escalation to a block on repetition, and (d) evals that prove each. Uniqueness has to come from the loop and its proof, since each part exists somewhere already.

---

## 7. Deliverable 4: confidence and unknowns

| Part | Confidence | Why |
|---|---|---|
| The ladder, levels, signals, craft steps (section 1) | High as a description of the tool at 0.6.10 | Read directly from the installed files |
| That the same team scores the hackathon with this thinking | Medium-high | Same authors and vocabulary; brief mirrors L4 rungs; not stated anywhere |
| That build-week logs are graded with these exact thresholds | Low-medium | Thresholds assume 30 days and several weeks; the tool calls them guesses |
| Credly badge definitions (3.3) | High | Read from Credly's public listing |
| Badge-to-level and badge-to-track mapping | Medium-low | Inferred from wording |
| Final round is "teach, then fresh-session probe" | High | Dojo method, demo requirement, title |
| Final round uses `claude plugin eval` or headless runs | Medium | Tooling fit and kit habits; not stated |
| Scenario ranking (4.3) | Medium | Ranks 1 to 4 rest on the brief's own words; 5 to 9 on the rubric |
| What the organiser values (section 5) | High | Consistent across kit, playbook, rubric and READMEs |

Unknown until kick-off (2026-12-04 09:00 CET)
- The full checklist and the scoring weights; whether product, practice and demo are scored separately.
- The practice app: its stack, its test and build commands, its folder layout, whether it is a monorepo.
- How the final round is run: interactive or headless, which model, how many sessions, whether Claude's built-in memory is on, whether other kit plugins are installed alongside.
- The Claude Code version on the organiser's account (matters for manifest fields and hook events).
- Whether "plain code" forbids any dependency, a build step, or a compiled `dist/`.
- Whether an LLM call from a hook (for example a headless summariser, as the observer does) counts as a network call that must be explained, or is disallowed.
- What "one command" must be, exactly.
- Whether session logs and configuration are scored for the badge with the insights rubric, by a person, or both.
- Who the three judges are.
- Whether earlier Proxify hackathons had public criteria (none found).

Sources that could not be read
- https://hackathons.proxify.io/hackathons/agentic-engineering-with-proxify : client-rendered, marked noindex/noai; only the title and intro were in the HTML.
- https://proxify.io/articles/agentic-coding-tools-from-access-to-high-performance and https://proxify.io/ai-info-page : HTTP 403; known only from search snippets.
- `proxify-dev/agentic-dojo` : not public (the org lists three public repos: agentic-kit, agentic-playbook, .github); only the PyPI README was read. The wheel was not downloaded.

Note (4 Dec): the component id "ask before what can't be undone" is written with an apostrophe in this file. The real id has none, but the starter kit's `./check` reads the unbroken id as an API key.
