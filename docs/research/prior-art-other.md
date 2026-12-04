# Prior art outside Claude Code: mechanisms worth borrowing for "Never say it twice"

Research date: 2026-11-30 / 2026-12-01. Angle: other coding agents, time-aware memory systems, and self-invalidating patterns in everyday engineering.
Wording is paraphrased throughout; identifiers in `code` are option, field or command names. Anything not confirmed from a primary source is marked UNVERIFIED.

## Bottom line

1. The working hypothesis ("checkable memories": provenance + machine-checkable anchor + re-check + stale flag) is **not novel as a concept**. GitHub Copilot Memory ships citation-anchored memories verified before use; a small open-source tool (okl) already does check-anchored lessons with drift detection through Claude Code hooks; several linters already check paths and npm scripts named in AGENTS.md / CLAUDE.md.
2. What I did **not** find in any agent-memory product in this sweep: (a) rules that end on a **project-state condition** (dependency removed, version reached, tag exists) rather than on a timer (corrected 1 Dec: Selvedge triggers a review on a Python dependency version, so the open part is ending or stopping enforcement on a tag, a merged branch or a JS dependency version), and (b) **"expect-error" semantics** for rules, where a workaround rule reports itself once the thing it works around is gone. Both are mature, trusted patterns in ordinary tooling (eslint-plugin-unicorn, TypeScript, Rust, pytest, PHPStan).
3. The strongest evidence against leaning on an LLM to do the checking: a Copilot CLI user audited about 310 auto-captured repository memories and found roughly a third wrong, partial or duplicated, despite the product's verify-before-use design. A deterministic, plain-code check is a real differentiator.
4. Evidence that should shape scope: date-based expiry annoys people (unicorn turned date checks off by default in 2026), auto-capture without review erodes trust (Cursor and Augment both added approval steps), and more context is not automatically better (ETH Zurich AGENTS.md study).

---

## Part 1. Other coding agents

| Product | Capture | Scope | Validation | Retirement | Source |
|---|---|---|---|---|---|
| GitHub Copilot Memory | Agent calls a `store_memory` tool; each memory has subject, fact, citations (code locations) and reason | Repository facts shared with collaborators; user preferences follow the user | Agent is instructed to check citations against the current branch before use, then upvote or downvote; docs describe this as the agent's judgment, not a system guarantee | Default expiry 90 days (repo owners can set 7 to 180); only an upvote resets the clock, plain retrieval does not. Jan 2026 launch material said 28 days | https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/ ; https://docs.github.com/en/copilot/concepts/agents/copilot-memory ; https://github.com/orgs/community/discussions/184415 |
| Copilot instructions | Hand-written `.github/instructions/NAME.instructions.md` | `applyTo` glob in frontmatter; nearest AGENTS.md wins | None | Manual | https://docs.github.com/en/copilot/how-tos/configure-custom-instructions/add-repository-instructions |
| Cursor rules | Hand-written `.mdc` files in `.cursor/rules` | Four modes: always, glob auto-attach, agent-decided by description, manual @-mention; team rules can be enforced | None automated; docs advise referencing files instead of copying so rules do not go stale | Manual | https://docs.grok.com/build/agents-window/rules (cursor.com/docs/context/memories now 308-redirects here; the page is branded "Grok Build" but still uses `.cursor/rules`) |
| Cursor Memories | Generated in the background from chats (beta in 1.0, GA in 1.2) | Project | User approval for background-generated memories was added in 1.2, with trust given as the reason | Manual; current status of the feature UNVERIFIED (the docs page that replaced it does not mention memories) | https://cursor.com/changelog/1-0 ; https://cursor.com/changelog/1-2 |
| Windsurf / Cascade | Cascade auto-generates memories mid-conversation; user can also ask for one; rules are hand-written | Memories are per workspace; rules use a `trigger` field: `always_on`, `glob`, `model_decision`, `manual` | None described | None described; manual edit | https://docs.devin.ai/windsurf/plugins/cascade/memories ; https://docs.devin.ai/desktop/cascade/memories |
| Devin Knowledge | Manual, or Devin suggests items from chat feedback (user edits, saves or dismisses) | Mandatory trigger description; pin to one repo, all repos, or none; org or enterprise level | None described; docs only advise keeping items current | Feature is deprecated; items are migrating to Skills, which load by description | https://docs.devin.ai/product-guides/knowledge.md |
| OpenAI Codex | AGENTS.md hand-written; Memories generated in the background from idle past chats | AGENTS.md per directory, with `AGENTS.override.md`; memories are local to the user's Codex home | None described; a `memories.consolidation_model` setting exists but the process is undocumented | Whole-store delete; docs say to keep must-follow rules in AGENTS.md and treat memories as a recall layer only | https://learn.chatgpt.com/docs/customization/memories.md?surface=app (redirect target of developers.openai.com/codex/memories.md) |
| Kiro steering | Hand-written markdown in `.kiro/steering/` | `inclusion`: always, `fileMatch` with `fileMatchPattern`, manual, auto (by description) | Live file references `#[[file:path]]`; an unresolved reference shows a visible marker instead of being dropped silently. Otherwise manual review | Manual; docs suggest reviewing at sprint planning | https://kiro.dev/docs/steering/ |
| Cline Memory Bank | A custom-instructions convention, not a feature: six markdown files the agent must read at the start of every task | Whole project | None; no check against the code | "update memory bank" triggers a full rewrite pass | https://docs.cline.bot/features/memory-bank.md |
| Augment | Agent Memories update automatically; "Memory Review" shows a pending memory the user approves, edits or discards | Workspace; rules in `.augment/rules`, AGENTS.md / CLAUDE.md hierarchy | Human review at capture only | Manual | https://www.augmentcode.com/blog/how-we-built-memory-review ; https://docs.augmentcode.com/cli/rules |
| Continue | Hand-written `.continue/rules/*.md`; the agent can create a rule with `create_rule_block` | `globs`, `regex` (file content match), `alwaysApply`, `description` | None | Manual | https://docs.continue.dev/customize/deep-dives/rules |
| Jules | "Memory for Repositories" learns preferences and corrections (Sept 2025) | Per repository; users can add, delete or switch it off | UNVERIFIED | UNVERIFIED. A report that Jules is winding down in favour of Antigravity is UNVERIFIED (aggregator only) | https://jules.google/docs/changelog/2025-09-30 |
| Amp | AGENTS.md (falls back to AGENT.md / CLAUDE.md) | Glob frontmatter support UNVERIFIED (docs page returned 404) | UNVERIFIED | UNVERIFIED | https://ampcode.com/manual |

### What users report

- **Copilot Memory, measured upside.** GitHub's own A/B tests: coding-agent PR merge rate 90% with memories against 83% without; code-review positive feedback 77% against 75%. In adversarial tests with seeded false memories, agents reportedly verified citations and corrected them (no number given). https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/
- **Copilot Memory, reported downside.** An open issue on the Copilot CLI repo describes an audit of about 310 repository memories: about 65% accurate, about 10% inaccurate, 6% partial, 19% duplicates; around 50 duplicates of a single rule, some of them misstating it; contradictory git-workflow memories; and no per-user way to view or delete. A second commenter says stale memories silently override current instructions and cannot be debugged. https://github.com/github/copilot-cli/issues/2278
- **Copilot Memory, feature requests.** In the official feedback thread users ask for editable memories, finer permissions, and a path for validated memories to "graduate" into permanent instructions with a stable id that a later contradiction can point to. https://github.com/orgs/community/discussions/184415
- **Windsurf.** A developer write-up traces old rules and stale staging URLs to hidden auto-memories and reports deleting 17 of them (single blog, UNVERIFIED beyond that post). https://itstrategists.com/fixing-windsurf-auto-memory-how-hidden-memories-broke-my-projects-and-how-i-recovered/
- **Approval gates arrived after launch, twice.** Cursor added approvals in 1.2; Augment built Memory Review because users could not see what was stored. https://cursor.com/changelog/1-2 ; https://www.augmentcode.com/blog/how-we-built-memory-review
- **Context files are not free.** ETH Zurich (arXiv 2602.11988, listed at ICLR 2026): repository context files generally did not improve task success and raised inference cost by more than 20%; agents did follow the instructions; the authors recommend limiting files to non-standard practices. https://arxiv.org/abs/2602.11988
- **Agent-decided retrieval is unreliable.** Vercel's Next.js evals: baseline 53%, skill 53%, skill with explicit instructions 79%, always-loaded AGENTS.md index 100%; the skill was never invoked in 56% of cases. https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals

### Direct prior art for the working hypothesis (cross-agent tools)

- **okl (Observed Knowledge Ledger)**: lessons recorded on purpose, each tied to a check the user chooses (`okl verify <id> --run ...`); when a file a lesson governs changes, a pre-push hook or CI blocks until the check passes again and the next briefing marks the lesson STALE; lessons are retired with a reason or `--by <new-id>` and never deleted; briefing is delivered by Claude Code hooks. Its README states that nothing is captured automatically. Python via pipx, SQLite store, 4 GitHub stars, created 2026-08-30. https://github.com/emeraldleaf/okl
- **ctxlint**: lints CLAUDE.md, AGENTS.md and similar against the codebase: broken paths, commands that do not match package.json scripts, contradictions across files, dead hooks, and Claude Code memory entries that reference missing paths. 13 stars; about 36.6k npm downloads in the week of 2026-11-23 (cause of the download volume UNVERIFIED). https://github.com/YawLabs/ctxlint ; https://api.npmjs.org/downloads/point/last-week/@yawlabs/ctxlint
- **agents-lint** (17 stars, about 1k weekly downloads), **agentdrift** (1 star), **agentfile-linter** (2 stars): same family, checking paths and scripts mentioned in agent files. https://github.com/giacomo/agents-lint ; https://github.com/LoicRU/agentdrift ; https://github.com/JonasDoesThings/agentfile-linter
- **agnix** (502 stars) validates the format of agent config files; **rulesync** (1,669 stars, about 383k weekly downloads) has a `--check` mode that fails when generated agent files diverge from their source. These catch stale copies, not false rules. https://github.com/agent-sh/agnix ; https://github.com/dyoshikawa/rulesync
- Reading: the "lint prose for dead paths" idea exists and has little traction; the full "checkable lesson" loop exists once (okl) and is heavy. Nobody in this list derives the anchor automatically at capture time, and none offers state-conditioned expiry.

---

## Part 2. Memory systems with a notion of time or validity

| System | What happens when a fact stops being true | Source |
|---|---|---|
| Zep / Graphiti | Bi-temporal edges: `valid_at` / `invalid_at` (when it was true in the world) and `created_at` / `expired_at` (when the system learned or invalidated it). A contradicting new fact invalidates the old edge instead of deleting it, so history and point-in-time queries survive. An LLM decides the contradiction; Zep's docs caution that the timestamps are inferred bounds and do not establish truth. Graphiti has 33.2k stars | https://help.getzep.com/facts ; https://arxiv.org/abs/2501.13956 ; https://github.com/getzep/graphiti |
| mem0 | 2025 paper: an LLM picks ADD, UPDATE, DELETE or NOOP per candidate fact (operation details from secondary summaries, UNVERIFIED against the paper text). The April 2026 README describes a new algorithm that is single-pass and add-only, with no update or delete, so memories accumulate. 69.7k stars | https://arxiv.org/abs/2504.19413 ; https://github.com/mem0ai/mem0 |
| Letta (MemGPT) | Memory blocks (`label`, `description`, `value`, `limit`, optional `read_only`) live in the context window; the agent overwrites them in place with built-in tools; last write wins; no history, expiry or validity. Exact current tool names UNVERIFIED. A separate sleep-time agent can rewrite memory asynchronously. 25.6k stars | https://docs.letta.com/guides/agents/memory-blocks ; https://letta.com/blog/sleep-time-compute |
| A-MEM | Zettelkasten-style notes; new memories trigger link generation and "memory evolution" that rewrites the context of older notes; no explicit validity interval (NeurIPS 2025) | https://arxiv.org/abs/2502.12110 |

Takeaways: every one of these uses an LLM to decide that a fact changed; none checks facts against an external ground truth. The two most-starred systems converged on **not destroying** old facts (Graphiti invalidates, mem0 now only adds). For a repo, the ground truth is on disk, which makes deterministic checks possible where conversational memory has none.

---

## Part 3. Self-invalidating patterns in everyday engineering

| Pattern | Exact mechanism | Why developers trust it | Source |
|---|---|---|---|
| TypeScript `// @ts-expect-error` (3.9) | Suppresses the next line's error, and raises TS2578 when there is no error to suppress | The exception cannot outlive its reason; the compiler is the judge; zero upkeep | https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-9.html |
| Rust `#[expect(lint, reason = "...")]` | Emits `unfulfilled_lint_expectations` when the expected lint does not fire; `reason` is carried in the message | Same, with the why attached to the exception | https://doc.rust-lang.org/reference/attributes/diagnostics.html |
| pytest `xfail(strict=True)` | An unexpectedly passing test fails the suite | A known-bug marker announces when the bug is fixed | https://docs.pytest.org/en/stable/how-to/skipping.html |
| ESLint `reportUnusedDisableDirectives` | Reports `eslint-disable` comments that suppress nothing; defaults to warn in flat config | Suppressions get cleaned up as a side effect of normal linting | https://eslint.org/docs/latest/use/configure/rules |
| PHPStan `reportUnmatchedIgnoredErrors` | An ignore pattern that no longer matches is itself reported; `--fix` removes it from config or baseline (2.3.5+) | Baselines ratchet down and never rot | https://phpstan.org/user-guide/ignoring-errors |
| eslint-plugin-unicorn `expiring-todo-comments` | `TODO [cond]:` fails lint when the condition is met: date, own package version (`[>=2]`), engine (`[engine:node@>=20]`), dependency added or removed (`[+pkg]`, `[-pkg]`), dependency version (`[vue@>=3]`), peer floor. In the recommended preset. 8.95M weekly downloads for the plugin | Conditions are read from package.json, no network, no service | https://github.com/sindresorhus/eslint-plugin-unicorn/blob/main/docs/rules/expiring-todo-comments.md ; https://api.npmjs.org/downloads/point/last-week/eslint-plugin-unicorn |
| ...and its failure mode | Date checks are now off by default (`checkDates: false`). The maintainer's stated reason, June 2026: avoid the case where "CI starts failing just because the calendar date changed". State-based conditions stay as errors. Users also asked for "expire when issue #N closes"; rejected because a lint rule should not call the network | Lesson: expiry tied to project state is trusted; expiry tied to the calendar is resented when it blocks | https://github.com/sindresorhus/eslint-plugin-unicorn/issues/1207 ; https://github.com/sindresorhus/eslint-plugin-unicorn/issues/1541 ; https://github.com/sindresorhus/eslint-plugin-unicorn/issues/1858 |
| Feature-flag lifetimes (Unleash) | Each flag type has an expected lifetime (release 40 days, operational 7, kill switch permanent); past it the flag becomes "potentially stale", a soft state that changes nothing at runtime | A typed default beats asking for a date every time; soft state avoids breakage | https://docs.getunleash.io/concepts/feature-flags.md ; https://docs.getunleash.io/reference/feature-toggle-types |
| Flag code references (LaunchDarkly) | A scanner runs in the customer's CI and pushes reference locations; when all references vanish an "extinction" event is recorded; archive readiness requires code-reference data when repos are connected. Docs say evaluation status alone is a recommendation, not proof | Evidence from the repo, not from opinion | https://launchdarkly.com/docs/home/flags/code-references |
| Uber Piranha | Generates the cleanup diff for a stale flag. ICSE-SEIP 2020: diffs for 1,381 flags, 65% landed unchanged, over 85% compiled and passed tests, developers acted on over 88% | The tool does the retirement work and a human approves | https://2020.icse-conferences.org/details/icse-2020-Software-Engineering-in-Practice/16/Piranha-Reducing-Feature-Flag-Debt-at-Uber |
| ADRs (Nygard, 2011) | Status proposed / accepted / deprecated / superseded; a reversed decision is kept and marked superseded with a pointer to its replacement; context and consequences are recorded so newcomers need neither accept nor reverse blindly | Rationale survives the people; history is append-only. adr-tools 5.8k stars, ADR examples repo 17.6k | https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions ; https://github.com/npryce/adr-tools |
| Swimm | Docs are coupled to code snippets; routine changes are auto-synced in CI; a significant change fails the Swimm verification check and marks the doc potentially out of date, blocking the PR or opening an issue depending on config | Trivial drift is fixed silently; only meaningful drift costs attention | https://docs.swimm.io/features/keep-docs-updated-with-auto-sync |
| Doc tests (rustdoc, Python doctest) | Code blocks in docs are compiled and run by the test command | Documentation that lies fails the build | https://doc.rust-lang.org/rustdoc/write-documentation/documentation-tests.html |
| Deprecations with a removal version | Django names the warning class after the removal release (`RemovedInDjango51Warning`); Ember's `deprecate()` requires `id` and `until` (and `since` from 4.0) | The end is declared at the moment the rule is created | https://docs.djangoproject.com/en/dev/internals/release-process/ ; https://deprecations.emberjs.com/id/ember-debug-function-options |
| CODEOWNERS | Path globs, last match wins; an invalid line is skipped and an unknown owner assigns nobody, with errors shown in the file view and via API | Also a warning: it fails soft and silent, which is why third-party validators exist | https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners |
| `npm ci` | Exits with an error when package.json and the lockfile disagree and never rewrites either | Fail closed on drift between a declaration and its frozen truth | https://docs.npmjs.com/cli/v11/commands/npm-ci |
| knip | Finds unused files, dependencies and exports. 12.8k stars, 30.6M weekly downloads | Deterministic, fast, low false positives; deletion is the product | https://knip.dev/ ; https://api.npmjs.org/downloads/point/last-week/knip |

---

## The 6 most transferable mechanisms

### 1. State-conditioned expiry ("ends when the release ships")
- **From:** eslint-plugin-unicorn `expiring-todo-comments`; Ember / Django removal versions; Unleash typed lifetimes.
- **Mapping:** a rule carries an `until` condition evaluated from local files only: own package version reached, dependency removed or at a version, Node engine floor, a git tag or branch exists, a file is gone. When the condition is met the rule stops being injected and is surfaced once as "ended, here is why". Dates are allowed but only produce a soft "potentially stale" state, never a block. A rule type can supply a default lifetime (workaround: short; convention: none).
- **Reception:** in unicorn's recommended preset, plugin at 8.95M weekly downloads; the maintainers disabled date checks by default in 2026 after years of complaints, while keeping state conditions as hard errors.
- **Novelty for agents:** not found in any agent-memory product in this sweep (Copilot expiry is time-only; okl retirement is manual).

### 2. Expect-error semantics (a workaround rule must keep proving it is needed)
- **From:** `@ts-expect-error`, Rust `#[expect]`, pytest strict xfail, PHPStan unmatched ignores, ESLint unused disable directives.
- **Mapping:** rules of the form "do not do X because Y is broken / missing" store Y as a probe (script absent, file absent, dependency below a version, config key set). When the probe flips, the rule reports itself as no longer necessary instead of silently lingering. This is the direct answer to "rules that outlive their reason".
- **Reception:** shipped in the TypeScript compiler, the Rust language, pytest core, ESLint core defaults and PHPStan defaults. It is as mainstream as a pattern gets.
- **Novelty for agents:** not found in this sweep.

### 3. Cited memory with just-in-time verification and refresh-on-validated-use
- **From:** GitHub Copilot Memory.
- **Mapping:** every learned rule stores what it points at (file, line range or content hash, script name, version). Verify at the moment of use, in plain code, not by instructing the model. Only a successful verification refreshes the rule's freshness; mere injection does not. A failed verification marks it stale and proposes a correction.
- **Reception:** measured gains (PR merge rate 90% against 83%) but also a user audit showing about one third of memories bad when the model does both capture and verification. The deterministic variant is the improvement to claim; the idea itself is prior art.

### 4. Supersede, never delete (status + pointer + why)
- **From:** ADRs; Graphiti's `invalid_at` / `expired_at`; mem0's move to add-only; okl's `retire --by`.
- **Mapping:** an append-only ledger where each rule has status (active, stale, ended, superseded), who / when / why, and a `superseded_by` link. Ended rules stay as tombstones so the plugin can say "this used to be true until X" and so a dead rule is not re-learned from an old transcript.
- **Reception:** ADR tooling and templates have 5.8k and 17.6k stars; Graphiti 33.2k. Copilot users explicitly asked for stable ids that contradictions can reference.

### 5. Path-scoped delivery where the scope is itself checked
- **From:** Cursor `globs`, Windsurf `trigger: glob`, Kiro `fileMatch`, Copilot `applyTo`, Continue `globs` / `regex`, CODEOWNERS, nearest-AGENTS.md-wins; Kiro's visible marker for unresolved file references.
- **Mapping:** deliver a rule only when a tool call touches a matching path or command (a hook decides, not the model). Treat the glob as an anchor: a scope that matches zero files, or a rule sitting in a folder its content never mentions, is flagged ("rule in the wrong folder"). Fail loudly, unlike CODEOWNERS.
- **Reception:** glob scoping is universal across six products, so it is table stakes. Vercel's evals (skill never invoked in 56% of cases) support hook-driven delivery over model-decided retrieval. Checking the scope itself was only seen in Kiro's reference marker.

### 6. Fail closed, then hand over a ready-made fix
- **From:** `npm ci`, Swimm's verification check, Uber Piranha, plus the approval gates Cursor and Augment added.
- **Mapping:** for the hard cases (the command the agent keeps running against the rules, a command whose script was renamed) block the tool call deterministically and print the current replacement. For stale rules, generate the proposed edit or retirement and ask the human to approve in one step, so the user never has to open the memory file. Auto-apply trivial fixes (a renamed path found via git), ask for significant ones.
- **Reception:** Piranha's 65% landed-unchanged rate shows people accept machine-prepared cleanups; Swimm's split between auto-sync and flagged drift is the same idea; both Cursor and Augment had to add review to keep trust.

---

## Honest novelty audit of the working hypothesis

| Element of "checkable memories" | Status elsewhere | Evidence |
|---|---|---|
| Provenance: who, when, why | Standard practice | ADRs since 2011; Copilot memories carry `reason` and citations; okl records why and by whom |
| A machine-checkable anchor per rule | Exists | Copilot citations (model-verified); Swimm snippets; okl's per-lesson check; ctxlint / agents-lint check paths and scripts found in prose |
| Re-check at session start | Exists | okl briefing marks STALE; ctxlint has a stale-memory check for Claude Code memory files |
| Re-check before a related tool call | Partly exists | Copilot verifies before applying (by instruction to the model); okl briefs when the agent reads governed files. A deterministic PreToolUse check of the anchor itself was not found |
| Time-based expiry | Standard | Copilot 7 to 180 days; Unleash lifetimes |
| Broken anchor marks the rule stale rather than deleting it | Exists | Graphiti, ADR supersession, okl |
| **State-conditioned self-ending rules** | **Not found for agent rules** | Only in lint tooling (unicorn) |
| **Expect-error rules that report when no longer needed** | **Not found for agent rules** | Only in compilers and linters |
| **Anchor derived automatically at capture, with human approval** | **Not found** | okl is manual by design; Copilot auto-captures but leaves verification to the model |
| TypeScript, zero-dependency, one-command Claude Code plugin doing the above | Not found | okl is Python + SQLite; linters are CLI / CI tools, not in-session |

Honest framing for a pitch: "Copilot's cited memory, made deterministic and local, plus the two patterns every TypeScript developer already trusts: expiring TODOs and `@ts-expect-error`."

## Evidence against, or limits of, the hypothesis

- **Anchors cover only checkable rules.** Commands, paths, versions and dates can be anchored; judgment rules ("prefer composition") cannot. The okl author names enforcing judgment-based rules as an open gap. https://dev.to/emeraldleaf/what-keeps-an-agent-setup-true-2ggp
- **A passing anchor is not proof the rule is true.** Zep and LaunchDarkly both warn that their signals are recommendations, not proof. A script that still exists says nothing about whether the rule about it still holds. https://help.getzep.com/facts ; https://launchdarkly.com/docs/home/flags/code-references
- **Capture quality may be the bigger problem than staleness.** In the Copilot audit, duplicates (19%) outnumbered inaccurate entries (10%). https://github.com/github/copilot-cli/issues/2278
- **Existing tools in this exact niche have almost no adoption** (okl 4 stars, agents-lint 17, agentdrift 1). Either the niche is early, or developers will not install a separate tool for it; a Claude Code plugin with zero setup tests the second reading.
- **More injected context can cost more than it returns** (ETH: no success gain, over 20% more cost). Inject little, at the right moment. https://arxiv.org/abs/2602.11988

## Could not verify

- Whether Cursor Memories still exists as a feature after the docs moved to docs.grok.com.
- Jules: how memories are validated or retired; whether the product is being wound down.
- Amp: glob or frontmatter support in AGENTS.md (docs page 404).
- mem0 paper's ADD / UPDATE / DELETE / NOOP details against the paper text itself (secondary summaries only).
- Letta's current memory tool names.
- Windsurf hidden-memory complaint beyond a single blog post; no Reddit or forum threads were located for Cursor or Windsurf stale-memory complaints.
- Why ctxlint shows about 36.6k weekly downloads with 13 stars.
- Sentry SOURCES.md, the session-start drift hook, and the compound-engineering refresh command, all reported only secondhand in the dev.to article.
- LaunchDarkly's exact definition of a stale flag.
