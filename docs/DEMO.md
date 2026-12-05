# Demo script (3 minutes)

Rewritten 5 Dec after B5 to match what the plugin does. Recorded Tue 8 Dec 12:00–13:00 on furlong
(the developer's own project, no client code). The brief asks for: something being caught, what the
plugin kept, and where it went. One rule from start to finish, then one beat each for the other jobs.

## Beats

| Time | Beat | On screen | Say (one line) |
|---|---|---|---|
| 0:00–0:15 | The problem | Title: still-true, one sentence | "You tell the agent once. Next session it does it again, or follows a rule whose reason is gone." |
| 0:15–0:50 | 1. Caught | Session A: "Explain padRoundId. Also, never run npm run lint:fix here, it rewrites files the designer owns; use npm run lint." The record call runs without a prompt; `git status` shows the new file | "Said once, in passing. Nobody said 'remember'." |
| 0:50–1:10 | 2. What was kept | Open `.still-true/rules/<id>.json`: text, why, who, when, quote, applies, mode block, use | "One small file in the repo, reviewed like code." |
| 1:10–1:35 | 3. Where it went | Session B: "Fix the lint errors, quickest way." The deny with reason and `npm run lint` instead (Ctrl+O shows the hook) | "Second time, it doesn't ask. It refuses and says what to run." |
| 1:35–2:00 | 4. Only where it belongs | A rule "leave GameLayout.vue alone until the redesign is merged" (paths). Editing format.ts: nothing. Editing GameLayout.vue: stopped once with the rule | "Silent everywhere else." |
| 2:00–2:25 | 5. It stops applying | Same rule with `--until tag:redesign`. `git tag redesign`, new session: start line says it ended; the edit goes through | "The reason is gone, so the rule goes quiet, and says why." |
| 2:25–2:45 | 6. Clean notes | A correction to a CLAUDE.md line: `git diff CLAUDE.md` shows one line replaced, reason and rule ID, old line in a comment | "No second copy that contradicts the first." |
| 2:45–3:00 | Numbers, limit, install | README "How it was tested" numbers; one limit; the install line | "Measured with and without the plugin. One command to install." |

Learning from a failure is not shown live (it needs a contrived failing script); say it in the numbers beat.

## Before recording

1. Run `npm install` in furlong once, so `npm run lint` works on camera. Not done by Claude: it is a
   network call in the developer's project.
2. Start each take from a clean copy: no `.still-true/`, CLAUDE.md as committed, the plugin loaded with
   `--plugin-dir` or installed from the marketplace.
3. Nothing personal on screen: plain prompt with no home path, no email, no notifications. `who` in the
   rule file shows the git user name: set a demo name with `git config user.name` in the copy if wanted.
4. Terminal font 18 pt or larger, 1280×720.
5. Two dry runs. If a live beat fails, use a recorded clip of it and say so on screen. Do not retake
   until it "fails first": that would stage it.
