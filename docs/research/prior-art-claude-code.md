# Prior art for "Never say it twice": what already exists for Claude Code

Research angle: inventory of built-in features, official plugins and community tools, tested against the working hypothesis ("checkable memories": provenance + machine-checkable anchor + staleness on a broken anchor).
Data fetched 2026-12-01. Star counts and last-push dates come from the GitHub REST API on that day. Anything marked UNVERIFIED was not confirmed from a primary source in this run.

## 1. Verdict in plain words

**Does a Claude Code plugin with verified, self-expiring rules already exist? Not as one product, but each half exists, and the "checkable memory" idea itself is not new.**

- **Verified memory exists.** `bettermemory` is installable as a Claude Code plugin and re-checks "declared claims" (`path`, `path::symbol`, `path::NAME=literal`) against the working tree; a claim that stops being true is flagged. https://pypi.org/project/bettermemory/ , https://github.com/0Mattias/bettermemory
- **Memory that retires itself from the repo exists.** `Muninn` is a Claude Code plugin that reads commit diffs and retires a recorded decision when the value it named leaves the code; it also turns CLAUDE.md rules into enforced permission settings. https://github.com/illien-dev/muninn , https://github.com/illien-dev/muninn/blob/main/docs/technical-overview.md
- **Self-expiring rules exist.** `session-orchestrator` puts an `expires-at` date in `.claude/rules/*.md` frontmatter and requires every auto-generated rule to carry `learning-key` (provenance), `expires-at` and a path scope. https://cdn.jsdelivr.net/npm/session-orchestrator@5.17.0/docs/rule-authoring.md , https://github.com/Kanevry/session-orchestrator
- **Deterministic "is this rule file still true" linting is crowded.** At least eight small CLIs check CLAUDE.md/AGENTS.md paths and `npm run x` scripts against the repo with no LLM (section 4.3).
- **Anthropic ships an on-demand audit.** `/doctor prompt-audit` looks for "references to files or commands that don't exist" (model-driven, manual, v2.1.283+). https://code.claude.com/docs/en/memory

**Corrected 1 Dec (re-check at source):** learned rules with provenance as team-reviewable repo files **are taken**: Trail-Code (11.5k stars) and SCAR do this (see "Re-check on 1 Dec" at the end). Condition-based expiry is **partly taken** by Selvedge (dependency-version review triggers). Still not found: a rule that **ends or stops being enforced** on a git tag, a merged branch or a `package.json` version; a **deny re-checked against the repo** at the tool call; deterministic **expect-error** rules. The original sentence said none of the closest tools is popular; Trail-Code disproves that.

Limits of this search: GitHub repo search matches only names/descriptions; the Anthropic community marketplace (2,280 plugins) was filtered by keyword on name/description only, not read plugin by plugin. https://github.com/anthropics/claude-plugins-community

## 2. Built into Claude Code today

All from https://code.claude.com/docs/en/memory unless another URL is given.

| Feature | How it works | Relevant limits |
|---|---|---|
| CLAUDE.md hierarchy | Managed policy, `~/.claude/CLAUDE.md`, `./CLAUDE.md` or `./.claude/CLAUDE.md`, `./CLAUDE.local.md`; ancestor files load at launch, subdirectory files load on demand when Claude reads a file there; all concatenated, not overriding. | Docs: "They aren't enforced configuration." Delivered as a user message, "no guarantee of strict compliance". |
| `@path` imports | Expand into context with the importing file; max depth four hops; external imports need a one-time approval. | Imports do not reduce context cost. |
| `.claude/rules/*.md` with `paths:` | Path-scoped rules load when Claude reads/writes/edits a matching file. | "`paths` is the only field Claude Code reads from a rule"; other fields are ignored without an error. So extra frontmatter (expiry, anchors, provenance) is tolerated but has no native effect. |
| Auto memory | On by default. Claude writes typed notes (`user`, `feedback`, `project`, `reference`); `feedback` = "corrections you give Claude". Stored at `~/.claude/projects/<project>/memory/` with a `MEMORY.md` index (first 200 lines or 25KB loaded). Claude Code stamps a `modified` ISO timestamp in frontmatter. | Machine-local, not in the repo, not shared across machines. No who/why fields, no checks against the repo, no expiry. Docs say Claude "skips anything it can derive from the codebase". |
| `/memory` | Lists memory files, toggles auto memory, opens the auto memory folder. | Viewer/editor only. |
| `/doctor prompt-audit` | Claude audits CLAUDE.md, CLAUDE.local.md, AGENTS.md and `.claude/` rules/skills for old-model instructions, nonexistent files or commands, contradictions; proposes edits. Needs v2.1.283+. | Manual and model-driven (runs through the bundled `/claude-api` skill); not continuous, not deterministic. |
| `/init`, `/doctor` trims | Generate or trim CLAUDE.md. | Not learning. |
| AGENTS.md | Read when no CLAUDE.md exists (v2.1.277+). | `InstructionsLoaded` hooks do not fire for AGENTS.md read this way. |
| Hooks (the enforcement primitive) | `PreToolUse` can return `deny`, `ask`, `allow`, `defer` and `updatedInput` to rewrite a tool call. `InstructionsLoaded` reports which rule file loaded and why (observability only, no decision control). `FileChanged` runs when a watched literal filename changes on disk, whoever changed it. https://code.claude.com/docs/en/hooks | Primitives only: nothing learns rules or checks them. |
| Mods | Newer TypeScript extension type: "observe, rewrite, or answer tool calls", draw a band above the prompt. https://code.claude.com/docs/en/plugins/mods/overview (listed in https://code.claude.com/docs/llms.txt) | Not examined in depth here; claude-reflect already ships a mod (section 4.1). |

Anthropic-maintained plugins in this area (https://github.com/anthropics/claude-plugins-official, 48,786 stars, pushed 2026-11-30; marketplace lists 317 plugins):

| Plugin | What it does | Source |
|---|---|---|
| `hookify` | Rules as markdown files `.claude/hookify.<name>.local.md` with frontmatter (`event`, `pattern`, `action: warn|block`); Python regex engine on PreToolUse/PostToolUse/Stop/UserPromptSubmit. `/hookify` with no arguments analyzes the conversation for behaviors "you've corrected or been frustrated by". Last commit to the folder 2026-10-26. | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify |
| `claude-md-management` | Skill `claude-md-improver` "audits CLAUDE.md files against current codebase state"; command `/revise-claude-md` captures session learnings. Prompt-only (a SKILL.md and a command file, no code). Last commit 2026-02-20. | https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-md-management |
| `learning-output-style`, `explanatory-output-style` | Teaching modes for the human; no project memory. | marketplace.json in the same repo |
| `remember` (third party, listed in the official marketplace) | Hooks save sessions; Claude Haiku compresses them into daily/weekly summaries injected at SessionStart. 217 stars, pushed 2026-11-30. | https://github.com/Digital-Process-Tools/claude-remember |
| `serena` (external plugin) | MCP toolkit with a simple memory system. 31,855 stars. Memory location `.serena/memories/` is UNVERIFIED in this run. | https://github.com/oraios/serena |

Nothing named "memory" is maintained by Anthropic in the official marketplace. https://github.com/anthropics/claude-plugins-official/blob/main/.claude-plugin/marketplace.json

## 3. Feature matrix

Columns: (a) captures corrections automatically; (b) provenance who/when/why; (c) deterministic staleness check against the repo; (d) expiry on a condition (date or release); (e) folder scoping; (f) hook enforcement (block/rewrite); (g) no network, no own model calls, no background server; (h) reviewable files inside the project.
Y = yes, P = partly, N = no, ? = not verified. Evidence and URLs are in section 4.

| Tool | Stars | Last push | a | b | c | d | e | f | g | h |
|---|---|---|---|---|---|---|---|---|---|---|
| CLAUDE.md + `.claude/rules` (built in) | n/a | n/a | N | N | N | N | Y | N | Y | Y |
| Auto memory (built in) | n/a | n/a | Y (model decides) | P (`type`, `modified`) | N | N | N | N | Y | N (`~/.claude`) |
| `/doctor prompt-audit` (built in) | n/a | n/a | N | N | P (model, manual) | N | n/a | N | P (uses the session model) | n/a |
| hookify (Anthropic) | n/a | 2026-10-26 | P (manual `/hookify`) | N | N | N | P (file_path regex) | Y | Y at run time | Y (`.local.md`) |
| claude-md-management (Anthropic) | n/a | 2026-02-20 | P (manual) | N | P (model) | N | N | N | P | Y |
| **bettermemory** | 0 | 2026-11-28 | P (model calls `memory_write`; Stop-hook audit) | P (origin repo/branch, entry label, attestations) | **Y** (declared claims) | N (30-day TTL for episodes only) | P (repo/worktree scopes) | N | P (local, no model, but an MCP server; Python) | P (markdown; default `~/.claude-memory/`) |
| **Muninn** | 7 | 2026-11-30 | Y (keyword rules, no model) | P (`origin: user_said`, trust, date, commit) | **Y** (commit diffs) | N | N (directory cue removed) | **Y** (`compile && apply`) | P (no model/cloud; downloads a Rust binary on first SessionStart) | P (`.muninn/` markdown mirror, gitignored) |
| **session-orchestrator** | 53 | 2026-11-24 | P (auto-generated rules from learnings) | P (`learning-key`) | N | **Y, date only** (`expires-at` + sweep) | Y (required for generated rules) | ? | ? | Y (`.claude/rules`) |
| claude-mem | 120,888 | 2026-11-30 | P (records all tool activity) | P (observation IDs, timestamps) | N | N | P (per-folder context files) | N | N (Bun worker, model calls, Chroma) | N (`~/.claude-mem/`) |
| claude-reflect | 1,995 | 2026-10-03 | Y (regex hook per prompt) | P (confidence score) | N | N | P (global vs project file) | N | P (`/reflect` and the mod use a model) | Y (CLAUDE.md) |
| ECC continuous-learning-v2 | 313,622 | 2026-11-30 | Y (observer) | P (confidence) | N | P (`/prune` expired pending instincts) | P (project-scoped instincts) | ? | N (observer daemon) | N (`~/.local/share/ecc-homunculus`) |
| pro-workflow | 2,971 | 2026-09-29 | P (Claude proposes, you approve) | ? | N | N | N | P | ? | N (`~/.pro-workflow/data.db`) |
| claude-memory-compiler | 1,327 | 2026-04-06 | P | N | P (LLM lint) | N | N | N | N (Agent SDK) | Y |
| claude-code-auto-memory | 160 | 2026-04-18 | N (tracks file changes) | N | P (agent rewrites CLAUDE.md) | N | Y (subtree CLAUDE.md) | N | P (spawns an agent) | Y |
| learned-behavior | 0 | 2026-04-25 | Y (behavioral, no LLM) | P (observation counts) | N (time decay) | P (decay to dormant) | P (per workspace) | N | Y | N (`~/.local/share`) |
| eidetic | 15 | 2026-11-19 | Y (LLM at session end) | P | P (dead wikilinks, age) | N | N | N | N | P |
| ctxlint (YawLabs) and seven similar linters | 13 / 0–41 | 2026-11-30 | N | N | **Y** | N | n/a | N | Y | n/a |
| agnix | 502 | 2026-11-30 | N | N | P (config validity, 763 rules) | N | n/a | N | Y | n/a |
| dead-rules-audit (karanb192/claude-code-hooks) | 590 | 2026-11-26 | N | N | N (measures compliance) | N | N | N | ? | ? |
| memory-toolkit | 14 | 2026-11-01 | Y (Haiku watcher) | P | N | N | Y (`.claude/rules/<domain>.md`) | N | N | Y |
| aria-knowledge | 19 | 2026-11-18 | P (staged for human review) | Y (claims provenance + audit log in repo) | N | N | ? | N | ? | Y |
| episodic-memory (obra) | 510 | 2026-11-22 | N (indexes conversations) | N | N | N | N | N | N (Haiku summaries) | N |
| superpowers (obra) | 330,722 | 2026-11-28 | N (skills framework, no memory) | N | N | N | N | N | n/a | n/a |
| basic-memory | 4,788 | 2026-11-29 | N | N | N | N | N | N | P (MCP server) | P (`~/basic-memory` default) |
| mem0 / OpenMemory | 69,741 | 2026-11-27 | P | N | N | N | N | N | N | N |
| Letta claude-subconscious | 2,920 | 2026-09-25 | P | N | N | N | N | N | N (`LETTA_API_KEY`) | N |
| ByteRover CLI (ex-Cipher) | 4,944 | 2026-06-25 | P | N | N | N | N | N | N | P |
| Graphiti / Zep | 33,203 | 2026-11-30 | N | N | N | P (validity windows via LLM) | N | N | N | N |
| agentmemory | 30,695 | 2026-11-30 | P | ? | N | ? | N | N | N (memory server) | N |
| Hindsight | 64,274 | 2026-11-30 | P | N | N | N | N | N | N (server + LLM) | N |
| supermemory plugin | 2,803 | 2026-11-25 | P | N | N | N | N | N | N (cloud API key) | N |
| cc-safety-net / dcg / tdd-guard | 2,130 / 6,382 / 2,397 | 2026-11 | N | N | N | N | N | Y (static packs) | Y | n/a |

## 4. Evidence per tool

### 4.1 The three closest to the working hypothesis

**1) bettermemory — closest on the core idea (checkable memory).**
- Repo https://github.com/0Mattias/bettermemory : 0 stars, created 2026-05-13, pushed 2026-11-28, Python, MIT. PyPI shows 147 releases, latest 8.0.0. https://pypi.org/project/bettermemory/
- Install is two Claude Code commands: `/plugin marketplace add 0Mattias/bettermemory`, `/plugin install bettermemory@bettermemory`. (PyPI page)
- Self-description: "Stored facts get checked against the filesystem and git *before* the model relies on them". (PyPI page)
- Each hit carries a staleness verdict: calendar age, whether cited paths exist, commits landed since last confirmation, how the record entered the store. Declared claims are re-checked against the working tree. (PyPI page)
- Deterministic lexical search, no embeddings; one markdown file per memory; SQLite index is a derived cache. (PyPI page)
- Hooks exist (Stop-hook audit, prompt-recall pointer, SessionStart hint) but memory is "a tool call, not an injection"; no PreToolUse blocking found. https://github.com/0Mattias/bettermemory/blob/main/docs/internals.md
- Store defaults to `~/.claude-memory/`; episodes have a 30-day TTL; no rule expiry found. (internals.md)
- **Honest overlap:** this is the working hypothesis's anchor idea, already built and benchmarked, including value-level claims (`NAME=literal`). **Differences:** it is a memory the model queries through MCP, not rules that are enforced; no condition-based expiry; no block/rewrite; Python MCP server rather than plain TypeScript hooks; default store is outside the repo; "who agreed and why" is not a first-class field.

**2) Muninn — closest on "notices when something stops being true" plus enforcement.**
- Repo https://github.com/illien-dev/muninn : 7 stars, created 2026-09-17, pushed 2026-11-30, Rust, AGPL-3.0.
- Hooks only, not MCP. Session end: keeps "decisions, rules, corrections and dead ends" using rules over the words of a message, no model. Each prompt: returns matching records, max 700 tokens, with dates. (README)
- Staleness: when a commit changes a value, "The decision that named the old value is retired on its own." Only commits count; uncommitted edits are deliberately ignored. (README; https://github.com/illien-dev/muninn/blob/main/docs/scope.md)
- Enforcement: `muninn compile && muninn apply` turns a CLAUDE.md line into a permission setting after user approval. (README; technical-overview.md)
- Record header shows provenance fields: `origin: user_said · trust 3 · <timestamp> · RETIRED (superseded)`. (technical-overview.md)
- Storage: SQLite plus a Markdown mirror in `.muninn/records/`; `init` adds `.muninn/` to `.gitignore` and turns native auto memory off. README: "It is a personal memory."
- Things it measured and dropped: directory/symbol anchoring for retrieval made "no difference we can distinguish from zero"; fine-grained bi-temporal ledger; LLM on the write path. (scope.md, technical-overview.md)
- Self-reported weaknesses: reminders take "about 2.4 to 2.6 times the room claude-mem's do"; keyword extraction "still misses 15 of the 25 durable statements". (README; technical-overview.md)
- First SessionStart downloads the release binary and verifies sha256. (technical-overview.md)
- **Honest overlap:** capture of corrections, automatic retirement driven by the repo, enforcement, no model, hooks-only, Claude Code plugin install. **Differences:** no declared anchors (it infers from diffs of values); no date or release expiry; no folder scoping; personal and gitignored, so not team-reviewable; compiled Rust binary download instead of plain code; AGPL. Whether a retired decision also removes its compiled permission setting is UNVERIFIED.

**3) session-orchestrator — closest on "a rule that ends by itself".**
- Repo https://github.com/Kanevry/session-orchestrator : 53 stars, created 2026-04-02, pushed 2026-11-24, JavaScript, MIT; npm latest 5.22.0. https://registry.npmjs.org/session-orchestrator
- `expires-at` (ISO date) in `.claude/rules/*.md` frontmatter; its own loader excludes expired rules with a warning. https://cdn.jsdelivr.net/npm/session-orchestrator@5.17.0/docs/rule-authoring.md
- It documents the same native limit found above: Claude Code's loader ignores the field, so "an expired rule keeps loading natively until the sweep rewrites it". (same doc)
- Auto-generated rules MUST carry an activation axis (`globs`/`host-class`), a `learning-key` and an `expires-at`; CI fails otherwise. Doc: "keeps every machine-authored rule conditional and self-expiring". (same doc)
- Also has an advisory `review-date` for handwritten rules. (same doc)
- **Honest overlap:** self-expiring, path-scoped, provenance-keyed learned rules stored as `.claude/rules` files. **Differences:** expiry is a calendar date only, not "when the release ships"; no check of a rule against repo facts; it is one feature inside a large workflow plugin (/session, /go, /close). Its capture mechanism, hook enforcement and network behaviour were not examined: UNVERIFIED.

### 4.2 Popular memory tools (what they are, and why they do not cover the hypothesis)

- **claude-mem** — 120,888 stars, pushed 2026-11-30, TypeScript. Hooks hand each tool call to "a small local worker" (HTTP service managed by Bun); an observer model turns activity into observations; storage is SQLite at `~/.claude-mem/claude-mem.db` plus Chroma; optional cloud sync. https://github.com/thedotmack/claude-mem
- **claude-reflect** — 1,995 stars, pushed 2026-10-03, Python. A hook on every prompt detects correction patterns by regex and queues them; `/reflect` validates with a model and, after human review, writes to CLAUDE.md/AGENTS.md. Confidence 0.60–0.95. New "mod" variant sends each short prompt to a `haiku` check and shows Save/Skip in a band above the prompt. https://github.com/BayramAnnakov/claude-reflect
- **ECC (everything-claude-code)** — 313,622 stars. `continuous-learning-v2`: "Instinct-based learning with confidence scoring"; `/prune` deletes "expired pending instincts"; instincts live under `~/.local/share/ecc-homunculus`; has an "observer daemon". https://github.com/affaan-m/ECC
- **pro-workflow** — 2,971 stars. "every correction becomes a rule", stored in SQLite at `~/.pro-workflow/data.db`, loaded at SessionStart; `/learn-rule`. https://github.com/rohitg00/pro-workflow
- **claude-memory-compiler** — 1,327 stars, pushed 2026-04-06. SessionEnd/PreCompact hooks; the Claude Agent SDK extracts knowledge into `daily/` and `knowledge/`; `lint.py` runs seven checks including contradictions and staleness. https://github.com/coleam00/claude-memory-compiler
- **claude-code-auto-memory** — 160 stars. PostToolUse hook records changed files; a Stop hook spawns an agent that rewrites AUTO-MANAGED sections of CLAUDE.md, including subtree files. Targets stale build commands, but through a model, not a check. https://github.com/severity1/claude-code-auto-memory
- **obra/superpowers** — 330,722 stars; a skills framework with a SessionStart bootstrap, no memory store. https://github.com/obra/superpowers . **obra/episodic-memory** — 510 stars; semantic search over past conversations via MCP, Haiku summaries by default. https://github.com/obra/episodic-memory
- **basic-memory** — 4,788 stars, AGPL; MCP server over Markdown notes, "Notes live in `~/basic-memory` by default", optional cloud. https://github.com/basicmachines-co/basic-memory
- **mem0** — 69,741 stars. Its README states "one LLM call, no UPDATE/DELETE. Memories accumulate; nothing is overwritten." https://github.com/mem0ai/mem0
- **Letta claude-subconscious** — 2,920 stars; transcript is sent to a Letta agent that "whispers" back; README calls it a "demo app ... not intended to be used in production". https://github.com/letta-ai/claude-subconscious
- **ByteRover CLI (formerly Cipher)** — 4,944 stars; context tree with cloud sync and 20 LLM providers. https://github.com/campfirein/byterover-cli
- **Graphiti (Zep)** — 33,203 stars; temporal knowledge graph with validity windows; you supply graph DB, LLM and embedder. https://github.com/getzep/graphiti
- **agentmemory** — 30,695 stars; memory server with hooks/MCP/REST, "confidence scoring, lifecycle". https://github.com/rohitg00/agentmemory
- **Hindsight** — 64,274 stars; Docker server plus an LLM key. https://github.com/vectorize-io/hindsight
- **supermemory plugin** — 2,803 stars; needs a Supermemory API key. https://github.com/supermemoryai/claude-supermemory
- **Claudeception** (2,471) extracts skills; **claude-diary** (386) writes diary entries then reflects into CLAUDE.md. https://github.com/blader/Claudeception , https://github.com/rlancemartin/claude-diary
- **learned-behavior** — 0 stars. Behavioral learning from hook events, "No LLM in the loop", promotion and time-based decay, SQLite in `~/.local/share/learned-behavior/`, "No network calls." https://github.com/lisn0/learned-behavior
- **eidetic** — 15 stars. "detects when memories go stale": dead wikilinks, age thresholds (30/60/90 days), declared `supersedes:`; capture uses "a small LLM" at session end. https://github.com/LARIkoz/eidetic
- **memory-toolkit** — 14 stars. Haiku watcher extracts corrections/decisions; `DOC:` notes are routed to `.claude/rules/<domain>.md`. https://github.com/IlyaGorsky/memory-toolkit
- **aria-knowledge** — 19 stars. "The AI captures. The human promotes."; audit logs "live in your own repo under git". https://github.com/mikeprasad/aria-knowledge
- **trapic** — cloud knowledge base with "Smart decay — Knowledge has half-lives"; needs an API token. https://github.com/trapicAi/trapic-plugin

### 4.3 Linters and auditors of CLAUDE.md / AGENTS.md (deterministic staleness is covered here)

| Tool | Stars | What it checks | Source |
|---|---|---|---|
| YawLabs/ctxlint (TypeScript) | 13 | Broken paths, commands that do not match package.json scripts or Makefile targets, dead hook commands in `.claude/settings.json`, "Claude Code memory entries referencing paths that no longer exist"; `--fix` via git history; CLI, pre-commit, MCP server | https://github.com/YawLabs/ctxlint |
| Falco-Studios/ctxlint (TypeScript) | 1 | `missing-path`, `missing-script` (`npm run x` not in nearest package.json), `broken-import`, globs matching no files; "no LLM calls" | https://github.com/Falco-Studios/ctxlint |
| openintelligence-labs/agents-md-lint (Python) | 0 | Paths in backticks, executables in shell fences; "No LLM call, no network" | https://github.com/openintelligence-labs/agents-md-lint |
| Y-Kanekoo/agents-md-lint (Python) | 0 | Contradictions, stale references, repo drift, `--max-age-days`; offline | https://github.com/Y-Kanekoo/agents-md-lint |
| agent-clinic/claude-md-doctor | 41 | Dead references, drifted claims, backtests each rule against session history | https://github.com/agent-clinic/claude-md-doctor |
| agnix (Rust) | 502 | 763 validity rules for CLAUDE.md, SKILL.md, hooks, MCP; LSP and autofix | https://github.com/agent-sh/agnix |
| alexknowshtml/claude-memory-health | 63 | Skill + scheduler auditing `MEMORY.md` for bloat, orphans, stale entries | https://github.com/alexknowshtml/claude-memory-health |
| claude-rx (8), clauditor (4), doctrine (0), claude-perfectionist (2) | — | Rule compliance audits, dead paths/scripts, stale commands | https://github.com/alsgur9865-sketch/claude-rx , https://github.com/ingridtoulotte/clauditor , https://github.com/pixle-codes/doctrine , https://github.com/into-the-intraverse/claude-perfectionist |
| dead-rules-audit (in karanb192/claude-code-hooks, 590 stars) | — | Tallies which CLAUDE.md rules Claude follows vs ignores; flags chronically ignored rules "to promote into a deterministic hook" | https://github.com/karanb192/claude-code-hooks |

All of these are out-of-band audits of human-written files. None captures rules, stores provenance, expires rules, or acts inside the session at the moment of a tool call.

## 5. Combinations of (a)–(h) that nobody covers

1. **(d) expiry on a real condition.** Only calendar dates exist (session-orchestrator `expires-at`; ECC pending-instinct expiry; learned-behavior decay). No tool found expires a rule when a release tag exists, a dependency reaches a version, a file disappears or a branch merges. Muninn retires on value removal but has no declared end condition.
2. **(c)+(f) enforcement that stays true.** hookify blocks are static regex files; Muninn compiles static permission settings; safety hooks ship static packs. No tool found re-checks an enforced rule against the repo, or rewrites a blocked command to its current equivalent (for example a renamed package.json script) using `updatedInput`.
3. **(a)+(b)+(h) learned rules with who/when/why, reviewable in the repo.** Auto memory is in `~/.claude`; Muninn is gitignored and personal; bettermemory defaults to `~/.claude-memory/`; claude-mem, ECC and pro-workflow store under the home directory; claude-reflect writes to CLAUDE.md but with no provenance. aria-knowledge comes nearest (human-promoted, audit log in repo) but has no repo checks.
4. **(c) at the moment of use, in-session.** Linters run in CI or by hand; `/doctor prompt-audit` is manual; bettermemory checks when the model calls a tool; Muninn checks at commits. No tool found re-checks an anchor on `PreToolUse`, `InstructionsLoaded` or `FileChanged`.
5. **(e) wrong-folder repair.** Native path scoping exists and linters flag globs that match nothing, but no tool found detects that a learned rule sits at the wrong level and moves it.
6. **All of (a)–(h) together, in plain TypeScript with zero services.** No single tool found. The two tools strongest on (c) are Python (MCP server) and Rust (downloaded binary).

## 6. What users say is wrong with the popular tools

**Built-in memory and CLAUDE.md** (https://github.com/anthropics/claude-code, 157,637 stars)
- Rules are ignored: #2544 "CLAUDE.md Mandatory Rules Consistently Ignored" (open, 37 comments); #33603 (open, 20 comments); #89733, rules stop applying after compaction with "163 sessions of logged evidence" (open). https://github.com/anthropics/claude-code/issues/2544 , https://github.com/anthropics/claude-code/issues/33603 , https://github.com/anthropics/claude-code/issues/89733
- Stale memory has equal authority: feature request #59111 for "memory decay and freshness" / TTL on auto-memory was closed as not planned on 2026-06-12 (by the inactivity bot). https://github.com/anthropics/claude-code/issues/59111
- A stale memory note acted as a standing rule: #71525 "treats a stale memory note as a standing authorization boundary" (closed not planned). https://github.com/anthropics/claude-code/issues/71525
- Users cannot tell what loaded: #82056, a session cannot tell whether its auto-memory index "loaded whole, truncated, or not at all" (open, 80 comments). https://github.com/anthropics/claude-code/issues/82056
- Path-scoped rules not loading for new files: #16853, #63142 (both closed). https://github.com/anthropics/claude-code/issues/16853 , https://github.com/anthropics/claude-code/issues/63142

**claude-mem**
- Infrastructure failures dominate the most-commented issues: "Worker service failed to start on port 37777" (#380, 37 comments), version-mismatch "kill loop on every hook" (#3857, #3940). https://github.com/thedotmack/claude-mem/issues/380 , https://github.com/thedotmack/claude-mem/issues/3857
- Repo litter: #609 "why does this leave CLAUDE.md files literally all over?". https://github.com/thedotmack/claude-mem/issues/609
- An external code review says each tool use triggers its own AI compression request, raw entries are deleted after compression so a wrong summary cannot be traced, and small local models produced inaccurate observations. https://dev.to/veltrea_code/-reading-yc-backed-code-1-claude-mem-great-idea-poor-implementation-2mbi
- Muninn's benchmark claims claude-mem used the current decision in 208 of 268 cases after a change (vendor benchmark, not independent). https://github.com/illien-dev/muninn

**claude-reflect**
- False positives from regex capture: #43 "closures and questions queue as 0.85 learnings" (open). https://github.com/BayramAnnakov/claude-reflect/issues/43
- Windows hook failures (#1, #41) and CLAUDE.md growth (#12 "CLAUDE.md size limit awareness"). https://github.com/BayramAnnakov/claude-reflect/issues/41 , https://github.com/BayramAnnakov/claude-reflect/issues/12

**claude-memory-compiler**
- #5 "Every compile and query seems to send the whole wiki in the prompt"; #9 contradiction check "breaks at ~100 articles"; #18 "Nothing worth saving from this session". https://github.com/coleam00/claude-memory-compiler/issues/5 , https://github.com/coleam00/claude-memory-compiler/issues/9

**claude-remember**
- #660 SessionStart hook "averages ~12.5s on Windows"; #204 nested Haiku summarizer re-triggers the plugin's own hooks. https://github.com/Digital-Process-Tools/claude-remember/issues/660 , https://github.com/Digital-Process-Tools/claude-remember/issues/204

Pattern across the complaints: (1) advisory rules get ignored; (2) memory accumulates and nothing ages out; (3) background workers, ports and model calls are the main source of breakage; (4) users cannot see or trust what was captured.

## 7. Design implications for the plugin

1. Do not pitch "checkable memory" as the novelty. bettermemory and Muninn already do it. The open ground is rules that **end on a condition** and **enforcement that follows the repo**.
2. Native rules ignore unknown frontmatter, so a plugin can add `expires`, `anchor`, `who`, `why` to `.claude/rules/*.md` and stay compatible. But an expired rule still loads natively until the plugin rewrites or moves the file (session-orchestrator hit exactly this).
3. Use hooks, not a server. The top complaints about the most popular tool are worker/port failures; plain hook scripts avoid the whole class.
4. `FileChanged` (literal filenames such as `package.json`) and `PreToolUse` with `updatedInput` are the native primitives for "re-check at the moment it matters" and "rewrite the old command"; no tool found uses them this way.
5. Store rules in the repo with who/when/why so they are reviewable in a pull request. Every strong competitor keeps memory personal or under the home directory.
6. Capture precision is the known weak spot: claude-reflect has false positives, Muninn misses 15 of 25 durable statements with keyword rules. A confirm-on-capture step or using the session model (no extra network call) is safer than regex alone.
7. Differentiate from the linters by acting in-session and on learned rules, not by re-implementing path/script checks; or wrap the same checks and say so.
8. Muninn measured directory/symbol anchors for *retrieval* as no better than keyword search. Anchors should be justified by staleness detection and enforcement, not by recall.

## 8. Could not verify

- Whether Muninn removes or disables a compiled permission setting when the underlying decision is retired.
- session-orchestrator's capture path, hook enforcement and network behaviour (only its rule-authoring doc was read).
- ECC continuous-learning-v2 internals (observer model usage, exact expiry rules) beyond its README lines.
- Serena's memory file location and format; pro-workflow's provenance fields; agentmemory's lifecycle/decay details.
- A third-party page claiming built-in stale memories carry a "verify before relying" caveat (source is an unofficial leak analysis; not confirmed in official docs).
- Completeness: the 2,280-plugin community marketplace and GitHub were searched by keyword only; a matching tool with an unusual description could have been missed.
- The Mods API was not read in depth; whether a mod is accepted as "a Claude Code plugin" for the hackathon is unknown.
- Star counts above 100k (claude-mem, superpowers, ECC, claude-code) are reported exactly as the GitHub API returned them on 2026-12-01.

## Re-check on 1 Dec

Searched again with `gh search` and the plugin marketplaces. Star counts are from the GitHub API on 1 Dec.

| Tool | Stars | What it has | What it lacks |
|---|---|---|---|
| Trail-Code (https://github.com/trailhq/Trail-Code) | 11,567 | Learnings saved from corrections and mined from past sessions; committed as `.trail/learnings/*.md` with author and date; `trail check` compares a branch with them before the PR; an "always follow" mark; a code map that knows when it is stale | Learnings never expire or re-check themselves; staleness applies to the code map only; the check runs at PR time, not at the tool call; it stores a summary, not the person's words |
| SCAR (https://github.com/Daily-Nerd/Scar) | 7 | `.scars/*.md` with authors, created date and evidence; humans promote agent candidates; orphan-anchor checks in `scar lint`, CI and pre-commit | `expires.condition` is free text for a human; its pre-edit hook advises and never blocks |
| Selvedge (https://github.com/masondelan/selvedge) | 27 | `expires_when: library:NAME>=VERSION` or `entity:PATH:changes`, checked locally with no model | Only surfaces the decision for review, never retires it; Python packages only; no tag or branch conditions |
| OmniMem | 105 | Denies tool calls that match a learned dead end | No re-check against the repo |
| attune-ai | 12 | Drops a finding once every PR it cites is merged or closed | Not a rule system; PR-based only |

**Verdicts:**
- (a) Ending on a project condition: partly taken (Selvedge, attune-ai). Still open: ending or stopping enforcement on a tag, a merged branch or a JS dependency version.
- (b) Expect-error rules: still novel. okl's `okl review` does it with a model, on request only.
- (c) Provenance as reviewable repo files: **taken** (Trail-Code, SCAR, session-orchestrator).
- (d) Deny re-checked against the repo before it fires: still novel.

Closest competitor: Trail-Code. Position against it: Trail remembers; rulebook keeps each rule true and
enforced, ending it when its reason is gone and refusing the call only after re-checking it.
A further source to check claims against: https://github.com/neoneye/agent-memory-atlas (914 memory systems reviewed).
