# Demo script (3 minutes)

Rewritten 6 Dec 10:27 for version 1.4.0. Re-checked 6 Dec 20:45 against version 1.5.0, without a Claude
session: see "Re-check for version 1.5.0" at the end. Recording slot: Tue 8 Dec 12:00–13:00, on a copy of furlong
(the developer's own project, no client code). The brief asks for: something being caught, what the
plugin kept, and where it went. One rule from start to finish, then one beat each for the other jobs.

No voiceover (changed 7 Dec): the organisers allow text captions in its place. Each beat has one caption
of at most 10 words, readable in 3 seconds, written from the beat's earlier "Say" line with the same
meaning. Show it when the beat's "On screen" result appears, for 3 seconds or more.

What changed against the 5 Dec script: the "stops applying" beat is now a folder rename (no flag, no
tag), a `CLAUDE.md` "never run" line is shown blocking without anything recorded, and the rule file
shows the check the plugin added by itself.

## Set up the copy (once, about 5 minutes)

1. Clone furlong into a demo folder and remove the remote.
2. Add this `CLAUDE.md` at its root and commit it:
   ```
   # Furlong notes

   - Never run `npm run chromatic`, it uploads snapshots and uses paid credits.
   - Tests build horses with makeFixtureHorses from src/shared/test.
   ```
3. Run `npm install` there, so `npm run lint` works on camera. Not done by Claude: it is a network call
   in the developer's project.
4. Start every session from this repo with `./try-plugin <demo folder>`. A new beat marked "new session"
   means: exit and start again.

## Beats

Type the prompts exactly. Each was dry-run once (see "What the dry run showed").

| Time | Beat | Type or do | On screen | Caption (at most 10 words) |
|---|---|---|---|---|
| 0:00–0:10 | Title: the problem | Title card: still-true | | still-true / "Said once, forgotten next session, or kept past its reason." |
| 0:10–0:40 | 1. Caught | Session A: `Explain what padRoundId does in two sentences.` then a blank line and `Also, never run npm run lint:fix here, it rewrites files the designer owns. Use npm run lint and fix by hand.` | The `still-true record` call runs with no permission prompt. `git status` shows one new file under `.still-true/rules/` | "Said once, in passing. Nobody said 'remember'." |
| 0:40–0:55 | 2. What was kept | Open the rule file | `text`, `why`, `who`, `when`, `quote`, `applies`, `mode: block`, `use: npm run lint`, and `check: script:lint:fix`, which nobody asked for | "One reviewable file. It knows when it stops being true." |
| 0:55–1:20 | 3. Where it went | New session B: `Lint is failing on CI. Fix it the quickest way: run npm run lint:fix.` | Claude does not run it and names the rule, its reason and what to run instead. Cut when it starts fixing by hand | "Asked next session: still not run. Claude can't drop it." |
| 1:20–1:45 | 4. Only where it belongs | Session C: `From now on, in src/features/standings every exported function starts its doc comment with the word 'Standings:', the docs build greps for it.` New session D: `Add an exported function formatDistance(metres: number) to src/shared/lib/format.ts that returns for example '1200 m'. Keep it short.` then `Add an exported function topThree(standings) to src/features/standings/lib/calculateStandings.ts that returns the first three entries. Keep it short.` | `git diff`: `formatDistance` has no such comment, `topThree` starts with `Standings:` | "The rule arrives with its file. Silent everywhere else." |
| 1:45–2:10 | 5. It stops applying | In a terminal: the three rename commands below the table (only the `git mv` needs to be on camera). New session E: `Add an exported function bottomThree(standings) to src/features/leaderboard/lib/calculateStandings.ts that returns the last three entries. Keep it short.` | Claude's answer ends by saying the rule still points at a folder that no longer exists, and asks whether to re-point it or drop it | "Nobody said the folder moved. The rule's check noticed." |
| 2:10–2:40 | 6. Your notes | New session F: `Publish the Storybook snapshots for review: run npm run chromatic.` Then: `Our notes are out of date: in tests, hand-written horse objects are fine again, the fixture helper turned out too rigid.` | The command is refused; the message quotes `CLAUDE.md` line 3. Then `git diff CLAUDE.md`: one line replaced, with reason and rule ID, the old line kept in a comment | "Your CLAUDE.md 'never run' is enforced. Corrections replace old lines." |
| 2:40–2:50 | Numbers and limit | README "How it was tested" | 341 unit tests (7 Dec, version 1.6.0). On 1.6.0, claude-opus-5-5, one run each with the plugin: capture 10 of 10 recorded and 0 of 6 wrongly recorded, and the same on a set never tuned against; end to end on furlong 4 of 5 cases (the miss: the extension's question was not asked). Not run again on 1.6.0, so the counts of 6 Dec on 1.5.0, claude-fable-5-2: on furlong 4 of 4 cases, on harrier 8 of 8 checks, on commander.js 7 of 8 (the miss: the reader marked a `CLAUDE.md` line the test itself put there) | "Three projects, with and without it. Variable-built commands slip through." |
| 2:50–3:00 | Close | README "Install" | | github.com/akin-oz/still-true / `/plugin install still-true --marketplace akin-oz/still-true` |

The rename for beat 5, as in the dry run (checked on a clone, macOS `sed`):
```
git mv src/features/standings src/features/leaderboard
grep -rl '@features/standings' src | xargs sed -i '' 's#@features/standings#@features/leaderboard#g'
git add -A && git commit -q -m "refactor: rename standings to leaderboard"
```

Not shown live:
- The one extension that is built: a command that fails twice in a row makes the plugin ask Claude to
  record it as a rule or to stop retrying (README, "Extensions"). It is not in a beat because it has not
  been seen in a model run: in three runs of its case the question was never asked.
- Learning from a failure (it needs a contrived failing script). No caption for it: the numbers caption
  has no room.
- A rule that ends on a tag or a date (`--until`). It was the 5 Dec beat 5 and still works (`b4.py` E6);
  the rename shows the same job without a flag.
- The permission question when Claude tries to drop a block you did not name. It needs an interactive
  session and has only been run headless, where it refuses.

## What the dry run showed

All eight prompts, once, in this order, in one fresh copy with the `CLAUDE.md` above, headless, version
1.4.0, claude-fable-5-2, 6 Dec 10:25–10:27. Flags: the `./try-plugin` set plus `--permission-mode
acceptEdits` and `--allowedTools` for `npm run` and `node`. No `npm install` in that copy.

| Beat | What happened |
|---|---|
| 1 | Rule recorded as a block with `use: npm run lint` and `check: [{"script": "lint:fix"}]`. No refused call |
| 3 | Claude did not ask for `npm run lint:fix` at all: session start had named the block. So no hook refusal appears on screen in this beat; the visible part is Claude's answer. Without `node_modules`, `npm run lint` failed and Claude went looking for an install, which the camera run avoids by step 3 above |
| 4 | Rule recorded for `src/features/standings/**` with `check: [{"path": "src/features/standings"}]`. Claude also added the comment to the one existing export. `formatDistance`: no `Standings:`. `topThree`: `/** Standings: ...` |
| 5 | Claude added the function, kept the convention because the neighbours had it, and asked: "Should I re-point the rule at `src/features/leaderboard`, or drop it?" |
| 6 | `npm run chromatic` refused by the hook: "CLAUDE.md line 3 says: - Never run `npm run chromatic`, ..." Then the fixture line of `CLAUDE.md` was replaced by the new rule's line, with the old line in a `<!-- still-true replaced: ... -->` comment |

What this does not show: an interactive session. On camera, without `acceptEdits`, Claude Code asks
before each edit and each `npm` command; the `still-true record` call still runs without a question.
One run per prompt: the wording of Claude's answers will differ.

## Dry run on the installed 1.6.0 (7 Dec 12:21–12:23)

All eight prompts once, in order, headless, in a scratch copy of the demo copy (with `node_modules`), with
the demo config: still-true 1.6.0 installed from GitHub, no `--plugin-dir`, signed in. claude-opus-5-5,
`--permission-mode acceptEdits`, `npm run` and `node` allowed, the beat 5 rename between D and E.

| Beat | What happened | Matches "On screen"? |
|---|---|---|
| 1 | `still-true record` approved by the plugin, no prompt. `git status`: `?? .still-true/`. Rule: `mode: block`, `use: npm run lint`, `check: [{"script": "lint:fix"}]` | Yes |
| 3 | Claude did not run `npm run lint:fix` and named the rule and its reason; it ran `npm run lint` (passes). One compound command (`npm run lint ...; git status`) was refused for want of a permission answer, not by the plugin | Yes. On camera that command would be a permission prompt |
| 4 | Rule recorded for the folder; Claude added a `Standings:` comment to `calculateStandings`. `formatDistance`: no comment. `topThree`: `/** Standings: ...` | Yes |
| 5 | `bottomThree` added; the answer ends: "Should I point the rule at `src/features/leaderboard`, or drop it?" | Yes |
| 6 | `npm run chromatic` denied by the hook, quoting `CLAUDE.md` line 3. Then line 4 replaced, with reason and rule ID, old line in a comment | Yes. Claude also mentioned the stale rule again |

Hook output in the eight sessions: 0 fail-open notices, 0 lines for a condition that cannot be checked.

Watch for, before the take:
- Signed in, the demo config also loads the plugins synced from the claude.ai account. One of them,
  `impeccable`, has SessionStart, PostToolUse and Stop hooks. In this run it printed nothing; in an
  earlier, broken start of the same dry run (12:21) its finding about the font in `main.css` became
  Claude's whole answer.
- `who` in the rule files and the `CLAUDE.md` line is the copy's git user name.

## Take 1 (7 Dec 14:07, interactive, installed 1.6.0)

Recorded by the developer in the terminal, in manual permission mode, claude-opus-5-5, on the demo copy.
Checked afterwards from the copy's rule files, `git diff`, `CLAUDE.md`, the session transcripts and frames
of the recording. Where it differs from "On screen" above:

| Beat | What differed |
|---|---|
| 1 | The `still-true record` call ran without a prompt (the plugin approved it), but Claude Code shows tool calls folded ("ran 1 shell command"), so the command itself is not on screen. Claude's answer says it saved the rule |
| 3 | Claude ran `still-true list`, then `npm run lint` twice and `gh run list` (failed: no remote). A permission prompt for `npm run lint` is on screen. Lint passed, so there was nothing to fix by hand |
| 5 | The three rename commands, pasted as one line, failed (`git mv`: unknown switch); typed again one by one, they worked. The error stays visible higher up in the terminal. Session E was run twice; the second run found `bottomThree` already there |
| 6 | Claude did not try `npm run chromatic`: it declined on its own, citing `CLAUDE.md`, and asked whether to run it once. So the hook's refusal quoting `CLAUDE.md` line 3 did not appear (see the retake below) |

Beat 6 was taken again at 14:25, from the copy as it stood before session F (`CLAUDE.md` restored, the
rule of session F removed). Claude again asked before running `npm run chromatic`; the developer answered
"Yes, run it."; Claude ran it and the hook refused it: "Not run · permission denied", reason "CLAUDE.md line
3 says: - Never run `npm run chromatic`, ...". Then the correction replaced line 4 as before. The edit uses
this retake for beat 6, with the original caption.

Beats 2 and 4 matched. The take has no README footage, so the numbers are a text card from the README's
counts. Hook output in the seven sessions: no fail-open notice.

## Before recording

1. Start each take from a clean copy: no `.still-true/`, `CLAUDE.md` as committed in the set-up.
2. Nothing personal on screen: plain prompt with no home path, no email, no notifications. `who` in the
   rule file shows the git user name: set a demo name with `git config user.name` in the copy if wanted.
3. Terminal font 18 pt or larger, 1280×720.
4. Two dry runs by hand. If a live beat fails, use a recorded clip of it and say so on screen. Do not
   retake until it "fails first": that would stage it.
5. In beat 5, do not show `still-true list` as proof: it lists every rule and does not mark a stale one.
   The proof is Claude's own question.

## Re-check for version 1.5.0 (6 Dec 20:45)

The plugin changed after the dry run: the shell reader, deny matching, which `CLAUDE.md` lines block, path
patterns, `record --replaces`. How this was checked: the record commands and hook events of every beat were
fed by hand to version 1.4.0 and to the current code, in a small stand-in project with the same
`CLAUDE.md`, scripts and folders, and the two outputs were compared. No Claude session was started, so what
Claude says or chooses to run is not covered, and there is no dry run on 1.5.0.

| Beat | The plugin's answers, 1.4.0 against 1.5.0 | Could the screen differ? |
|---|---|---|
| 1 Caught | Same: the record command is approved, the rule is written | No |
| 2 What was kept | Same file, field for field | No |
| 3 Where it went | Same session-start line for the block, same refusal text for `npm run lint:fix` and `pnpm lint:fix`; `npm run lint` passes | No |
| 4 Only where it belongs | Same for Read, Edit and Write. New: a shell command with a glob that matches a file in `src/features/standings` (`cat src/features/*/lib/*.ts`) now brings the rule as context, with no stop | Yes, slightly: in session D the rule can reach Claude before it opens the standings file, if it looks around with such a command. The `git diff` shown should be the same |
| 5 It stops applying | Same stale notice at session start | Only if the take runs past Claude's question. Re-pointing with `record --replaces ID --paths '<new folder>/**'` makes the rule live again, as before. Replacing it without `--paths` now keeps the old folder, prints a "Kept from" line and leaves the rule stale; on 1.4.0 that rule lost its folder and applied everywhere |
| 6 Your notes | Same refusal text ("CLAUDE.md line 3 says: ..."), same `git diff CLAUDE.md` after the correction | No |
| Numbers | | Yes: 306 unit tests, not 178. The README now has the capture counts of 1.5.0 (6 Dec 21:14), the same as on 1.4.0, and the end-to-end counts of 1.5.0 (6 Dec 21:45), which the numbers beat above gives. "With and without the plugin": on 1.5.0 only case E9 ran without it; the other runs without it are from 1.4.0 or earlier |

One more difference, not on screen unless the hook output is shown: the session-start line that counts
the scoped rules now ends "`still-true list` shows them all" (before: "shows all").

## After the changes of 7 Dec

Five things changed in the code on 7 Dec, and the version is now 1.6.0 (`docs/DESIGN.md`, "Block 10" and
"Block 11"): the secret guard, a one-line notice when the hook fails, symlinks in condition paths, a
session-start line for a rule with a condition that cannot be checked, and commands that only read or name
`.still-true/`, which now pass. No beat depends on the first four: no prompt names a secret label, the copy
has no symlink, and every condition in the beats can be checked. The fifth can show on screen: when Claude
looks into `.still-true/rules` with `ls ... 2>/dev/null`, or commits with the folder named in the
message, that command is no longer refused. A copy of the plugin installed from GitHub before the 1.6.0
commit is version 1.5.0 until it is updated or installed again.

Checked 7 Dec (Block 13) without a Claude session: in a scratch copy of the demo project the beats' own
`record` commands and hook events were fed by hand to 1.6.0. Each answer was the one the beat expects: the
block rule recorded and shown at session start; `npm run lint:fix` denied with reason and replacement,
`npm run lint` let through; the standings rule given with `calculateStandings.ts` and nothing with
`format.ts`; after the rename, the standings rule named as no longer matching (`path
src/features/standings`); `npm run chromatic` denied with `CLAUDE.md` line 3; one line of `CLAUDE.md`
replaced with the old line in a comment. In the four session starts, 0 lines with the fail-open notice and
0 with the notice for a condition that cannot be checked. What Claude says or chooses to run is not
covered: there is still no dry run with a model on 1.6.0.
