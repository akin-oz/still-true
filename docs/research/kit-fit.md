# Fit brief: a "never say it twice" plugin that is worth adding to agentic-kit

Written 2026-12-01 from three reader reports (kit-conventions.md, kit-overlap.md, kit-maintainers.md, same folder) and spot checks in the clone.
`K/` is the local clone of proxify-dev/agentic-kit at 5669ffc; `HE/` is `K/plugins/agentic-engineering/skills/harness-engineering/`.
"Thin" marks a point with weak evidence. Section 9 says where the readers disagreed and which one the source supports.

## 1. The gap the kit has

- Nothing in the public kit keeps a learned rule true. observer files corrections as private rows that no code checks and the model never sees (`K/plugins/observer/README.md`: rows are raw and unverified, so never injected). insights finds missing scripts, version drift and dead pointers by code, but only when asked, on at most 5 projects, and it edits nothing. agentic-engineering delivers seven fixed texts and asks the model, in words, to notice a rule line its change made wrong.
- The maintainers have already written the specification as advice and enforce none of it in code: move up one level on the second mistake (`HE/references/checks.md`), write with each piece what would make it unnecessary (`HE/references/maintenance.md`), installed is not fired is not followed (`HE/references/audit.md`), an action that cannot be undone needs a deny (`HE/references/channels.md`).
- insights names this exact tooling as Level 4 of its practice `write-down-what-it-cannot-know` (`K/plugins/insights/scripts/v15/substrate/context.yaml`, lines 348-420).
- So the open slot is small and specific: a model-free loop over rules kept as reviewable files in the project, each with its reason and a check that code runs against the repository, that says a rule is stale when the repository stops agreeing with it, puts a live rule in front of the agent at the matching tool call, and moves a twice-broken rule from a note to a deny.
- The observer's own prompt states the missing half: a correction should resurface at a future tool call containing its anchor (`K/plugins/observer/agents/observer.md`), but its only PreToolUse hook matches Read (`K/plugins/observer/hooks/hooks.json`).

## 2. What the plugin must have to belong

| # | Requirement | Traceable to |
|---|---|---|
| 1 | Truth is decided by plain code. Each rule carries a check that reads files only: a script named in package.json, a Makefile or justfile target, a path that exists, a dependency version, a string in a file, a date. A check that cannot run reports "can't tell", never fresh and never stale. | `HE/references/checks.md` (never give a model a linter's job); `HE/references/hooks.md` (no network, no subprocess in a hook); `HE/references/maintenance.md` (missing data is unknown, never zero) |
| 2 | Rules are small files in the repository that a person reviews and commits: situation, action, check, reason, origin (date, session, the person's words), and what would retire it. Stale is computed from the repository each time, never stored. Hooks write nothing into the repository. | `HE/references/state.md` (the repo is the record); the five fields insights already asks of a good rule line (`setup_read.py`, `LINES`, on main); `HE/references/maintenance.md` |
| 3 | It shows something in its first session on a repository it has never seen. It checks the checkable lines already in CLAUDE.md and AGENTS.md (commands, paths) and names the line that broke at the moment an edit breaks it (PostToolUse on the file the line depends on), or in one start line when the change came from outside. This is the code form of a rule the kit now gives the model in words. | `K/plugins/agentic-engineering/prompts/session-start.where-instructions-go.md` (frontmatter: contradiction 1.00 with the line, 0.22 without; no code finds the line); insights does the same check on demand only |
| 4 | Delivery copies the kit's pattern. One line with its own bracket tag at the matching tool call, once per agent and again after a compaction (found by reading the transcript, nothing written), and only for a rule whose check passes now. One start line of at most 40 tokens with a count and the command that lists stale rules, repeated on SubagentStart. A program's session gets the start line only; an `EVAL_` variable opts in. | `HE/references/hooks.md` (inject once per agent; a person or a program; many plugins at once); `HE/references/channels.md`; `K/plugins/agentic-engineering/hooks/blocks.py`, `session_origin.py` |
| 5 | The ladder is visible. First occurrence: recorded only. Second occurrence of the same correction: a note at the call. A deny is set per rule by the person, only for what cannot be undone or has no exception; its reason names the command to type instead; before it is switched on the plugin shows how many recorded calls it would have refused. A context hook exits 0 on its own error; a blocking hook denies on its own error. | `HE/references/checks.md` (the mechanisms; pick the check); `HE/references/hooks.md` (introduce a blocking hook in steps; how hooks break); `HE/assets/hook.py` |
| 6 | Capture has no model pass of its own and passes an evidence gate. The agent in the session proposes a rule through a CLI verb; code confirms that the quoted words are in the person's prompts in the transcript and that the check resolves today; nothing is written without the person's yes. | `K/plugins/observer/scripts/summarize-session.py` (`gate_files_modified`: 21% of model-named paths were false); pull request 46 (decided by code, not by the reader) |
| 7 | Every write is announced and reversible: a preview or `--dry-run`, hide instead of delete, one command to restore, mute per folder. It proposes a fix to a CLAUDE.md line; it does not edit one. | `K/README.md` (`ak setup --dry-run`, `undo`); `K/plugins/observer/README.md` (forget is never delete, `--confirm`, `mute --here`) |
| 8 | It has the kit's shape and can be carried in one move: `plugins/<name>/` layout at the repo root, `plugin.json` with `"visibility": "public"` and a `setup` block (`summary`, `gives`, `changes`, `needs.bins`), `bin/<name>` with a `.cmd` twin whose plain output ends on `hint:` and takes `--json`, `prompts/<moment>.<name>.md` with a `why`, MIT, a self-listing `marketplace.json` with source `./`. No MCP server, nothing left running, no other plugin needed, no edit outside its folder. | `K/plugins/ak/src/ak/setup/catalog.py`; `K/plugins/tracer/tests/test_names.py`; `K/CONTRIBUTING.md` lines 10-14; `K/plugins/ak/tests/test_cli_output.py` |
| 9 | Tests run the hooks the way Claude Code does: the exact hooks.json command, a JSON payload on stdin, `CLAUDE_PLUGIN_ROOT` set, a throwaway HOME; tables of cases and non-cases; one test that the start line stays in budget; invented fixtures only. | `K/plugins/agentic-engineering/tests/conftest.py`, `test_on_edit.py`; `HE/references/hooks.md` (test it the way Claude Code runs it) |
| 10 | The README proves it the house way: it opens on a real stale rule caught, with a number and a date; a table of what you ask, what Claude runs, what came back; what Claude is told and when, with sizes; where it writes and that nothing leaves the machine; known limits (an edit made through Bash is not seen); installed, fired and followed counts for its own rules. | `K/plugins/modes/README.md` lines 49-56; `K/plugins/insights/README.md` (Privacy); `K/plugins/insights/CHANGELOG.md` (Known limits); `HE/references/audit.md` |

One fact to design around: PreToolUse context is shown next to the tool result, after the call ran (`HE/references/channels.md`, line under the first table). A note informs the next call, not this one. Only a deny stops a command.

## 3. What it must avoid

Duplicates of observer:
- A model pass at session end, or any model call of the plugin's own. A private store in the home folder. Search, timeline, get. A digest at session start. A Read-hook pointer. Fold, forget and patterns over rows.
- Pushing learned text into context unasked. The maintainers measured it and removed it: up to ten rows beside every Read, used once in 623 firings (`K/plugins/observer/hooks/file-context.py`).

Duplicates of the other neighbours:
- agentic-engineering's after-edit lint (over 200 lines, a dead link, an AGENTS.md Claude will not read) and its seven blocks. insights' one-off page and level.
- The unpublished memory plugin's ground: notes that surface at session start and on a file edit, trial rules harvested from observer (`K/plugins/ak/src/ak/ui.py` lines 160-162; `K/plugins/observer/src/observer/cli.py` lines 375-397). Do not pitch this as memory. Do not use the `ak memory` verb or the `.agents/memory/` path.

Breaches of the kit's values:
- A model that decides staleness, matching or blocking.
- A core that is a Claude Mod, an MCP server, a background process, or anything that installs at session start.
- A hook that runs a command or touches the network, has no timeout, denies on a false positive with no command to type instead, or puts model-facing words in `systemMessage` alone (`K/plugins/agentic-engineering/tests/test_hook_output_fields.py`).
- Blocking as a default, or a deny that was never first watched as context.
- A copy of a delivered rule written into CLAUDE.md. The kit says a rule a plugin injects stays in the plugin, because the copy drifts (`HE/references/instruction-surfaces.md`, last line; `K/plugins/agentic-engineering/prompts/before-edit.instruction-files.md`).
- Any write to CLAUDE.md, AGENTS.md, `.claude/rules/` or `~/.ak` without a yes. Any edit to `marketplace.json`, `kit.json`, a version, or another plugin.
- Personal names, machine paths, real transcripts or secrets in code, tests, fixtures or commits (`K/CONTRIBUTING.md` lines 14, 33).
- Claims that are not shown: a rule counted as working because it is installed, a threshold stated as a fact, no known limits.

## 4. Integration points worth their coupling

1. **agentic-engineering's delivery pattern and hook template. Copy, no runtime link.** `HE/assets/hook.py` already handles the hard parts: once per agent per compaction, a subagent's own transcript, a program's session, deny on error. Worth it: it saves hours and is the house style for this mechanism.
2. **`ak plugin ls · inspect · log` and the transcript's hook records as the proof of fired and followed. No work, no link.** `ak plugin` reads hooks.json and transcripts; a unique first-line tag is enough to be attributed (`K/plugins/ak/README.md`). The recorded calls are also the input for "this deny would have refused N calls".
3. **The contradiction line. A complement, not a link.** agentic-engineering tells Claude to propose a fix when its change makes a rule line wrong. This plugin finds the line by code and says which one; with both installed the instruction and the finding meet, and alone each still works.
4. **insights' vocabulary. File format only.** Use its five fields for a rule. Do not promise a level move: its parts need the person's own commits in 3 different weeks, and it reads CLAUDE.md, AGENTS.md and `.claude/rules/`, not a plugin's folder. Thin: nobody ran insights on plugin-made rules.
5. **Optional, after the core: an `import` verb and an `ak` mount.** `observer search --type correction --json` yields candidates (the flags exist in `K/plugins/observer/src/observer/cli.py`); they enter as proposals through the same evidence gate, skipped when observer is absent. The `ak` mount is a `cli` block plus a small Python click file.

Not worth it: tracer as a source (its search is a slow text scan with no JSON; `transcript_path` in the hook payload is cheaper), and any write into observer's store.

## 5. Runtime recommendation

**Command hooks, not function hooks, for everything that matters.**
- A Claude Mod loads only with `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS=1`. `ak setup` writes it; `/plugin install` does not; without it the module is absent and an interactive session says nothing (`K/README.md` lines 185-186, 207-209; `K/plugins/modes/README.md` line 9).
- Checked on the developer's machine today: Claude Code 2.1.325, and the variable is not in `~/.claude/settings.json`. The organiser's machine is unknown. A plugin that does nothing, silently, in the final round is the worst outcome.
- Command hooks can already do all the core needs: context at a call, a deny with a reason, a start line. The kit's own split is the model: core on command hooks, extras in a mod behind `depends_on: ["settings.function-hooks"]` (`K/plugins/agentic-engineering/README.md` lines 128-130).
- In 14 hours, ship no mod. If time is left, one slash command, declared optional.

**Python 3.10+, standard library only, started through `uv run`, for the hooks, the checks and the CLI.** This goes against the developer's preference, so the reasons in order of weight:
1. It is the only precedent. Every command hook in all four plugins that have one is the same string, and the kit's hook reference gives that string as the rule (`HE/references/hooks.md`, "Start it with one interpreter and no shell").
2. A hook started with `node` can fail to start on the organiser's machine. tracer's own source says a hook's PATH is often a GUI app's PATH without nvm's or volta's node, and carries about 70 lines of Python to find one (`K/plugins/tracer/hooks/convo-index-stop.py` lines 53-122). The hook reference adds that a blocking hook that never starts lets the call through. The headline feature would fail with no sign.
3. One owner for one decision. The hooks need the checks at the call and the CLI needs the same checks. Two languages means two copies, or a node process started from every hook.
4. Lowest cost to carry: no build step, no committed bundle, no freshness test. The `ak` mount needs a Python click file in any case. `uv` is the kit's one stated requirement.
5. The work is JSON, regular expressions and file reads: roughly 800 to 1,000 lines plus tests. The template gives the hardest 130.

If the developer keeps TypeScript anyway, the only shape with a precedent is tracer's engine: one committed `dist/<name>.mjs` built by esbuild, imports from `node:*` only, floor 22.13, `needs.bins: ["node>=22.13"]`, a test that rebuilds and compares. Hooks started by `node` would be a first in the kit and need a maintainer's yes (section 8, question 2). A TypeScript engine behind Python hooks is the worst of the three.

Thin: nobody has confirmed what the organiser's machine has (uv, Node, the variable, terminal or Desktop). Ask before the build starts.

## 6. Candidate names

Kit names are literal role nouns or plain plurals (tracer, observer, modes, insights, web), and its own skill asks for no metaphor.

| name | for | against |
|---|---|---|
| `rulebook` | says what it holds; no use anywhere in the kit; reads well as a command (`rulebook check`, `rulebook ls --stale`) | names the store, not the check |
| `checker` | literal role noun beside tracer and observer | generic; insights uses the word for an internal step |
| `verifier` | same pattern | in the kit, verification means testing the agent's result |
| `upkeep` | the maintenance idea in one plain noun | says little alone |
| `rules` | plain plural like modes | collides in speech with `.claude/rules/` |

Taken, so not free: memory, vault, brain, ledger, witness, shadow, and `keeper` (the gateway's port-holding process, `K/gateway/docs/operations.md`), which one reader proposed. `anchors` is observer's word for literal strings a tool call would contain; this plugin means something else by it, so call the field `check`.

## 7. Verdict on the working hypothesis

**Keep it, with five changes.** Provenance plus a machine check plus recall at the action plus blocking is the slot all three readers found open, and it is the kit's own written ladder turned into code. As stated it is incomplete in ways the maintainers would notice.

1. **Say how a rule is learned.** The hypothesis is silent. The kit's answer is: no model pass of its own, the first occurrence is only recorded, the second promotes, and code confirms the evidence before anything is stored. Thin: no kit measurement shows that an agent proposes rules reliably when corrected; this is the least proven part and needs its own before-and-after.
2. **Add a cold start.** On the organiser's machine the plugin has learned nothing. Checking the lines already in CLAUDE.md and AGENTS.md gives a result in the first session and is the clearest "notices when something stops being true".
3. **Make "recalled at the moment of action" exact.** One tagged line, once per agent per compaction, only for a rule whose check passes now. A stale rule is never delivered as a rule; it is reported as stale, with the reason in words, when its check breaks.
4. **Turn "optional blocking" into the ladder.** Note first, then a count of calls it would have refused, then a deny per rule that names the command to type instead, only for what cannot be undone.
5. **Derive staleness, do not store it, and prove the loop.** Stale is a function of the rule and the repository. Report installed, fired and followed for the plugin's own rules, and "can't tell" where a check cannot run.

Lead the pitch with "checked against the repository" and "refused the second time", not with memory.

## 8. Open questions for the maintainers

1. Is the kit open to a plugin from outside at all? None has arrived that way, contributors may not edit `marketplace.json` or `kit.json`, and the repo is published from private sources. Would a short proposal issue first, then one self-contained folder, be the right order?
2. Must a command hook be Python standard library through `uv run`, or would a hook started with `node` and a committed bundle be accepted?
3. What does the machine in the final round have: uv, Node 22.13 or newer on a hook's PATH, `CLAUDE_CODE_ENABLE_FUNCTION_HOOKS`, which Claude Code version, terminal or Desktop?
4. Where should a project's rules live: a folder of the plugin's own in the repo, `.claude/rules/` with `paths:`, or lines in AGENTS.md? The kit says a rule a plugin injects stays in the plugin, while insights only credits the other two.
5. How should this relate to observer and to the unpublished memory plugin? Does that plugin already check a note against the repository, expire it on a condition, or block a call?
6. Is an opt-in, per-rule deny acceptable from a contributed plugin? Are `claude plugin eval` cases required, and can contributors read `plugins/EVALS.md`, `plugins/HOOKS.md` and the private-word scan's rules?

## 9. Where the readers disagreed, and what the source says

- **Hooks never block (maintainers) or block in steps and deny on error (conventions).** The source supports conventions. "Never blocks" describes observer's and tracer's own hooks. The kit's skill teaches the deny, its template denies on its own error (`HE/assets/hook.py`), and modes ships one. Context hooks fail silent; blocking hooks fail closed.
- **Write rules into AGENTS.md or `.claude/rules/` (overlap) or keep them in the repo without touching those files unasked (conventions, maintainers).** The kit's text decides against copying a delivered rule into CLAUDE.md. A plugin-owned folder in the repo satisfies both the repo-as-record rule and the no-copy rule. It costs the insights credit (question 4).
- **Read observer's correction rows when present (maintainers) or treat them as optional import only (overlap).** Both hold if the rows enter as proposals through the evidence gate. observer's README rules out injecting them as they are.
- **59 pull requests (conventions) or 55 (maintainers).** 55: checked with `gh` today (47 merged, 5 open, 3 closed; numbers 20, 21, 24, 25 are issues). Seven came from forks, three merged.
- **`keeper` as a name (overlap).** Already the gateway's process name; dropped.

## 10. What is still thin

- That the kit's maintainers judge the hackathon. The repo never mentions it.
- That any outside plugin would be adopted. There is no precedent either way, main has not moved since 18 Nov 2026, and four outside pull requests have no reply.
- What the unpublished memory plugin does. If it already checks notes against the repository, the gap in section 1 is narrower than it looks from public files.
- Whether the function-hooks variable is still required on current Claude Code, and whether `.claude/rules/` with `paths:` loads as documented (the kit's own skill marks it unchecked).
- No reader ran a kit test suite or a hook; every claim here is from reading source, plus two `gh` counts and local version checks.
