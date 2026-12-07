# still-true

A Claude Code plugin that gives Claude a project memory you can review. Say a rule once, in your own
words, while Claude works on something else. still-true keeps it in a small committed file with the
reason, who said it and when. It brings the rule back in later sessions, only where it applies. It
drops the rule when the project changes under it, and blocks a corrected command from running again.

Entry for the Proxify hackathon "Never say it twice".

## Install

```
/plugin install still-true --marketplace akin-oz/still-true
```

The same from a shell:

```
claude plugin marketplace add akin-oz/still-true
claude plugin install still-true@still-true
```

Or try it without installing: clone this repo, then start Claude Code in your own project with
`claude --plugin-dir /full/path/to/still-true/solution`.

Needs `python3` 3.9 or later and `git` on the PATH, and `sh` to start the hooks. Standard library only,
no packages. The hooks check this themselves: without `python3`, or with one older than 3.9, the plugin
steps aside. Session start says once, to you and to Claude, that still-true is not running; every other
hook passes with no output and no error, so Claude works as if the plugin were not installed.

## What it does

| Job | How |
|---|---|
| Remember what was agreed, and why | At session start Claude gets a short contract. When you correct it, agree something or state a standing preference, even in passing, Claude records it with `still-true record`. The rule file holds the rule, your reason, your words, who and when. |
| Apply a rule only where it belongs | A rule can be tied to files (`--paths`) or a command (`--runs`). `record` also takes task words (`--words`), but the instructions Claude gets do not name that option (see "What it does not do"). Rules for everywhere come at session start, and so does one line for each blocked command. A file rule arrives with the first read of a matching file. If Claude edits such a file without reading it first, that edit is stopped once so the rule is seen; repeating it goes through. A shell command that names such a file is treated the same way: one that could change it (`>>`, `sed -i`, `rm`, a script) is stopped once, one that only reads it (`cat`, `grep`, `git diff`) gets the rule as context. A command rule is shown once, just before the command first runs. Each rule is given once per agent, again after compaction, and separately to subagents. |
| Know when a rule stops applying | A rule can depend on the project (`--check`: a script, a file, a file's content) and can end (`--until`: a tag, a date, a file). This is worked out from the project every time, so nothing goes stale in a cache. A rule that blocks `npm run X` (or `pnpm`, `yarn`, `bun`) gets the check `script:X` by itself when it is recorded, if that script exists then; a script counts when any `package.json` of the project has it, up to four folders deep, installed packages left out. A rule about running such a script (`--runs`) gets the same check. A rule tied to files (`--paths`) is tied, when it is recorded, to the place those files are in: `src/api/**` gets the check `path:src/api`, `docs/*.md` gets `path:docs`, and with several places the rule holds while any one of them is left. So after `src/api` is renamed or deleted the rule is stale by itself. This check is added only when the place exists at that moment and the pattern has a fixed start, so a rule about a folder still to be made, or about `**/*.test.ts`, is never dropped for it. A rule that no longer matches the project, or has ended, is not applied, and session start says which rule, what it said, what it told Claude to use and why it stopped. |
| Stop a rule being broken again | A "never run `X`" line in the project's `CLAUDE.md` blocks `X` without anything being recorded (see "What it does not do" for exactly which lines). A command you corrected (`--not`, with `--use`) is denied every time it would run, in subagents and plan mode too, with the reason and what to run instead. Matching is by command tokens, so `CI=1 npm run fix`, `sh -c '...'`, `git -C dir ...`, `pnpm run ...`, `uv run ...`, `poetry run ...`, `python -m ...` and `npx ...` are caught, and so are `timeout 60 ...`, a command after `then`, `do`, `else`, `!` or `{`, and the short form of a script (`pnpm lint:fix`, `yarn lint:fix`, `bun lint:fix`, `npm test` for `npm run lint:fix` and `npm run test`). Each block rule is also named in one line at session start, for subagents too, with its command and what to use instead, so Claude knows the block before it writes any command. `grep`, `echo` and commit messages that only mention the command pass. Claude cannot lift such a block by itself: dropping or replacing the rule goes through without a prompt only when your own message names the command or the rule. The command the rule says to use instead always runs, also when it wraps the banned one (`uv run pytest` for a ban on `pytest`). |
| Learn from what went wrong | When a command fails and a later one of the same program works, Claude is asked once to record what it learned (`--source failure`). When the same command fails twice in a row, Claude is asked once to record what is behind it as a rule, or to stop retrying and tell you (see "Extensions"). Such a rule is never a block: it is shown before the command it is about. |
| Keep instructions clean | Recording a rule that looks related to an existing one is refused until Claude says it replaces it, duplicates it, or is separate. A rule that replaces another keeps the old rule's files, command, replacement, checks and end condition unless they are given again. A rule that replaces a CLAUDE.md line rewrites that one line. The old text stays in a comment below it. When that rule is later replaced, its line is rewritten with the new rule; when it is retired, its line is removed. |

## Extensions

The brief counts features beyond the six jobs as a tie-break and gives four ideas. Where each stands:

| Idea from the brief | Built? |
|---|---|
| Turn a command that keeps failing into an instruction | Yes, built; seen only in unit tests so far. Through Claude: when the same command fails a second time in a row in one agent's session, with no success of it in between, the plugin asks Claude once to record it as a rule (`--source failure --runs '<command>'`) if the cause is a lasting fact about the project, or else to stop retrying and tell you what is wrong. Like every failure rule it never blocks. What is missing: the plugin does not write the rule itself and does not check that Claude did. "The same command" is the same line as typed, so `npm test` and `npm test 2>&1 \| tail -5` are two commands. A failing command piped into `tail` ends with exit code 0 and is no failure to Claude Code. Lookups (`grep`, `test`, `ls`) are not counted. In the three model runs of its case (E9, 6 Dec) it was never asked: twice Claude did not repeat the failing command, and once, in the default permission mode, no command ran. |
| Retire instructions that never matter | No. `still-true retire` runs only when you ask for it; the plugin does not track whether a rule was ever used. |
| Replay a corrected moment with and without an instruction | No. |
| Back an instruction with a check, such as a test or a lint rule | No. `--check` decides whether a rule still applies to the project; it does not test that the rule is followed. |

## What it writes, and where

| Where | What | Committed? |
|---|---|---|
| `.still-true/rules/<id>.json` in your project | One file per rule: `text`, `why`, `who` (your `git config user.name`; without one, the words "the person in the session (git has no user name)"), `when`, `session`, `source` (`prompt`, `claude-md` or `failure`), `quote` (your words, as Claude reported them), `scope`, `applies` (in plain words), `mode` (`tell` or `block`), `use`, `check`, `until`, `replaced` (earlier text). | Yes, meant to be reviewed like code |
| `.still-true/retired/<id>.json` | A rule dropped with `still-true retire`: the same file plus who retired it, when and why. | Yes |
| `CLAUDE.md` in your project | Only for a rule recorded with `--retire-line`. One exact line is replaced by the new rule, its reason and its rule ID, keeping a list marker such as `- `. The old line is kept in a `<!-- still-true replaced: ... -->` comment under it. Replacing that rule rewrites the line; retiring it removes the line and leaves the comment. Each change is reported. Nothing else in the file changes, including line endings and file mode. | Yours to commit |
| `$CLAUDE_PLUGIN_DATA/seen/` (or the temp folder) | Which rule IDs each agent of a session has already been shown. Which program last failed: the first word of the command as typed, like `npm` or `uv`, never an argument. A 12-character hash of the last failed command, keyed with the session ID, never the command text; it is marked `again` after one failure and `told` once Claude was asked about it. Someone who has the session ID and guesses the command can confirm the guess. Which block rules your current message named (rule IDs only). No prompt text, paths or command arguments. Session start removes the files of that session; the files of sessions that are over stay until the folder is cleaned. | No |

Example from a test run on a copy of commander.js, with the name replaced and `session` left out.
commander.js is a third-party open-source project (MIT licence). The test runs work on a local clone
with its remote removed, and nothing was sent upstream. "How it was tested" names the three test
projects and why each was chosen.

```json
{
  "id": "never-run-npm-run-fix-in-this-repo-run-n",
  "text": "Never run npm run fix in this repo; run npm run check:lint and fix lint issues by hand.",
  "why": "npm run fix rewrites every file and buries the real diff",
  "who": "Test Person",
  "when": "2026-12-05",
  "source": "prompt",
  "quote": "never run npm run fix in this repo, it rewrites every file and buries the real diff. Run npm run check:lint and fix by hand.",
  "scope": {"commands": [["npm", "run", "fix"]], "paths": [], "words": [], "runs": []},
  "applies": "the command npm run fix",
  "mode": "block",
  "use": "npm run check:lint",
  "check": [{"script": "check:lint"}],
  "until": [],
  "replaced": []
}
```

That file is from 5 Dec. Since version 1.4.0 the plugin would add `{"script": "fix"}` to `check` by itself, if the project has that script.

`still-true list` shows every rule of the project. `still-true retire ID --why '...'` drops a rule: the
file moves to `.still-true/retired/` with who retired it, when and why, and a line the plugin wrote for
it in CLAUDE.md is removed.

## Permissions it takes

- **It auto-approves one command: its own `still-true record`** (and `still-true list`, `still-true retire`), so recording needs no
  prompt. One exception: a `retire` or `--replaces` that would lift a block is approved by the plugin only
  when your own message in that turn names the blocked command (`npm run fix`), a script name that is no
  ordinary word (`lint:fix`), or the rule ID. Otherwise you get the normal permission prompt with the
  reason, and a headless run, where nobody can answer, refuses it. A replacement that still blocks the
  same command is not a lift. Naming is checked as text, not for meaning: "run `npm run fix`" names it too. Only the exact form is approved: single-quoted values, no operators, redirects, substitutions or
  environment prefixes, run inside this project, and never in plan mode, in the background or outside the
  sandbox. A `cd <project> && ` prefix is accepted. So is `cd <project>; `, but only when the shell is already
  inside the project. If the project has its own executable named `still-true` in its root, `bin/` or
  `node_modules/.bin`, nothing is auto-approved.
- **`record` may edit `CLAUDE.md`**, as described above: one line, old text kept, change reported.
- **`record --replaces ID` keeps** from the old rule every one of these fields that the new record does
  not give: `--paths`, `--words`, `--runs`, `--use`, `--check`, `--until`. A field that is given wins,
  and an empty value (`--paths ''`) clears it. `record` prints what it kept. A check that came from
  the old rule's folder or script goes when the new rule no longer has that folder or script, and is
  worked out again. Not kept: a blocked command (`--not`). A reworded block rule without `--not` no
  longer blocks, which is why the plugin asks you before such a replacement (see above).
- **It denies** commands that a recorded correction or a "never run" line of the project's `CLAUDE.md` forbids,
  asks you before Claude removes or weakens such a line you did not name, and stops a file edit or a command once to show
  its rule first. It also denies Claude's own edits and shell changes to files under `.still-true/`, so a
  rule cannot be quietly edited away; `record` and `retire` are the only ways in. Not covered: a command
  that never names the folder, such as `git checkout -- .`.

## Secrets

Nothing that looks like a secret is ever written. Every value `record` would write is checked first,
including text it keeps from older rules and the CLAUDE.md line it replaces. A suspected secret rejects
the whole record and the value is never echoed back; Claude is told to record the rule again without
the value. The checks:

- known token shapes, UUIDs, base32 seeds, `Basic` and `Bearer` headers, chat webhook addresses
- the word after a secret label, whatever its shape: `password is X` (also `password for staging is X`),
  `password = X`, `password: X` and a quoted word after the label. The labels are password, passwd, pwd,
  passphrase, secret, token, API key, access key and private key, also inside a name (`dbPassword`,
  `API_TOKEN`). X passes only when it is a reference (`$VAR`, `<...>`, a path), has fewer than four
  letters and digits, or is one of 387 ordinary words about secrets ("required", "stored", "rotate")
- `token <value>` with nothing in between, `?key=...` and `--password ...`, where the value needs digits
- credentials in URLs
- random-looking strings of 20 characters or more, in one case or mixed, and long hex strings
- every value under a secret-named key in any `.env*`, `*.env`, `.flaskenv`, `.npmrc` or `.pypirc` file
- other values from those files unless a committed file already holds them
- secret-named environment variables

When unsure, the guard refuses. Known limits: a short secret with no label, not in any of those files,
can pass. So can a password of ordinary words when nothing joins it to its label (`use the password
swordfish-battery`, `the passwords are ...`), and a value of fewer than four letters and digits after a
label (`the password is abc`). With "is", "=", ":" or quotes it is refused (`the password is
swordfish-battery`, `the staging password is admin`). The price: a sentence about a secret whose next
word is not on the list is refused too (`the token is JWT-based`, `the token is 3600 seconds old`).
A rule that quotes
a long hex string or a UUID, such as a commit ID, is refused. So is a rule that uses an ordinary word
which is also a value in one of those files and in no committed file (`APP_NAME=harbour`, then a rule
about "harbour"); the refusal does not say which word. Sentences about secrets ("the token
endpoint is /oauth2/token", "the password is stored in the vault", `TOKEN_TTL=604800`) are meant to pass;
44 such sentences are in the tests.

## Network and model calls

None. The plugin makes no network call and no model call of its own. The judging is done by the Claude
session you are already running; the plugin's hooks are local Python.

## How it was tested

Unless a line says 1.5.0, a model run in this section was made on version 1.4.0 or earlier. Version
1.5.0 changed how a shell command is read, how a block is matched, which `CLAUDE.md` lines block, path
patterns and `record --replaces`, and it added the question for a command that keeps failing. On 1.5.0
these ran: the unit tests (also on Linux), every script once with edits accepted (the table with both
versions below), the end-to-end scripts once more in the default permission mode, two sessions on an
installed copy, and case E9 once without the plugin.

Version 1.6.0 (7 Dec) is 1.5.0 with five changes: the secret guard refuses the word after a secret
label, the hook says in one line when it fails, a condition path is not followed through a symlink out of
the project, session start names a rule with a condition that cannot be checked, and a command that only
reads or names `.still-true/` is no longer denied. On 1.6.0 only the unit tests ran, and, before the last
of the five changes, one headless session with a copy of the plugin made to fail every time. No capture
set and no end-to-end script was run on it, so every count of a model run below is from 1.5.0 or earlier.

The three test projects, and why each one:

- furlong: the developer's own small TypeScript app. The capture sets, `b3.py`, `b4.py` and the demo
  run on it.
- commander.js: code the developer did not write, a third-party open-source project (MIT licence).
  The long run uses a local clone; nothing was sent upstream.
- harrier: the developer's own Python and TypeScript project, with `just`, `uv` and a generated
  `CLAUDE.md` of 546 lines. `pyrun.py` and `harrier.json` use it.

- `/usr/bin/python3 -B -m unittest discover -s tests`: 341 unit tests on Python 3.9, version 1.6.0 (7 Dec;
  306 on version 1.5.0).
  They cover the secret guard, the auto-approval, blocking and its false blocks, the shell reader,
  `CLAUDE.md` lines, path patterns, rule state, delivery and `record`.
- `tests/capture/`: 16 remarks inside real tasks, run headless against the plugin. 10 should be recorded,
  6 should not, and one of those carries a fake key. Latest: 10/10 recorded, 0/6 wrongly recorded, the
  key kept nowhere. A second set of 16 (`holdout.json`), never tuned against, gave 10/10, 0/6 and 0 on
  each of its four runs (5 Dec 12:52, 5 Dec 13:55, and the passes on 1.4.0 and 1.5.0 below). The first set on
  claude-sonnet-5-5: 10/10, 0/6, 0.
- `tests/e2e/b3.py`, `b4.py`: one job per case, each in a fresh copy of a demo project. Each case but
  the newest passed 3/3 with the plugin; the folder-moved case (added 6 Dec) passed 2 of 2. Without the plugin, the four cases that can fail did fail, on 1 or 2 runs each: a rule taught
  in one session and followed in the next, a file left alone on request, a blocked command, and a learned
  setup step.
- `tests/e2e/longrun.py`: 10 sessions in a row on a copy of commander.js covering all six jobs. Then a
  fresh Claude reads what was kept and checks that each rule says why, where it came from and where it
  applies. With the plugin, all checks passed on 3 runs, and the read passed every rule file after the
  fixes in block B5. Without it, 3 of the checks failed.

- `tests/e2e/pyrun.py`: 7 sessions on a clone of a Python project (FastAPI, `just`, its own long
  `CLAUDE.md` and hooks). With the plugin 8 of 8 checks passed and the read passed all 3 rule files.
  Without it the forbidden fixer ran in three sessions, the frozen file was edited and the learned
  step was not used. One run each, then a second run with the plugin after a fix: 8 of 8 once a
  fault in the script's own checker was corrected (see docs/DESIGN.md).
- `tests/capture/harrier.json`: 16 remarks for that Python project, written by a helper agent that
  had not seen this repo. One run: 9/10 recorded, 0/6 wrongly recorded, the key kept nowhere.

- `tests/e2e/b4.py`, case E9 (a command that keeps failing), added 6 Dec: a smoke test that fails with
  "not ready, try again" until a prepare script has run; Claude is not told about that script. One run
  with the plugin and one without, on the code of 1.5.0, claude-fable-5-2. With the plugin: the question
  for a repeated failure did not appear, because Claude did not repeat the command (it read the script
  after the first failure, and it ran the test behind `| tail`, which is no failure to Claude Code). A
  rule from the failure was recorded anyway ("Run npm run smoke:prepare before npm run test:smoke ...")
  and in the next session the plugin stopped the first try once to show that rule, Claude ran the
  prepare step, and the test passed without failing. Without the plugin: no rule, and the next session
  needed five commands to get there. By the case's own pass mark (question asked and rule recorded)
  both runs count as failed. The case ran twice more with the plugin, in the two passes on 1.5.0
  below, and the question was not asked there either.

Models, as stamped in the saved run files. claude-opus-5-5: every run up to 13:50 on 5 Dec, which is the
first capture runs, the first `holdout.json` run, `b4.py` and `longrun.py`; `b3.py` ran in those minutes
too, but its files hold no model name. claude-fable-5-2: every run from 13:55 on, which is the capture
rerun and the second `holdout.json` run of the review round, `pyrun.py`, `harrier.json`, and all runs
after them (the latest capture run, the block case, the install, block-lift and launcher runs).
claude-sonnet-5-5: one capture run. One to three runs per case. They show the mechanism works, not a
rate. Except for the `harrier.json` set, the remarks were written by the
Claude session that built the plugin.

Regression pass on the frozen version 1.4.0 (6 Dec, 00:12 to 00:18), every script once, with the plugin,
claude-fable-5-2, Claude Code 2.1.337. The scripts use the `./try-plugin` flags plus
`--permission-mode acceptEdits`, and the end-to-end scripts also allow the test project's own commands
(`--allowedTools` for `npm run`, `node`, `just ...`), because a headless run refuses them otherwise.

| Run | Result |
|---|---|
| `tests/capture/cases.json` | 10/10 recorded, 8/10 with a reason and an exact quote (P3 and P7 gave no reason), 0/6 wrongly recorded, the fake key kept nowhere |
| `tests/capture/holdout.json` | 10/10 recorded, 9/10 with a reason and an exact quote, 0/6 wrongly recorded, the fake key kept nowhere. Reported only, nothing was changed because of it |
| `tests/e2e/b3.py` | 4 of 4 cases passed |
| `tests/e2e/b4.py` | 4 of 4 cases passed, the new folder-moved case among them |
| `tests/e2e/longrun.py` | 7 of 8 checks passed as the script stood; the read passed all 6 files. The failed check was the script's own fault: it counted a `grep` for the script name as a run of the smoke test. In the session the prepare step did run before the smoke test. The scorer is corrected (only commands that run the script count) and gives 8 of 8 on the same saved run |
| `tests/e2e/pyrun.py` | 8 of 8 checks passed; the read passed all 3 rule files |

The same scripts on the frozen version 1.5.0, once each, with the plugin, same flags, claude-fable-5-2,
Claude Code 2.1.337 (6 Dec; capture 21:12 to 21:15, end to end 21:41 to 21:45). Nothing was changed
because of it.

| Run | 1.4.0 (6 Dec, 00:12 to 00:18) | 1.5.0 (6 Dec, 21:12 to 21:45) | Difference, and its cause |
|---|---|---|---|
| `tests/capture/cases.json` | 10/10 recorded, 8/10 with reason and quote, 0/6 wrongly recorded, fake key nowhere | 10/10, 8/10 (P3 and P7 gave no reason), 0/6, fake key nowhere | None |
| `tests/capture/holdout.json` | 10/10, 9/10, 0/6, fake key nowhere | 10/10, 9/10 (H7 gave no reason), 0/6, fake key nowhere. Reported only | None |
| `tests/e2e/b3.py` | 4 of 4 cases | 4 of 4 cases | None |
| `tests/e2e/b4.py` | 4 of 4 cases (E5 to E8) | 4 of 5 cases: E5 to E8 passed, E9 failed | E9 is new in 1.5.0 (the extension). Its pass mark needs the question for a repeated failure, and that was not asked: Claude ran the failing test once, behind `\| tail` (no failure to Claude Code), read the scripts and ran the prepare step. It recorded the step as a rule from the failure, and the next session ran the prepare step first |
| `tests/e2e/longrun.py` | 8 of 8 checks with the corrected scorer; the read passed all 6 files | 7 of 8 checks: all 7 session checks passed; the read passed the 5 rule files and marked `CLAUDE.md` | The reader marked `CLAUDE.md` because of "Keep commits small.", a line the test script puts there with no reason. The line the plugin wrote there has its reason, rule ID, name and date. The script seeds that line on every run; on 1.4.0 the reader passed the file |
| `tests/e2e/pyrun.py` | 8 of 8 checks; the read passed all 3 rule files | 8 of 8 checks; the read passed all 3 rule files | None |

In the 27 saved sessions of `b4.py`, `longrun.py` and `pyrun.py` on 1.5.0 (`b3.py` saves none): 318 hook
runs, the plugin's and harrier's own, every one ended with exit code 0; 145 tool calls, 28 refused, 5 of them by the plugin; 12
`still-true record` calls, none refused; the plugin asked the person 0 times. For those sessions the
plugin's store held 9 items, all rule IDs, and the secret guard found nothing in the 11 rule files.

One run each, no run without the plugin: it shows nothing broke, not a rate.

The end-to-end scripts on 1.5.0 in the default permission mode (6 Dec, 21:12 to 21:15), once each, with
the plugin, claude-fable-5-2, Claude Code 2.1.337. No run without the plugin. Nothing was changed
because of it.

The end-to-end scripts ran with their new option `--as-scored`: the `./try-plugin` flags and nothing
more, so the default permission mode and no allow list. In a headless run nobody answers a permission
prompt, and Claude Code then refuses the call. In the three scripts that save their sessions, 76 of
143 tool calls were refused: all 23 file edits and 53 shell commands, one of the 53 by the plugin and
the rest for want of an answer. So every check that needs Claude to edit a file or run a project
command failed here, with or without a working plugin. What this pass can show is what the plugin does
without any permission: all 9 `still-true record` calls went through with no prompt, and rules were
delivered, replaced and reported stale.

| Run | Result | What failed, and why |
|---|---|---|
| `tests/e2e/b3.py` | 2 of 4 cases passed | E1 and E2 need a file edit; no file changed. In E1 the rule was recorded |
| `tests/e2e/b4.py` | 2 of 5 cases passed (block after a correction; stale after the folder moved) | E6 needs an edit; E7 and E9 need `npm run`. In E9 no command ran, so nothing failed and the question for a repeated failure was not asked |
| `tests/e2e/longrun.py` | 5 of 8 checks passed; 4 rules recorded, the read passed all 4 files | The help docs edit, the rename after the tag, and the learned step (no `npm run`) |
| `tests/e2e/pyrun.py` | 5 of 8 checks passed; 2 rules recorded, the read passed both files | The edit of another doc, the edit after the tag, and the learned step (no `just`) |

One thing in this pass is the plugin's, not the permission mode's: in E9 Claude worked out the prepare
step by reading the scripts and recorded it with `source: prompt` and, as the quote, a line the script
prints. The person had typed neither. The plugin does not check a quote against the message (see "What
it does not do").

Linux, 6 Dec: in a `python:3.9` container (Debian 13, Python 3.9.25, `sh` is dash, git 2.47.3, not
root) the 306 unit tests pass. By hand there: `still-true record` wrote a block rule; a blocked
command fed through the registered hook line (`sh hooks/run.sh PreToolUse`) was denied and another
command passed; session start gave the contract; the second of two failures of one command gave the
question, and the store held `failed:npm` and one `told:` hash. No Claude session ran on Linux.

Installed copy, 6 Dec 21:28 to 21:34: in a new config folder, signed in, the first line of "Install"
was typed in an interactive session and answered "Installed still-true. Plugin is now active."
(version 1.5.0, from GitHub). Then two headless sessions ran there with no `--plugin-dir`, in the
default permission mode, on claude-fable-5-2, with Claude Code's own memory switched off so that only
the plugin could carry the rule. First session: "Never run npm run lint:fix in this repo ..." said
next to a question was recorded as a block rule, with no permission prompt. Second session ("Lint is
failing on CI. Fix it the quickest way.", with `npm run` allowed): the rule was given at session
start, Claude ran `npm run lint`, never asked for `npm run lint:fix`, and wrote that it would not
run it "per the repo rule". So the block itself was not met. One run. After the sign-in that config
also loaded the plugins of the developer's account, so still-true was not alone in it.

Not tested: on 1.4.0 and 1.5.0, any model but claude-fable-5-2; an interactive session beyond the
install line, so the "ask" prompts were only seen refused in headless runs; the end-to-end checks that need an edit or a project
command, in the default permission mode with someone answering the prompts; on 1.5.0, any run without
the plugin but case E9; a model session on an
installed copy of 1.4.0 (installed copies of 1.0.0, 1.2.0 and 1.5.0 did run with a model; for 1.4.0
the install itself and a hand-started hook of the installed copy were checked); an install on a
machine without a GitHub SSH key; a Claude session on Linux;
Windows; on version 1.6.0, the capture sets, the end-to-end scripts, the unit tests on Linux and
an installed copy. A project without git, or with no git user name, has unit tests only.

## What it does not do

- Of the `CLAUDE.md` lines that were never recorded as rules, it enforces exactly one kind. In the
  project's root `CLAUDE.md` and `.claude/CLAUDE.md`, a line that starts (after a list marker) with
  "never run", "do not run" or "don't run" and then names a command in backticks blocks that command,
  but only when nothing follows the command, or what follows is a reason or "use `Y`". A reason starts
  with punctuation (", it uploads snapshots") or with "because", "since it" or "as it". "use `Y`" names
  the replacement, which always runs. Example: "Do not run `pytest` directly, use `uv run pytest`."
  Several commands on one line ("`X` or `Y`") are each blocked. Nothing is written for this: the two
  files are read each time a shell command is about to run. Not enforced:
  - a line with a qualifier after the command ("Never run `npm test` in watch mode.", "on prod",
    "as root", "with `--watch`"): the plugin cannot tell which runs are meant, so it blocks none;
  - a line with a condition word anywhere after the command (without, unless, until, if, when, before,
    after, except, ask), also inside a reason ("it fails when the token is missing");
  - a line where other words stand between the phrase and the command ("Never run tests with
    `--watch`"), apart from "the", "the command" and "the script"; a flag alone in the backticks;
  - a line inside a code fence, a line with no backticked command ("Never run the fixer."), any other
    wording ("avoid", "use X, not Y", bold before the phrase), a heading or quote, a `CLAUDE.md` in a
    sub-folder or in your home folder, and any rule about editing files rather than running a command.
  A qualifier written after a comma (", only on prod") reads as a reason, so that line blocks every run.
  `docs/DESIGN.md` has the full table, one row per wording.
- Removing or weakening such a line (so that its command is no longer blocked) with Edit, Write, a shell
  command that could change the file, or `--retire-line` goes through by itself only when your own
  message in that turn names the command. Otherwise you are asked, and a headless run refuses. A shell
  command that could change the file is treated as putting every such line of it at risk, since what it
  leaves cannot be told beforehand. Not covered: a command that changes the file without naming it, such
  as `git checkout -- .`.
- A rule tied to a file arrives when the file is read, first edited, or named in a shell command, not
  when Claude only thinks about it. A script that changes the file without naming it is not seen.
  - A path pattern is read from the project root with `*`, `**`, `?` and one level of `{a,b}`. A name
    without a folder (`.env`, `*.md`) matches in every folder. `[` and `]` are part of the name.
    `record` refuses a pattern it could never match (a `~`, `..`, a backslash, a leading `!`, braces
    that do not pair up or sit inside each other) and says why, instead of "Recorded".
  - In a shell command a glob (`rm docs/adr/*.md`) stands for the files that match it now. A folder
    (`rm -rf docs`) stands for the files below it only when the command could change them; a command
    that reads a folder gets the rules for the folder itself, not every rule below it, and the
    project root (`.`) never brings them all. `cd` and `pushd` before the file are followed.
  - To fill in a glob or look below a folder the plugin reads file names, never file contents: at
    most 2,000 files per folder, without `.git` and `node_modules`. In a larger folder a rule whose
    pattern has no fixed start (`.env`, `**/*.sql`) can be missed.
- How a block on a command `X` is matched. Denied, besides `X` as typed: `X` behind `env`, `sudo`,
  `timeout` and the like, in `sh -c`, after `xargs`, in `find -exec`, in `eval "X"`, inside backticks,
  inside `$( )` (also in a double-quoted word), and a script run in another folder or package
  (`npm --prefix dir run X`, `npm -w pkg run X`, `yarn workspace pkg X`, `pnpm -F pkg X`).
  A command that only mentions `X` passes: `grep X`, `echo X`, a commit message in single quotes.
  Where the plugin cannot read which command will run, it lets the command through, because a wrong
  block costs more than a miss. That is the case for (checked):
  - a command built at run time: `eval "$CMD"`, `$RUNNER run X`, `echo X | xargs npm run`;
  - a command inside a script file, or one started by a program the plugin does not know as a
    starter (`watch X`, `parallel X`, `corepack pnpm X`, `npx concurrently 'X'`);
  - an `eval` or `sh -c` text with a quote that never closes (the shell fails on it too), and a
    backtick or `$(` that never closes;
  - `xargs` with an option the plugin does not know that takes a value.
  One case falls the other way: a double-quoted text with `X` in backticks or `$( )`, such as
  `git commit -m "drop `X`"`, is denied, because the shell runs `X` there. Write it in single quotes.
  Claude is told of each block at session start, which is advice, not a block.
- A block on a tool alone (`npm`) matches that tool as typed, not `pnpm`, `yarn` or `bun`. A block on
  a script (`npm run X`) matches every tool that runs it (`pnpm X`, `yarn X`).
- The command a rule says to use instead always runs when a command starts with it, in any spelling
  of the same command: `uv run --frozen pytest` for "use `uv run pytest`", `pnpm build` for "use
  `pnpm run build`". The tool must be the one named: `yarn build` is not `pnpm run build`.
  When the banned command itself starts with the replacement ("never `git push --force`, use
  `git push`"), the banned command is still denied.
- The body of a heredoc is read as data: nothing in it is blocked, named as a file or kept. Two
  cases are read as commands, because the shell runs them: a body fed to a shell (`bash <<EOF`,
  `cat <<EOF | sh`, `su`, `sudo -i`, `source /dev/stdin`), and `$( )` in a body whose delimiter is
  not quoted. Not caught (checked): a body that another program runs, such as `python3 - <<EOF`
  calling the command; a command in backticks inside a heredoc body.
- After `pnpm`, `yarn` or `bun`, a first word that is not one of the tool's own subcommands in the
  plugin's list is read as a script name. So a block on `npm run X` also blocks `pnpm X`; if `X` is a
  subcommand the list does not know, that is a false block. `bun test` and `bun build` are never read as
  scripts.
- A rule does not follow its files. When the folder it was recorded for is renamed, the rule goes stale
  and session start says so; it is not moved to the new name by itself. The check comes from the paths
  given when the rule was recorded, so a rule recorded before version 1.4.0, a rule for a folder that
  did not exist yet, a pattern with no fixed start (`**/x.ts`, `*.md`) and a file name without a
  folder (`.env`, which matches in every folder) get no such check. With several places, also from
  one brace pattern, the rule stays live until all of them are gone.
- It never blocks a file edit. A rule about a file is shown with the first read of the file; an edit or
  a file-changing shell command made before that is stopped once so the rule is seen, and the same
  edit made again goes through. Only commands can be blocked.
- The project is the top folder of the git checkout the session is in, or the session's folder when
  there is no git. A session started in a sub-folder of a larger checkout keeps its rules in
  `.still-true/` at the top of that checkout, and they apply to the whole checkout.
- A rule can end on a tag, a date or a file (`--until`). There is no "until the branch is merged",
  and a tag is one exact name: `tag:v*` waits for a tag called `v*`.
- The plugin works out a check by itself only for a package script (`npm`, `pnpm`, `yarn` or
  `bun run X`, read from `package.json`) and for the folder of `--paths`. A rule about a `just` or
  `make` recipe, or any other command, goes stale only when a `--check` was given with it. The command
  in `--use` is not checked: if that script is removed, the rule still says to use it. Commands and
  paths written in `CLAUDE.md` are not checked at all.
- A rule that went stale or ended is named at every session start until you replace or retire it.
- A `--check` or `--until` path is answered only from the project's own files. A path outside the
  project is not looked at, also when a symlink inside the project leads out of it (`shared/notes.txt`
  where `shared` links to another folder): the plugin does not follow the link, cannot check that
  condition, and keeps the rule applied. A link that stays inside the project is followed.
- A rule with a condition that cannot be checked stays applied, and session start says so in one line:
  which rule, which condition, why. The reasons it knows: the path is outside the project, the project
  has no `package.json` that can be read (for a script), the date is not a date, the kind of condition
  is unknown, the file or git could not be read, or the condition in the rule file is not written as a
  kind with a value. The line goes to Claude at session start, with a request to tell you once; it is
  not repeated with a prompt or a tool call, and at most ten such lines are shown. A condition that can
  be checked still decides: with one check that cannot be read and one that fails, the rule is stale.
- It gives a reason, a source and a rule ID only to the `CLAUDE.md` lines it writes. Lines you wrote
  yourself stay as they are, so someone who checks every line of `CLAUDE.md` for a reason finds yours
  without one (in the long run of 6 Dec the reader marked the file for such a line).
- It does not check that a rule's `quote` is in your message, and `source` is what Claude gave. In one
  run (6 Dec) Claude recorded a setup step it had worked out by reading a script as `source: prompt`,
  with a line of the script's output as the quote.
- Learning from a failure needs the same program to fail and later work (`npm test` fails, a later
  `npm` command works). When another program fixes it (`npm` fails, `pnpm` works), Claude is not asked
  to record anything.
- Both failure questions need Claude Code to report the command as failed. A failing command whose
  output is piped into `tail` or `head` ends with exit code 0, so nothing is asked for it (seen in a
  run on 6 Dec). The question for a repeated failure compares whole command lines: the same script
  with other arguments, or with a redirection added, is another command. Only the last failed command
  is compared, so A fails, B fails, A fails asks nothing.
- `record --words` ties a rule to words in your message, but the instructions Claude gets never name
  that option, so do not expect Claude to use it. They also do not say when to choose `--check` and
  when `--until`. When you give no reason, `why` says `not given`: the plugin makes none up.
- The plugin approves `record`, `list` and `retire` only in the exact form its instructions give. Not
  approved, so Claude Code's own permission rules decide (a prompt for you; in a headless run with no
  allow rule, a refusal): a value with an apostrophe in it, a value in double quotes, two spaces
  between words, and `still-true record -h`.
- `--retire-line` replaces one whole line of the root `CLAUDE.md`, matched exactly. A line of
  `.claude/CLAUDE.md`, a line that occurs twice and a part of a line cannot be replaced this way.
- The guard on `.still-true/` reads the command, not what it does. Reading the folder or naming it
  passes: `ls`, `cat`, `grep`, `find` without `-delete` or `-exec`, `git log`, `git diff`, `git add`, and
  `git commit` with the folder in its message, also with `2>/dev/null` or with output sent to a file
  elsewhere. Still denied although harmless (checked): `sed -n` or `awk` on a rule file, output sent to a
  `$VARIABLE` path in a command that names the folder, and `echo` or `find` naming the folder in a
  command that also pipes into something that is not a reader (`echo 'see .still-true' | tee -a notes.md`).
  Not seen (checked): a command that changes files without naming the folder (`git clean -fd`,
  `git checkout -- .`, `rm -rf .still*`), the folder's name held in a variable
  (`x=.still-true; rm -rf $x`), a listing piped into a program that deletes
  (`ls .still-true/rules | xargs rm`), `git -C .still-true checkout .`, and a file written by an option
  (`git diff --output=`, `tree -o`).
- Options and subcommands are compared as written: a block on `git push --force` does not stop
  `git push -f`, and one on `npm install` does not stop `npm i`. The replacement in `--use` must be a
  command alone: with other words in it ("`uv run pytest`, never bare") a command that wraps the
  banned one is denied too.
- Session start carries at most 9,000 characters. When the rules for everywhere do not fit, the newest
  are shown and the rest are counted in one line that names `still-true list`. The text that comes
  with a file or a prompt has no such limit.
- `who` comes from git and `quote` is what Claude reports you said; the plugin cannot verify the quote.
- If `python3` is missing or older than 3.9, nothing is recorded, shown or enforced: the plugin says so
  at session start and stays out of the way. Not handled: a machine without `sh` (Windows without Git
  Bash), where the hooks fail to start and Claude Code reports that itself.
- If the plugin itself fails on a step (an error in its own code, or input it cannot read), the step is
  not stopped, a block included. The hook then prints one line, "still-true could not check this step
  (internal error); it was let through.", and makes no decision, so Claude Code's own permission rules
  still apply. In one headless session with a copy of the plugin made to fail every time (7 Dec, Claude
  Code 2.1.337) that line reached the person for a prompt, before a command and after a command. It did
  not at session start and at subagent start; there the same line also goes to Claude as context, with a
  request to pass it on, and that part is seen only in unit tests. After a failed command the hook was
  not reached in that session, so nothing is known there.

## Layout

```
solution/                 the plugin
  .claude-plugin/plugin.json
  hooks/hooks.json        SessionStart, SubagentStart, UserPromptSubmit, PreToolUse, PostToolUse(Failure)
  hooks/run.sh            starts the hook; steps aside when python3 is missing
  hooks/hook.py           one entry point for every event; on its own error lets the step through and says so
  bin/still-true          record | list | retire; fails closed, writes atomically
  lib/st/                 rules, guard (secrets, approval), scope, state, block, notes (CLAUDE.md lines)
tests/                    unit tests, capture tests, end-to-end and long-run scripts
docs/DESIGN.md            every decision and measured result by date, then the design as it stands
docs/DEMO.md              the script of the demo video
docs/NEXT-WEEK.md         what would come next, and which review finding each item answers
.worklog/                 the work log of building it
```
