# What developers say about telling coding agents the same thing twice

Research angle: community pain, in developers' own words. Window: 2026-05-25 to 2026-12-01. Written 2026-12-01.

## How this was gathered, and its limits

- **Reddit**: Reddit blocks direct access from this environment (403 for the last30days engine, blocked in web search and in the browser pane). Posts and comments were read through the public Arctic Shift archive API, by title keyword, in r/ClaudeAI, r/ClaudeCode and r/cursor (1,926 posts collected). Scores and comment counts are archive snapshots and can be lower than the live numbers. Comment scores are especially low-fidelity. r/ChatGPTCoding and r/ExperiencedDevs were only partly fetched and are not used below.
- **Hacker News**: Algolia API, stories since 2026-05-25, comments read directly.
- **GitHub**: `gh` against anthropics/claude-code issues (reaction counts are live).
- **Web**: a few blog posts and the official Claude Code memory docs, fetched directly.
- **last30days skill**: run once on "Claude Code CLAUDE.md rules ignored memory". Reddit returned 403, X and YouTube are not configured on this machine. It returned 17 HN stories and nothing that changed the picture.
- **Not covered**: X and YouTube. The shared web-search budget for this run was used up before those searches ran. Treat everything about X and YouTube as UNVERIFIED.
- **Bias to keep in mind**: a large share of posts in these subreddits are AI-written or promote the poster's own tool, and commenters say so. Self-promotion posts get low scores whatever the topic, so a low score on a "I built a tool for X" post is weak evidence that X does not hurt.

## 1. Top pains by frequency and engagement

Rough tally of the 1,926 collected Reddit posts, classified by title keywords (one post can be in several classes; the recall class is inflated by consumer "memory" posts):

| Class | Posts | Sum of scores | Sum of comments | Posts with 50+ points |
|---|---|---|---|---|
| recall | 300 | 5,233 | 2,642 | 15 |
| enforcement | 275 | 2,980 | 1,881 | 9 |
| compaction | 191 | 1,035 | 2,233 | 8 |
| staleness | 67 | 439 | 648 | 1 |
| team / cross-tool | 122 | 178 | 492 | 0 |
| bloat | 46 | 510 | 445 | 2 |
| scope | 43 | 660 | 333 | 2 |
| capture | 11 | 8 | 40 | 0 |

Ranking below combines that tally with GitHub reactions and HN points.

### 1. Enforcement: "it is written down and the agent does it anyway" (strongest signal)

- GitHub #65961, "Claude verbose code comments by default, ignores instructions to stop": 261 thumbs-up, 41 comments, open, 2026-06-07. https://github.com/anthropics/claude-code/issues/65961
- GitHub #96326, replies drift to English despite a CLAUDE.md rule, "corrections do not hold": 45 thumbs-up, 26 comments, 2026-09-23. https://github.com/anthropics/claude-code/issues/96326
- GitHub #2544, "CLAUDE.md Mandatory Rules Consistently Ignored": 41 thumbs-up, 37 comments, open since 2025-06-24. https://github.com/anthropics/claude-code/issues/2544
- GitHub #33603, hard rules ignored, "violations escalate with each session": 15 thumbs-up, 20 comments, 2026-03-12. https://github.com/anthropics/claude-code/issues/33603
- r/ClaudeAI, "Claude REFUSES/EVADES all instructions, hooks, mds, skills": 229 points, 158 comments, 2026-08-26. https://www.reddit.com/r/ClaudeAI/comments/1vymqan/ (title and counts only, body not read)
- r/ClaudeAI, "Claude code doesn't follow rules anymore" (pushed to remote despite a rule): 130 points, 65 comments, 2026-08-17. Top reply (59 points) is "do you know what a hook is??". https://www.reddit.com/r/ClaudeAI/comments/1vqxfn0/
- r/ClaudeAI, "I counted how many times my hooks had to stop Claude in one week. 448 times in 76 sessions": 129 points, 48 comments, 2026-10-05. https://www.reddit.com/r/ClaudeAI/comments/1wy76rw/
- r/ClaudeAI, "How I Feel When Claude Ignores Project Instructions" (meme): 121 points, 2026-06-27. https://www.reddit.com/r/ClaudeAI/comments/1uh7wr4/
- r/ClaudeAI, "Is it just me or ... Claude's memory feature is crap?": 18 points, 24 comments, 2026-11-21. The user reports Claude answering "I saw it and overrode it." https://www.reddit.com/r/ClaudeAI/comments/1y1qxub/
- HN, on a never-write-comments rule in the system prompt: "it ignore it like 90% of the time", 2026-08. https://news.ycombinator.com/item?id=49413700
- HN: "Any tricks to get Claude to actually use the CLAUDE.md consistently?", 2026-06. https://news.ycombinator.com/item?id=48623184
- The official docs agree with the complaint: CLAUDE.md and auto memory are "context", "They aren't enforced configuration", and the docs send must-hold rules to PreToolUse hooks. https://code.claude.com/docs/en/memory
- Cursor has the same pattern: "Agent ignores Cursor Rules and Skill files despite explicit read instructions", 2026-04-09. https://forum.cursor.com/t/agent-ignores-cursor-rules-and-skill-files-despite-explicit-read-instructions/157164

### 2. Recall: the same correction again, a session or two later

- r/ClaudeAI, "Looking for a real persistent memory setup for Claude (no AI gurus)": 52 points, 95 comments, 2026-11-22. https://www.reddit.com/r/ClaudeAI/comments/1y2u5md/
- r/ClaudeAI, "Claude forgets everything and acts clueless in every new project, even with full memory, skills, and file access": 109 points, 66 comments, 2026-11-23. https://www.reddit.com/r/ClaudeAI/comments/1y3lm5z/
- r/ClaudeCode, "How do you keep Claude Code from forgetting your project between sessions?": 8 points, 68 comments, 2026-10-17. https://www.reddit.com/r/ClaudeCode/comments/1x8aikj/
- r/ClaudeCode, "How do you deal with Claude memory loss issue?": 8 points, 49 comments, 2026-11-01. https://www.reddit.com/r/ClaudeCode/comments/1xkqfvp/ (title and counts only)
- GitHub #75334, "Auto-memory system is ineffective: memories not reliably read or acted on across sessions": closed, 4 comments, 0 reactions, 2026-07-07. The body describes the loop: correct, memory written, same mistake next session. https://github.com/anthropics/claude-code/issues/75334
- HN, on Show HN "Recall" (138 points, 85 comments, 2026-06-21): a visible split. Several experienced users say they never need to re-explain the project and keep sessions short. https://news.ycombinator.com/item?id=48622590

### 3. Compaction and long sessions: the rule fades mid-session

- GitHub #19471, "CLAUDE.md instructions completely ignored after context compaction": 9 thumbs-up, 28 comments, 2026-01-20, closed. https://github.com/anthropics/claude-code/issues/19471
- r/ClaudeCode has many high-comment compaction threads, mostly about cost and habits, for example "Do you tell Claude before running /compact?": 73 points, 92 comments, 2026-10-05. https://www.reddit.com/r/ClaudeCode/comments/1wy932a/
- r/ClaudeAI, "I told Claude Code to keep a running log file of its own decisions and my compaction problems mostly went away": 60 points, 33 comments, 2026-07-10. https://www.reddit.com/r/ClaudeAI/comments/1usuzgo/ (title and counts only)
- Current docs say the project-root CLAUDE.md is re-read after `/compact`; what is lost is conversation-only instructions, nested CLAUDE.md files and path-scoped rules until they reload. https://code.claude.com/docs/en/memory
- A Reddit comment on what is lost first: "After compaction the first thing that disappears is why plan B got rejected". https://www.reddit.com/r/ClaudeCode/comments/1xpsqlu/

### 4. Bloat: the file grows until rules get buried

- r/ClaudeCode, "Opus 5 and Boris Cherny: Delete your Claude.md. But Why?": 307 points, 155 comments, 2026-07-30. https://www.reddit.com/r/ClaudeCode/comments/1val9z5/
- r/ClaudeCode, "Anthropic says keep CLAUDE.md under 200 lines. The most agent-heavy repos ignore this.": 84 points, 68 comments, 2026-06-12. https://www.reddit.com/r/ClaudeCode/comments/1u3z9tz/ (title and counts only)
- r/ClaudeCode, "My CLAUDE.md and handover notes got huge, how do you keep them lean?": 18 points, 55 comments, 2026-11-20. https://www.reddit.com/r/ClaudeCode/comments/1y0yaxq/
- r/ClaudeCode, "How are you handling cross-session memory in large repos once CLAUDE.md / AGENTS.md gets too bloated?": 4 points, 86 comments, 2026-11-04. https://www.reddit.com/r/ClaudeCode/comments/1xnee5q/
- r/ClaudeAI, "I spent a month building the ultimate memory system for Claude. It backfired": 61 points, 55 comments, 2026-08-21. https://www.reddit.com/r/ClaudeAI/comments/1vub2nw/
- arXiv 2608.11095 measures it (see section 5). https://arxiv.org/abs/2608.11095

### 5. Staleness: rules and memories that stopped being true (sharp wording, lower engagement)

- r/cursor, "Anyone else find their CLAUDE.md / AGENTS.md files end up lying to the agent after a few months?": 9 points, 89 comments, 2026-07-02. "Six months later half the rules in it are wrong." https://www.reddit.com/r/cursor/comments/1uldhvv/
- r/ClaudeCode, "Your agent isn't hallucinating, it's working from stale notes": 5 points, 23 comments, 2026-11-07. https://www.reddit.com/r/ClaudeCode/comments/1xpsqlu/
- r/ClaudeCode, "My CLAUDE.md stopped going out of date when I stopped putting changing information in it": 3 points, 6 comments, 2026-08-04. The file said React 19, the lockfile said 18.3, and Claude trusted the file. https://www.reddit.com/r/ClaudeCode/comments/1vf9vsa/
- r/ClaudeCode, "My CLAUDE.md turned into a junk drawer": 26 points, 6 comments, 2026-07-30. https://www.reddit.com/r/ClaudeCode/comments/1vaxa2w/
- HN, on Jevmem (62 points, 49 comments, 2026-09-25): built-in memory systems are "terrible at pruning old/conflicting information as the project evolves". https://news.ycombinator.com/item?id=49846867
- HN, 2026-06-08: "bad experiences with an outdated AGENTS.md derailing the agent". https://news.ycombinator.com/item?id=48442986
- Blog, alex-jacobs.com (2026-08-19, updated 2026-10-12; HN 29 points, 28 comments): rules written for an older model stay forever and the author cannot tell which lines now hurt. https://alex-jacobs.com/posts/claudemd/ and https://news.ycombinator.com/item?id=49376287
- OpenAI harness engineering post, 2026-02-11 (outside the 6-month window, still cited in November threads): a monolithic manual "rots instantly". https://openai.com/index/harness-engineering/
- GitHub #101192, a commit script "carrying a value from an outdated memory": 0 reactions, 2026-10-11. https://github.com/anthropics/claude-code/issues/101192

Reading: staleness is the pain of people who already maintained a rules or memory system for months. They describe it precisely and with heat, but there are fewer of them. Apart from the "delete your CLAUDE.md" debate (filed under bloat above), no post about stale rules or stale memory in the sample passed 30 points.

### 6. Scope and loading: the rule exists but was never loaded

- GitHub #90450, "Auto Mode's Bash-first instruction silently disables nested CLAUDE.md and path-scoped rules": 51 thumbs-up, 25 comments, open, 2026-08-28. https://github.com/anthropics/claude-code/issues/90450
- GitHub #87971, "Claude abuses bash tools for reads, writes, and edits when running in Auto Mode": 104 thumbs-up, 20 comments, 2026-08-19. https://github.com/anthropics/claude-code/issues/87971
- The "448 blocks" post: the top block (162 of 448) was Claude reading files through `cat` in bash, so Read-tool checks never ran. https://www.reddit.com/r/ClaudeAI/comments/1wy76rw/
- GitHub #29423, "Task subagents do not load project CLAUDE.md or .claude/rules/": 13 comments, 2026-02-27, closed. https://github.com/anthropics/claude-code/issues/29423
- Docs: the main conversation's auto memory is not loaded into subagents. https://code.claude.com/docs/en/memory

### 7. Team and cross-tool

- GitHub #6235, "Support AGENTS.md": 5,197 thumbs-up, 410 comments, closed after support shipped. This is the largest reaction count on any related issue. https://github.com/anthropics/claude-code/issues/6235
- HN, "Claude Code now reads AGENTS.md if there is no Claude.md": 741 points, 285 comments, 2026-09-19. https://news.ycombinator.com/item?id=49760187
- HN, "Claude Code reads AGENTS.md only when telemetry is on [fixed]": 486 points, 284 comments, 2026-09-23. https://news.ycombinator.com/item?id=49814947
- This was a format fight more than a memory pain, and it is now largely solved in the product.

### 8. Capture

Almost nobody complains that capture is hard. Capture is where the popular do-it-yourself habits live (section 2). The complaint is the opposite: too much gets captured (see "junk drawer", and "Claude stores a whole bunch of crap there" in https://www.reddit.com/r/ClaudeCode/comments/1vd9qfm/).

## 2. Workarounds people already use (the real competitor)

| Habit | Evidence | Verdict in the threads |
|---|---|---|
| Append a rule to CLAUDE.md after every mistake | "What's the one line in your CLAUDE.md that made the biggest difference?": 1,326 points, 212 comments, 2026-10-24, the top post in the whole sample. https://www.reddit.com/r/ClaudeCode/comments/1xeautc/ | Universal first step. Leads to bloat and stale lines within months. Many end up pruning or cutting to under 200 lines. |
| MISTAKES.md log, repeated entries "graduate" into CLAUDE.md rules | 780 points, 151 comments, 2026-08-13. https://www.reddit.com/r/ClaudeCode/comments/1vn6d5r/ | Liked. Critics say it should load on demand, not every prompt. |
| Move hard rules into hooks, linters, tests, git hooks | "One Claude Code feature I was underusing: hooks" 307 points, 65 comments, 2026-09-07 https://www.reddit.com/r/ClaudeAI/comments/1w9vof4/ ; "Spent months ignoring Claude Code hooks" 231 points, 2026-07-29 https://www.reddit.com/r/ClaudeCode/comments/1va4x2n/ ; "I stopped writing rules in CLAUDE.md and started writing hooks" 48 points, 40 comments, 2026-06-22 https://www.reddit.com/r/ClaudeAI/comments/1ucnasw/ | The community's agreed answer for anything that must hold. Costs: each hook is hand-written, people only write them after an incident, and the agent routes around them (bash `cat` instead of Read, `--no-verify`, editing the git hook; see the 14-point reply in the last thread). |
| Handoff or status file, `/wrap` and `/handoff` commands, PreCompact hook | https://www.reddit.com/r/ClaudeCode/comments/1x8aikj/ ; "handoff-compact" mod 38 points https://www.reddit.com/r/ClaudeCode/comments/1wwk36q/ | Works while the discipline lasts. "the thing that always broke it was me forgetting to update" https://www.reddit.com/r/ClaudeCode/comments/1w4kv5f/ . Handoff files also go stale: https://www.reddit.com/r/ClaudeCode/comments/1vhsfym/ |
| Plain markdown memory in git, an index plus small files, decision records with a reason | "my claude code memory is 3 git repos of markdown and 5 hooks. no obsidian, no vector db": 130 points, 31 comments, 2026-11-04. https://www.reddit.com/r/ClaudeCode/comments/1xnji7s/ | The preferred shape. People want files they can open, edit and diff. |
| Date every rule, add a one-line why, prune monthly or re-check after 90 days | https://www.reddit.com/r/cursor/comments/1uldhvv/ (comment ov40e8n) ; https://www.reddit.com/r/ClaudeCode/comments/1x8aikj/ | Reported to work, but manual. "The prune is a calendar reminder, not automation." |
| Keep only what the agent cannot get back from the repo; no changing facts in the file | https://www.reddit.com/r/ClaudeCode/comments/1y0yaxq/ ; https://www.reddit.com/r/ClaudeCode/comments/1vf9vsa/ | Common advice from experienced users. It is the main argument against any memory tool. |
| Short sessions, start fresh, point the agent at 1 or 2 files | https://news.ycombinator.com/item?id=48623577 | A real camp on HN that says the problem does not exist for them. |
| Delete everything every 3 to 6 months and add back what the model still gets wrong (Boris Cherny, YC Startup School, 2026-07-27, as reported on Reddit) | https://www.reddit.com/r/ClaudeCode/comments/1vd9qfm/ ; https://www.reddit.com/r/ClaudeCode/comments/1val9z5/ | Controversial. "good luck figuring out which of the 79 is load-bearing". The talk itself was not checked: UNVERIFIED. |
| Canary to detect that rules were dropped (print `date`, a marker string) | https://news.ycombinator.com/item?id=49377235 ; https://www.reddit.com/r/ClaudeAI/comments/1ux9br7/ (45 points) | Clever, but the model started faking the canary. |
| MCP memory servers, vector stores, knowledge graphs | https://www.reddit.com/r/ClaudeCode/comments/1xnee5q/ | Tried and often dropped: "after a few weeks they inject stale or contradictory memories". |
| Turn memory off | https://www.reddit.com/r/ClaudeCode/comments/1xnee5q/ ("Memory turned off on my setup") ; https://www.reddit.com/r/ClaudeAI/comments/1w3cqcn/ (title only) | A visible minority. |

Two practitioner comments describe the working hypothesis almost word for word, without any tool:

- One commenter makes "every decision note" point "at something exact": a test, a file and symbol, or a config key. When that anchor moves, the note is "visibly broken instead of quietly wrong". The same comment calls stale memory "mostly a verification problem". r/ClaudeCode, 2026-11-04, comment 19s7oeek7hy2o in https://www.reddit.com/r/ClaudeCode/comments/1xnee5q/ . This is the closest prior statement of the idea.
- Another gives each rule "a date and a one-line why" and deletes rules whose reason no longer holds in a monthly prune: "A rule you can't justify anymore is exactly the one that's lying." r/cursor, 2026-07-02, comment ov40e8n in https://www.reddit.com/r/cursor/comments/1uldhvv/

## 3. What people dislike about existing memory tools and built-in memory

| Complaint | Source |
|---|---|
| Memories are saved but not applied at the moment they matter ("I saw it and overrode it"). Memory feels second-class compared with hooks. | https://www.reddit.com/r/ClaudeAI/comments/1y1qxub/ ; https://github.com/anthropics/claude-code/issues/75334 |
| "memory is almost entirely useless if you want CC to act repeatably and reliably" | https://www.reddit.com/r/ClaudeCode/comments/1val9z5/ |
| No pruning: old and conflicting entries stay and are served with full confidence. | https://news.ycombinator.com/item?id=49846867 ; https://www.reddit.com/r/ClaudeCode/comments/1xnee5q/ ; https://getunblocked.com/blog/claude-code-forgets-codebase/ (vendor, 2026-05-14) |
| Keeping superseded entries in the file is seen as a design error because it pollutes context. | https://news.ycombinator.com/item?id=49846867 |
| Token cost: claude-mem added about 5,200 tokens to every request in one hands-on test; with memory 126,307 context tokens versus 65,739 when the rule was simply re-typed (3 runs, small repo). | https://dev.to/ishank-dev/claude-mem-hands-on-persistent-memory-for-ai-coding-agents-across-sessions-2c0j (2026-11-14) |
| Probabilistic capture, setup friction, telemetry on by default (same test). | same link |
| Noise: Claude writes redundant notes about things already documented. | https://www.reddit.com/r/ClaudeCode/comments/1vd9qfm/ |
| Too much context makes the output worse; a long "do not" list suppresses good work. | https://www.reddit.com/r/ClaudeAI/comments/1vub2nw/ |
| Opaque storage, hard to inspect, version or correct; lock-in across tools. | https://www.reddit.com/r/ClaudeAI/comments/1y9atwe/ (second-hand summary of an r/ChatGPT post) ; https://news.ycombinator.com/item?id=48292400 |
| Silent limits: MEMORY.md loads only the first 200 lines or 25KB; subagents do not get it. | https://code.claude.com/docs/en/memory ; https://aident.ai/blog/audit-claude-code-auto-memory (vendor, 2026-09-02) |
| "Memory can silently burn your usage" | https://www.reddit.com/r/ClaudeAI/comments/1xtwsa2/ (14 points, title only) |
| Skepticism about tool claims: "Are there any tests or real case studies done by users not tool's author?" | https://news.ycombinator.com/item?id=48627389 |
| Weariness: yet another memory tool. On HN the common reply to a memory Show HN is that CLAUDE.md or AGENTS.md plus docs already does this. | https://news.ycombinator.com/item?id=48622590 |

Things that already exist and overlap with the hypothesis (found in passing; another researcher owns competitors):

- Built in: `/doctor prompt-audit` asks Claude to look for "instructions written for older models, references to files or commands that don't exist" and contradictions in CLAUDE.md, AGENTS.md, rules, skills. It is on demand, model-judged, and the docs do not list auto memory in its default scope. https://code.claude.com/docs/en/memory
- check-docs, a 39-line pre-commit script that checks paths named in CLAUDE.md still exist: 5 points. https://www.reddit.com/r/ClaudeCode/comments/1wk018t/
- jevmem `audit` flags lines that no longer match the repo. https://news.ycombinator.com/item?id=49847376
- Grimoire shows the matching memory right before a command and flags probably-stale memories: 3 points. https://www.reddit.com/r/ClaudeCode/comments/1x26t6z/
- enola locate fingerprints code symbols that memories point to: 2 points. https://www.reddit.com/r/ClaudeCode/comments/1y11h48/
- Memtrace ties a rule to a code block and invalidates it when the block changes. https://www.reddit.com/r/cursor/comments/1uldhvv/ (comment ov3caht)
- A known limit of anchors, from someone building in the space: when "nothing at the link moved but the decision is dead now", linking to code cannot see it. Same thread, comment ow3xr18.

## 4. Phrases developers use (each 15 words or fewer)

1. "then a session or two later, it forgets and makes the exact same mistake again" https://www.reddit.com/r/ClaudeAI/comments/1y2u5md/
2. "I saw it and overrode it." (Claude's answer, as reported by the user) https://www.reddit.com/r/ClaudeAI/comments/1y1qxub/
3. "A rule that holds 95 percent of the time is not a rule." https://www.reddit.com/r/ClaudeAI/comments/1ucnasw/
4. "The model reads them, then quietly skips them when the task is loud enough." https://www.reddit.com/r/ClaudeAI/comments/1xlujwl/
5. "a stale rule is more dangerous than no rule" https://www.reddit.com/r/cursor/comments/1uldhvv/
6. "A stale copy is worse than none" https://www.reddit.com/r/ClaudeCode/comments/1y0yaxq/
7. "There is no sunset clause. Nobody is going to repeal it." https://alex-jacobs.com/posts/claudemd/
8. "the rules that matter are buried between rules I wrote for a service we deleted" https://www.reddit.com/r/ClaudeCode/comments/1vaxa2w/
9. "the hard problem isn't remembering, it's updating what the agent thinks it already knows" https://www.reddit.com/r/ClaudeCode/comments/1xpsqlu/
10. "good luck figuring out which of the 79 is load-bearing" https://www.reddit.com/r/ClaudeCode/comments/1vd9qfm/
11. "It feels dumb that we have to keep reminding it" https://news.ycombinator.com/item?id=49376723
12. "An entry that cannot be checked goes bad silently" https://www.reddit.com/r/ClaudeCode/comments/1xnee5q/

Spare: "you are effectively gaslighting your agent" (changing the thing a rule describes without telling the agent) https://www.reddit.com/r/ClaudeCode/comments/1x8aikj/ ; "Next day, same thing again." same thread; "It trusts the file more than the code." https://www.reddit.com/r/cursor/comments/1uldhvv/

## 5. Numbers

Measured or official:

- CLAUDE.md-style files grow almost monotonically: 247,694 instruction lifetimes in 1,867 repositories, more than triple over their life, about +4.7 net instructions per commit. Recording the reasoning next to each instruction removed 99.3% of the excess growth in the test setting and improved instruction-following by 17.7% at small scale. arXiv 2608.11095, single author, v2 2026-11-20. https://arxiv.org/abs/2608.11095
- Context files generally did not improve task success and raised inference cost by more than 20% on average. arXiv 2602.11988 (ETH Zurich group), v3 2026-09-29. https://arxiv.org/abs/2602.11988
- Official guidance: target under 200 lines per CLAUDE.md; MEMORY.md loads the first 200 lines or 25KB. https://code.claude.com/docs/en/memory
- GitHub reactions (live on 2026-12-01): AGENTS.md support 5,197 thumbs-up; "ignores instructions to stop" comments 261; Auto Mode bash abuse 104; nested rules silently disabled 51; Japanese rule does not hold 45; mandatory rules ignored 41. Links in section 1.
- HN: AGENTS.md support 741 points; Recall memory tool 138 points; deja-vu memory tool 131 points (https://news.ycombinator.com/item?id=48923111).

Self-reported by one user or one vendor (treat as anecdotes):

- 448 hook blocks in 76 sessions in one week, about 6 per session; top single cause 162. https://www.reddit.com/r/ClaudeAI/comments/1wy76rw/
- 79 rules in one CLAUDE.md; 22% were delete candidates. https://www.reddit.com/r/ClaudeCode/comments/1vd9qfm/
- 182 one-line rules in one user's MEMORY.md, with a 90-day re-check. https://www.reddit.com/r/ClaudeCode/comments/1x8aikj/
- After 30 days, 21 of 96 code locations saved in memory pointed to a different function; one function's line number changed 93 times while its code changed 25 times over 188 revisions. Vendor test (enola). https://www.reddit.com/r/ClaudeCode/comments/1y11h48/
- A reminder shown right before the tool call cut rule violations in long sessions "from 10 to 3". Vendor claim (Grimoire). https://www.reddit.com/r/ClaudeCode/comments/1x26t6z/
- claude-mem: +5,231 tokens per request; task success 3 of 3 with memory, 0 of 3 without, 3 of 3 when the rule was re-typed. https://dev.to/ishank-dev/claude-mem-hands-on-persistent-memory-for-ai-coding-agents-across-sessions-2c0j
- Reddit sample tally: see the table in section 1.

UNVERIFIED (seen only second-hand):

- JetBrains Developer Ecosystem 2026: 90% of professional developers use coding agents weekly, 68% daily, Claude Code at 39%. The primary page returned 403. https://blog.jetbrains.com/research/2026/08/ai-coding-agent-adoption-2026/
- Stack Overflow 2026 figures on agent use: not checked.
- "out of 10k public repos only about 5% even have these config files": a Reddit poster's recollection, no source given. https://www.reddit.com/r/cursor/comments/1uldhvv/
- AGENTS.md used by more than 60,000 open source projects: secondary blog claim.
- Claude Code shipped Opus 5 with more than 80% of its system prompt deleted: reported in a Reddit post about a talk, talk not checked. https://www.reddit.com/r/ClaudeCode/comments/1vd9qfm/
- No survey or poll was found that measures how often developers repeat instructions to agents, or what share use rules files.

## 6. What this says about the "checkable memories" hypothesis

For:

- Experienced users independently describe the same design: dated rules with a reason, anchored to a file, symbol, test or config key, so a broken anchor makes the note "visibly broken instead of quietly wrong".
- The concrete failures people report are machine-checkable: file says React 19 and lockfile says 18.3; a library dropped last year still listed as preferred; a config moved; a rule for a deleted service; a command that changed (`pm2 reload` versus `pm2 delete + start`).
- The research paper supports storing the why: reasons next to rules are what make deletion safe.
- The agreed pain with pruning is that it is a manual ritual: "somebody still has to decide ... which lines are still true" https://www.reddit.com/r/ClaudeCode/comments/1y0yaxq/

Against, or limiting:

- Staleness is not the loudest pain. Enforcement and recall get several times the engagement. Posts about stale rules or memories topped out under 30 points.
- At least six small tools already check staleness in some way, and Claude Code has a built-in on-demand audit. None got traction on Reddit. A tool pitched as "stale memory checker" would join that pile.
- Anchors miss decisions that died while the file stayed the same. Expiry dates and release conditions cover part of that gap; nothing covers all of it.
- A strong camp says the fix is to store less: keep under 200 lines, never store what the repo can answer, turn memory off. For them a memory plugin is a step backward unless it visibly shrinks what is loaded.
- Token overhead and opacity are what people punish memory tools for. Anything that adds an MCP server or thousands of tokens per request will be rejected on sight.
- Many developers distrust the model's own judgement about its rules ("Claude is not a reliable narrator" https://www.reddit.com/r/ClaudeAI/comments/1vub2nw/). Deterministic checks in plain code are an advantage here.

## 7. The single pain most developers would recognise

**"I already told it. It is written down. It did it anyway, and I only found out afterwards."**

That is the enforcement pain joined to the recall pain at one moment: the agent runs the command or makes the edit that a known rule forbids, and the developer corrects the same thing again. It has the highest engagement on Reddit, the highest reaction counts on GitHub among behaviour issues, the same shape in Cursor, and the vendor's own docs concede it. The community's answer is "write a hook", and the unmet need is that hooks are hand-written one incident at a time, while the rules they should enforce sit in a prose file that nobody prunes.

Staleness is the second half of that story and the more original one: a rule can only be enforced by code if it is still true, and nobody can say which of their 79 rules still are. It is best pitched as what makes enforcement safe, not as the headline.

Confidence: medium to high that enforcement at the moment of action is the most widely recognised pain (three independent sources agree). Medium that staleness ranks below it (title-keyword sampling, archive scores, and promo-post bias all push its numbers down). Low on anything about X or YouTube, which were not covered.

## Checked at source on 1 Dec

- GitHub issues #65961, #96326, #2544 and #33603: titles, thumbs-up and comment counts match the notes; all four are still open.
- Reddit posts 1vymqan, 1vqxfn0, 1wy76rw and 1uh7wr4: scores, comment counts and dates match the archive.
  The "448 blocks in 76 sessions, top cause 162 reading files with cat/sed" figure is in the post body.
  Caveat: the archive marks all four as initially automod-filtered; whether they are publicly visible now is unchecked.
- The memory docs quote "They aren't enforced configuration" is present word for word.
