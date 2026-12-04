# What the research says: evidence for the "Never say it twice" plugin

Research sweep, science angle. Written 2026-12-01. Research only, no plugin code.

## How to read this

- Every claim has its source URL next to it.
- Status tags: **[peer-reviewed]**, **[workshop]**, **[preprint]**, **[industry report]**.
- Most of the 2026 work is preprint. Treat single-preprint numbers as indications, not settled facts.
- I read abstracts and, where noted, the full HTML or PDF. Numbers were extracted with an automated page reader, except the two PDFs I converted and searched by hand (McMillan 2026, Sadowski et al. 2018). Spot-check any number before it goes into a README.
- UNVERIFIED means I could not confirm it at the primary source in this sweep.

## Bottom line for the working hypothesis ("checkable memories")

The hypothesis is supported in direction but covers the smaller half of the measured pain.

1. **Staleness is real and machine-detectable, but thin.** In 356 sampled repositories, 23.0% had at least one stale code reference in an AI configuration file, yet only 1.27% of all verified references were stale, with a median of 1 per affected repository (Treude and Baltes 2026, https://arxiv.org/abs/2606.09090).
2. **The larger measured pain is that the agent breaks rules it was given.** In 20,574 real sessions, "developer constraint violation" was the top symptom (38.33% of pushback episodes), and "context loss" was the named cause in only 4.30% (Tang et al. 2026, https://arxiv.org/abs/2605.29442).
3. **Research already proposes the anchor check.** Treude and Baltes ran an existing documentation checker (DOCER) on CLAUDE.md and AGENTS.md files and offer a two-snapshot `git grep` check that can run in CI as practitioner advice (https://arxiv.org/html/2606.09090). A plugin that is only a staleness linter is not new as an idea. What I did not find in the literature: provenance plus expiry plus point-of-action enforcement inside the agent session.
4. **Nobody has measured whether stale context files change agent output.** Treude and Baltes list it as an open question (their RQ3) (https://arxiv.org/html/2606.09090). The harm of stale memory is shown only in dialogue and QA benchmarks (Topic 3).

Suggested reframing for the brainstorm: anchors are one of three legs. The other two, with stronger evidence, are (a) blocking at the tool call and (b) re-injecting pinned rules after compaction.

---

## Topic 1. Agent context files (AGENTS.md, CLAUDE.md, Cursor rules)

**1.1 They do not reliably raise task success, and they cost more.** [preprint]
Gloaguen, Mündler-Sasahara, Müller, Raychev, Vechev (2026), "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", arXiv:2602.11988, https://arxiv.org/abs/2602.11988 (numbers from https://arxiv.org/html/2602.11988).
- LLM-generated files: success changed by -0.5% (SWE-bench Lite) and -2% (their 138-task benchmark), not significant. Cost rose about 20% and 23%, significant.
- Developer-written files: +2.4% success, not significant (p = 0.21); cost up to 19% higher.
- Developer-written beat LLM-generated (p = 0.038).
- Agents do follow the files: a tool named in the file was used 1.6 times per task versus under 0.01 when not named.
- Authors' advice: keep only what the README does not already say.
- Note: the benchmark is called AGENTbench in v1 coverage and CTXbench in the current HTML. The abstract wording also changed between versions (v3 dated 2026-09-29).

**1.2 A second study finds no correctness effect either, for always-on or on-demand delivery.** [workshop]
Khatri (2026), "Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories", REALM 2026 workshop, arXiv:2607.27250, https://arxiv.org/abs/2607.27250 (numbers from https://arxiv.org/html/2607.27250).
- Claude Code pass rate: 53.3% none, 55.6% always-on, 55.6% on-demand. Codex: 58.8%, 56.9%, 52.9%. No significant difference.
- Small study: 15 tasks for Claude Code and 17 for Codex, 3 repositories, 288 evaluated runs of 291. The authors call their test low-power; equivalence bounds of 10 to 15 points are descriptive, not powered. (Corrected 1 Dec at source.)

**1.3 One study finds an efficiency gain, which conflicts with 1.1 on cost.** [preprint]
Lulla, Mohsenimofidi, Galster, Zhang, Baltes, Treude (2026), "On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents", arXiv:2601.20404, https://arxiv.org/abs/2601.20404.
- 10 repositories, 124 pull requests: median runtime 28.64% lower and output tokens 16.58% lower with AGENTS.md.

**1.4 The files grow by addition and are almost never pruned.** [preprint]
Chatlatanagulchai, Li, Kashiwa, Reid, Thonglek, Leelaprute, Rungsawang, Manaskasemsak, Adams, Hassan, Iida (2025), "Agent READMEs: An Empirical Study of Context Files for Agentic Coding", arXiv:2511.12884, https://arxiv.org/abs/2511.12884 (numbers from https://arxiv.org/html/2511.12884).
- 2,303 files from 1,925 repositories.
- 67.0% of Claude Code files were changed in more than one commit; median gap between commits 23.8 hours.
- In 100 sampled commits: 66 contained additions, 32 contained instruction fixes, only 19 deletion labels. Median deletion size under 15 words.
- Content: testing 75.9%, implementation details 70.8%, architecture 68.1%, security 14.8%, performance 14.5%.
- The paper does not measure staleness.

**1.5 Stale references in these files are measurable with a deterministic check.** [preprint]
Treude and Baltes (2026), "Context Rot in AI-Assisted Software Development: Repurposing Documentation Consistency for AI Configuration Artifacts", arXiv:2606.09090, https://arxiv.org/abs/2606.09090 (numbers from https://arxiv.org/html/2606.09090).
- 82 of 356 repositories (23.0%, 95% CI 18.8 to 27.2%) had at least one stale reference. 230 stale of 18,048 verified references (1.27%). CLAUDE.md alone: 77 of 5,423 (1.42%).
- Manual check of 50 flagged items: 64% genuine, 24% false positives, 12% ambiguous. One annotator.
- The authors call 23.0% a feasibility signal, not a prevalence estimate.
- Related earlier result for READMEs: more than a quarter of the 1,000 most popular GitHub projects had an outdated code reference (Tan, Wagner, Treude 2023, https://arxiv.org/abs/2307.04291).

**1.6 Context files are the dominant mechanism; hooks and skills are rare.** [peer-reviewed base, extended preprint]
Galster, Mohsenimofidi, Lulla, Abubakar, Treude, Baltes (2026), "Harness Engineering for Agentic AI Coding Tools: An Exploratory Study", arXiv:2602.14690 (based on an AIware 2026 paper), https://arxiv.org/abs/2602.14690.
- 2,853 repositories. Context files are often the only mechanism used. Skills are mostly static text.
Supporting descriptive studies: Jiang and Nam (2025), Cursor rules in 401 repositories, MSR 2026, https://arxiv.org/abs/2512.18925; Chatlatanagulchai et al. (2025), 253 CLAUDE.md files, PROFES 2025, https://arxiv.org/abs/2509.14744; Mohsenimofidi et al. (2025), 466 projects, MSR 2026, https://arxiv.org/abs/2510.21413.

## Topic 2. Instruction following over long contexts and many turns

**2.1 A trivial CLAUDE.md rule was followed about two times in three, and adherence fell as the session went on.** [preprint, single author]
McMillan (2026), "Instruction Adherence in Coding Agent Configuration Files: A Factorial Study of Four File-Structure Variables", arXiv:2605.10039, https://arxiv.org/abs/2605.10039 (numbers from the PDF, https://arxiv.org/pdf/2605.10039).
- 1,650 Claude Code CLI sessions, 16,050 function-level observations, two TypeScript codebases.
- Reference configuration on Sonnet 4.6: 67.7% compliance with a "MUST add this comment" rule. Without the file: 0%.
- By task: 45.1% to 84.4%. The lowest was a refactor of existing code.
- Each extra generated function: about 5.6% lower odds of compliance (OR 0.944). Median first omission at the 4th function. Found during analysis, not pre-registered.
- File length (25 to 500 lines), rule position, splitting into several files, and a contradicting neighbour file: no detectable effect.
- Author's advice: hooks that re-surface the rule, plus linters and CI.

**2.2 Compaction silently drops standing rules.** [two preprints, one workshop paper, consistent direction]
- Chen (2026), "Governance Decay", arXiv:2606.22528, https://arxiv.org/abs/2606.22528: 0% violations with the policy in context, 30% after compaction (up to 59% for some models). If the rule survived the summary, 0%. Pinning rules outside the compacted region restored 0%.
- Wang, Zhang, Lee, Baracaldo, Yang (2026), "Lost in Context Compaction", arXiv:2608.11242, https://arxiv.org/abs/2608.11242: compactors kept 17% of side constraints on average. Storing constraints separately and appending them after compaction gave over 90% retention.
- Kirste and Kropiunig (2026), "What Compression Preserves", NeurIPS 2026 FAST workshop, https://neurips.cc/virtual/2026/176246: rules cued only in an early message fell from 82 to 87% adherence to 22 to 32% after compaction. Rules that the tool traffic keeps re-cueing held at 89 to 100%. One restatement added 5.6 points; more restatements added nothing.

**2.3 More rules means more missed rules, and missed rules are silent omissions.** [preprint]
Jaroslawicz, Whiting, Shah, Maamari (2025), "How Many Instructions Can LLMs Follow at Once?", arXiv:2507.11538, https://arxiv.org/abs/2507.11538 (table from https://arxiv.org/html/2507.11538).
- Best model: 68.9% at 500 instructions. Claude Sonnet 4: 94.4% at 100, 77.2% at 250, 42.9% at 500.
- Earlier instructions are favoured; the bias peaks around 150 to 200 instructions.
- Errors shift toward omission as the count grows.
- Caveat: keyword-inclusion task in a report, not coding.

**2.4 Task success hides rule violations.** [preprint; venue UNVERIFIED]
Ding et al. (2026), "OctoBench: Benchmarking Scaffold-Aware Instruction Following in Repository-Grounded Agentic Coding", arXiv:2601.10343, https://arxiv.org/abs/2601.10343 (table from https://arxiv.org/html/2601.10343).
- 217 tasks, 7,098 checklist items. Best model passed 85.64% of individual checks but satisfied all checks in only 28.11% of tasks.
- When sources conflict, the user query beat project documentation in 66.7 to 95.7% of cases.
- Feeding back violations raised full compliance by 7 to 17 points.

**2.5 Older general findings, for context.**
- Liu et al. (2023), "Lost in the Middle", TACL [peer-reviewed], https://arxiv.org/abs/2307.03172: information in the middle of a long input is used worst.
- Li et al. (2024), "Measuring and Controlling Instruction (In)Stability in Language Model Dialogs", COLM 2024 [peer-reviewed], https://arxiv.org/abs/2402.10962: system-prompt drift within about eight rounds on older models.
- Laban et al. (2025), "LLMs Get Lost In Multi-Turn Conversation", https://arxiv.org/abs/2505.06120 [preprint]: 39% average drop from single-turn to multi-turn.
- Hong, Troynikov, Huber (2025), "Context Rot", Chroma technical report [industry report], https://www.trychroma.com/research/context-rot: all 18 models degrade as input grows; one distractor already hurts.
- Dongre et al. (2025), "Drift No More?", https://arxiv.org/abs/2510.07777 [preprint]: simple reminders reliably reduce drift.

## Topic 3. Agent memory: staleness, updates, conflicts, wrong memories

**3.1 A stale fact left beside the fresh one is worse than irrelevant text.** [workshop]
Poikarayil et al. (2026), "When Retrieval Is Not Enough: Obsolete Facts in Agent Memory", NeurIPS 2026 PALM workshop, https://neurips.cc/virtual/2026/169567.
- Swapping one unrelated statement for the obsolete version dropped accuracy from 100% to 44.6% (Qwen2.5-7B) and to 87.8% (Qwen3-14B). The newest fact was always retrieved.
- Caveat: small open models.

**3.2 Models lean on stale memory, and metadata or pre-resolution fixes much of it.** [workshop]
Hu and Ramachandran (2026), "The Memory Trust Gap", NeurIPS 2026 PALM workshop, arXiv:2609.01852, https://arxiv.org/abs/2609.01852.
- Reliance on stale values: 0.92 to 1.00. A stale note that looks newer hurts larger models most.
- Adding metadata improved accuracy at all sizes. Resolving the conflict before the model sees it gave near-ceiling accuracy.
- Caveat: Qwen3 0.6B to 8B only.

**3.3 Explicit revocation beats append-only and last-write-wins when the world changes.** [preprint]
Zhou, Ouyang, Zheng, Xiang (2026), "TEPA: Revoking Stale Memories for Conflict-Robust Language Agents", arXiv:2608.07429, https://arxiv.org/abs/2608.07429.
- After a full reversal: append-only 0.210, no memory 0.309, revocation 0.950. Revoked entries are kept for audit.

**3.4 Benchmarks that test updates show large gaps.**
- Chao et al. (2026), "STALE", arXiv:2605.06527, https://arxiv.org/abs/2605.06527 [preprint]: best model 55.2% on 400 conflict scenarios. Models struggle to see that one change should invalidate related memories.
- Jung et al. (2026), "MEME", arXiv:2605.12477, https://arxiv.org/abs/2605.12477 [preprint]: 3% on cascade and 2% on absence tasks by default. A file-based agent on Claude Opus 4.7 partly closed the gap at about 23 times the cost.
- Wu et al. (2024), "LongMemEval", ICLR 2025 [peer-reviewed], https://arxiv.org/abs/2410.10813: about 30% accuracy drop over long histories; "knowledge updates" is one of five tested abilities.
- Hu, Wang, McAuley (2025), "MemoryAgentBench", arXiv:2507.05257, https://arxiv.org/abs/2507.05257 [preprint]: selective forgetting is one of four competencies; no method masters all four.

**3.5 Memory systems on real coding tasks mostly do not help yet, and can hurt.** [preprints]
- Fan et al. (2026), "VibeMemBench", arXiv:2609.23570, https://arxiv.org/abs/2609.23570: verified experience injected directly raised resolution by 1.1 to 4.5 points on 4 of 5 solvers. Four existing memory systems failed to beat no-memory in 11 of 12 pairings.
- Chen et al. (2026), "MemDev-Bench", arXiv:2610.27524, https://arxiv.org/abs/2610.27524: memory can make agents fail tasks they would otherwise solve, because they reuse it without checking it applies.
- Kim et al. (2026), "Memory Transfer Learning", arXiv:2604.14004, https://arxiv.org/abs/2604.14004: abstract insights transfer (+3.7% average); low-level traces cause negative transfer.

**3.6 Memory writes introduce errors that propagate.** [preprints]
- Chen et al. (2025), "HaluMem", arXiv:2511.03506, https://arxiv.org/abs/2511.03506: memory systems generate and accumulate hallucinations at extraction and update time.
- Xiong et al. (2025), "How Memory Management Impacts LLM Agents", arXiv:2505.16067, https://arxiv.org/abs/2505.16067: agents copy retrieved experience closely, so a wrong stored memory compounds.
- Temporal knowledge graphs exist as a design (Rasmussen et al. 2025, "Zep", arXiv:2501.13956, https://arxiv.org/abs/2501.13956). The abstract mentions temporal awareness; the bi-temporal validity-interval detail is UNVERIFIED in this sweep.

## Topic 4. Always-in-context versus just-in-time

**4.1 No correctness difference measured between always-on and on-demand context for coding.** Khatri 2026, see 1.2 (https://arxiv.org/html/2607.27250). On-demand lowered Claude's cache-creation tokens on 11 of 11 tasks. So the defensible claim for just-in-time is cost and focus, not better results.

**4.2 Small focused guidance beats exhaustive bundles.** [preprint]
Li et al. (2026, 77 authors), "SkillsBench", arXiv:2602.12670, https://arxiv.org/abs/2602.12670: curated skills raised pass rate from 33.9% to 50.5%. Skills with at most three modules beat larger bundles.

**4.3 Just-in-time fails when the agent must find the right item itself.** [preprint]
Liu et al. (2026), "How Well Do Agentic Skills Work in the Wild", arXiv:2604.04323, https://arxiv.org/abs/2604.04323: with 34k real skills to retrieve from, pass rates approach the no-skill baseline. Implication: let a deterministic trigger pick the rule, not the model.

**4.4 One level of indirection is enough.** [preprint]
He, Zhao, Wang, Chen (2026), "Is Progressive Disclosure All You Need for Long-Context Agents?", arXiv:2607.17598, https://arxiv.org/abs/2607.17598: a second routing level never helped and sometimes hurt badly.

**4.5 Runtime enforcement outside the model works where prompts do not.** [peer-reviewed]
Wang, Poskitt, Sun (2025), "AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents", ICSE 2026, https://arxiv.org/abs/2503.18666: rules with trigger, predicate and enforcement prevented unsafe code-agent executions in over 90% of cases with millisecond overhead.
Related: Yang, He, Zhou (2026), arXiv:2607.26819, https://arxiv.org/abs/2607.26819 [preprint]: agents rarely look up contribution rules on their own; reminders and verifier feedback improve compliance.

**4.6 Vendor guidance.** [industry report]
Anthropic (2025-09-29), "Effective context engineering for AI agents", https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents: recommends a hybrid of up-front files and runtime retrieval, and notes CLAUDE.md is loaded up front.

**Gap:** I found no academic study of Claude Code hooks as an enforcement mechanism. Only practitioner posts.

## Topic 5. Human factors

**5.1 Developers push back on about half of agent turns.** [peer-reviewed]
Baumann, Padmakumar, Li, Yang, Yang, Koyejo (2026), "SWE-chat: Coding Agent Interactions From Real Users in the Wild", COLM 2026, arXiv:2604.20779, https://arxiv.org/abs/2604.20779.
- About 18,000 sessions, 229,000+ prompts. Pushback (corrections, failure reports, interruptions) in 50% of turns. 59% of agent code reaches commits.
- The v1 abstract reportedly said 44% and 44% (UNVERIFIED; from search snippets). Cite the version.

**5.2 The top reason for pushback is a broken constraint, and trouble repeats in the next session.** [preprint]
Tang, Chen, Xu, Shi, Huang, McMillan, Dong, Li (2026), "How Coding Agents Fail Their Users", arXiv:2605.29442, https://arxiv.org/abs/2605.29442 (numbers from https://arxiv.org/html/2605.29442).
- 20,574 sessions, 1,639 repositories, 16,118 validated episodes.
- Constraint violation 38.33% of episodes; 49.49% in CLI sessions versus 32.26% in IDE.
- Cause: instruction-following failure 36.49%; context loss 4.30%.
- If one session has misalignment, the next has it with probability 0.519 versus 0.336 otherwise.
- 90.50% of costs are effort and trust only; hard-to-reverse damage 0.07%.
- From February 2025 to April 2026 the overall rate fell, but the share of constraint violations rose.

**5.3 Most interruptions do not contain a rule a machine could enforce.** [workshop]
Agrawal and Agrawal (2026), "Nothing to Comply With", NeurIPS 2026 IAB workshop, https://neurips.cc/virtual/2026/169099.
- 461 interrupting messages from 1,709 sessions. 58.6% are directives. Of directives, 60.5% ask for an action and 17.3% forbid something. Only 4.4% state a prohibition specific enough for a rule to adjudicate.

**5.4 Experienced Claude Code users supervise by interrupting.** [industry report]
Anthropic (2026-02-18), "Measuring AI agent autonomy in practice", https://www.anthropic.com/research/measuring-agent-autonomy.
- Full auto-approve: about 20% of sessions for new users, over 40% by 750 sessions. Interruptions: about 5% of turns for new users, about 9% for experienced users.

**5.5 Trust is low and "almost right" is the top frustration.** [industry survey]
Stack Overflow Developer Survey 2025, https://survey.stackoverflow.co/2025/ai: 45.7% distrust AI accuracy, 32.7% trust it (33,244 responses). 66% name "almost right, but not quite" as a frustration.

**5.6 Perceived and measured productivity diverge.** [preprint]
Becker, Rush, Barnes, Rein (2025), METR, arXiv:2507.09089, https://arxiv.org/abs/2507.09089: 16 developers, 246 tasks; 19% slower with early-2025 AI while believing they were 20% faster. Implication: do not rely on how the plugin feels; count events.

**5.7 Warnings above about 10% false positives get ignored.** [peer-reviewed]
Sadowski, Aftandilian, Eagle, Miller-Cushon, Jaspan (2018), "Lessons from Building Static Analysis Tools at Google", CACM 61(4), DOI 10.1145/3188720, https://cacm.acm.org/research/lessons-from-building-static-analysis-tools-at-google/ (text checked in https://6826.csail.mit.edu/2020/papers/google-analysis-cacm.pdf). Google's bar for a check shown in code review: under 10% "effective false positives". Developers, not tool authors, decide what counts as false.

**Gap:** I found no study that counts how often a developer repeats the same instruction across sessions. The nearest numbers are 5.1 and 5.2.

---

## Design implications

1. **Block at the tool call; do not only remind.** The measured pain is non-adherence (38.33% of episodes; cause "context loss" only 4.30%; Tang et al., https://arxiv.org/abs/2605.29442). A trivial rule in CLAUDE.md held 67.7% of the time (McMillan, https://arxiv.org/abs/2605.10039). External enforcement prevented over 90% of unsafe executions (AgentSpec, https://arxiv.org/abs/2503.18666). A PreToolUse-style block with the stored reason is the best-supported feature.

2. **Pin rules outside the conversation and re-inject them after compaction, once.** Pinning restored 0% violations (Chen, https://arxiv.org/abs/2606.22528) and over 90% retention (Wang et al., https://arxiv.org/abs/2608.11242). One restatement helps; more do not (Kirste and Kropiunig, https://neurips.cc/virtual/2026/176246).

3. **Declare the anchor when the rule is captured; do not mine anchors with regex.** Regex mining gave 24% false positives and 12% ambiguous (Treude and Baltes, https://arxiv.org/html/2606.09090). The tolerance bar is about 10% (Sadowski et al., DOI 10.1145/3188720). An anchor the user confirmed (a script name, a path, a version range, a date) can be checked exactly.

4. **Resolve staleness in code before anything reaches the model, and never show stale and fresh together.** An obsolete statement beside the fresh one dropped accuracy to 44.6% (Poikarayil et al., https://neurips.cc/virtual/2026/169567). Pre-resolving conflicts gave near-ceiling accuracy (Hu and Ramachandran, https://arxiv.org/abs/2609.01852). Revoke with history kept for audit (TEPA, https://arxiv.org/abs/2608.07429).

5. **Inject little, and only what the current action triggers.** Extra context cost about 20% more with no success gain (Gloaguen et al., https://arxiv.org/abs/2602.11988). Adherence falls as rule count rises (Jaroslawicz et al., https://arxiv.org/abs/2507.11538). At most three modules worked best (SkillsBench, https://arxiv.org/abs/2602.12670). Let a deterministic matcher on the tool call choose the rule, since model-side retrieval is the weak point (Liu et al., https://arxiv.org/abs/2604.04323).

6. **Capture rules with the human confirming, not by silent auto-learning.** Only 4.4% of interruptions state an adjudicable prohibition (Agrawal and Agrawal, https://neurips.cc/virtual/2026/169099). Automatic memory writes accumulate errors (HaluMem, https://arxiv.org/abs/2511.03506) that agents then copy (Xiong et al., https://arxiv.org/abs/2505.16067). LLM-generated context files did worse than developer-written ones (Gloaguen et al., https://arxiv.org/html/2602.11988). Propose a candidate; the developer accepts, edits or drops it.

7. **Make expiry and deletion first-class.** Context files grow by addition; deletions are rare (Chatlatanagulchai et al., https://arxiv.org/html/2511.12884). No studied tool removes a rule when its reason ends. A rule with an end condition (date, version shipped, branch merged, file gone) is the least-covered idea in the literature I found.

8. **Store who, when and why, and show it at the moment of use.** Metadata improved accuracy at every model size tested (Hu and Ramachandran, https://arxiv.org/abs/2609.01852). Agents fail when they reuse memory without checking it applies (MemDev-Bench, https://arxiv.org/abs/2610.27524). Caveat: the metadata result is from small models in a non-coding setup.

9. **Count your own events.** Developers misjudge AI's effect on their speed (Becker et al., https://arxiv.org/abs/2507.09089). Log blocks, stale catches, expiries and overrides locally so the README and demo can show real counts. This also needs no network call.

## README claims

### Safe to make (with the citation and the stated limit)

- "In a sample of 356 repositories, 23% had at least one stale code reference in their AI configuration files." Say it is a preprint and a feasibility signal (https://arxiv.org/abs/2606.09090).
- "Context files grow by addition and are rarely pruned." (https://arxiv.org/abs/2511.12884)
- "In 20,574 real sessions, a broken developer constraint was the most common reason for pushback (38%)." Preprint (https://arxiv.org/abs/2605.29442).
- "In one controlled study of 1,650 Claude Code sessions, a simple CLAUDE.md rule was followed about 68% of the time and less as the session went on." Say: one rule type, single-turn runs, Sonnet 4.6, one author, preprint (https://arxiv.org/abs/2605.10039).
- "Rules can be lost when the context is compacted; storing them outside and re-adding them fixes this in published tests." (https://arxiv.org/abs/2606.22528, https://arxiv.org/abs/2608.11242)
- "Adding context is not free: one study measured about 20% higher cost." (https://arxiv.org/abs/2602.11988)
- "A stale fact beside a fresh one hurts more than unrelated text." Say: small open models, workshop paper (https://neurips.cc/virtual/2026/169567).
- "This plugin checks rules with plain code, not with a model." True by design, and consistent with design implication 4.

### Avoid

- "Makes Claude solve more tasks" or any success-rate claim. Two studies find no success gain from context files (https://arxiv.org/abs/2602.11988, https://arxiv.org/abs/2607.27250).
- "Saves N% tokens" unless measured in this plugin. The 28.64% and 16.58% figures are for AGENTS.md with a different agent (https://arxiv.org/abs/2601.20404) and conflict with Gloaguen et al.
- "Claude ignores CLAUDE.md." Agents mostly follow context files (https://arxiv.org/html/2602.11988); adherence is partial, not absent.
- "Guarantees" or "never again". The best published runtime enforcement result for code agents is "over 90%" (https://arxiv.org/abs/2503.18666).
- "Developers repeat themselves N times a day." No study measures this.
- "Memory makes agents better." Existing memory systems failed to beat no-memory in 11 of 12 pairings (https://arxiv.org/abs/2609.23570).
- "Learns your rules automatically." Evidence favours human-confirmed capture (implication 6).
- "Peer-reviewed research shows" as a blanket phrase. Most 2026 sources here are preprints or workshop papers.
- "Stale rules make the agent write wrong code." Plausible, but not measured for context files (open RQ3 in https://arxiv.org/html/2606.09090).

## Could not verify

- OctoBench's venue. A search snippet said ACL 2026, pages 5958 to 5978; the arXiv page lists none.
- SWE-chat v1 figures (44% pushback, 44% code survival). The current abstract says 50% and 59%.
- "AGENTS.md is used in 40,000-plus open-source projects." Stated second-hand in McMillan 2026; primary source not checked.
- Zep's bi-temporal validity model. Not in the abstract I read.
- Tan, Wagner, Treude journal details (Empirical Software Engineering 29(1), 2024). From a search snippet; only the arXiv records were read (https://arxiv.org/abs/2212.01479).
- Santos et al. (2025), 328 CLAUDE.md files. Seen only in a search summary; not cited above.
- Practitioner reports that Claude Code hooks can be bypassed or misconfigured. Blog posts only; not checked.
- Whether stale context files change agent output. No experiment found.
- Any academic evaluation of Claude Code hooks. None found.
- All numbers passed through an automated page reader except McMillan and Sadowski. Version drift is real: several papers changed their abstracts between versions in 2026.

## Checked at source on 1 Dec

Nine papers re-read on arXiv (abstract plus current HTML; McMillan from the PDF). Titles, first authors
and IDs match. Two corrections were made above (Khatri's task count and power; Treude's `git grep` wording).

**Versions to cite:**
- Gloaguen: cite v3. v1 said "AGENTbench", with +4% for developer files and -3% for LLM files.
  v3 says "CTXbench", +2.4% and -0.5% / -2%. The cost figures are the same in both.
- Chatlatanagulchai: the 66 / 32 / 19 of 100 commits and the content shares are v2 only.
- Wang: v2 renamed the terms ("Side Constraints", "CONPACT"); the numbers didn't change.
- Gloaguen's 1.6 uses per task is for `uv` specifically.
- Tang's symptom labels overlap (they add up to about 130%). Say "38% of episodes", not a share of a pie.
  Its top cause is instruction-following failure, at 36.49%.

**Safest three numbers for the README:**
1. 23.0% of 356 repositories had at least one stale reference in an agent config file (95% CI 18.8 to
   27.2%). The authors call it a feasibility signal, not a prevalence estimate. Treude and Baltes, arXiv 2606.09090.
2. In 20,574 real sessions, developer constraint violation was the top symptom, in 38.33% of pushback
   episodes. Context loss was the cause in 4.30%. Tang et al., arXiv 2605.29442.
3. After compaction, rule violations rose from 0% to 30%; pinning the rules brought them back to 0%.
   Chen et al., arXiv 2606.22528.
