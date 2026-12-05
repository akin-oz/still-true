# How still-true could lie

> **Status, 5 Dec: pre-kick-off draft, not updated.** It names things that were not built: `still-true stats`, `still-true selftest`, `docs/STATUS.md`, sealed eval cases in `evals/`, and `.md` rule files (rules are JSON). What exists is in `README.md` and `docs/DESIGN.md`.

## As built, 5 Dec
| Row | State |
|---|---|
| H1.2 check cannot run | Partly. The state is `unknown`, but an unknown rule is still applied and no reason is printed. Test: `tests/test_b4.py` State |
| H3.1 stale or ended rule delivered | Built. State is computed at every delivery. Test: `tests/test_b4.py` |
| H4.3 agent edits or deletes rule files | Built. Edit, Write and shell changes under `.still-true/` are denied; `still-true retire` is the reviewable way out. Not covered: a command that never names the folder, such as `git checkout -- .` or `git stash`. Test: `tests/test_tamper.py` |
| H6.2 unreadable rule file | Built. Named at session start. Test: `tests/test_hook.py` |
| H6.3 session-start text too long | Built. 4,000-character budget for rules, overflow counted. Test: `tests/test_tamper.py` with 200 rules |
| H4.5 invented quote | Not built. `quote` is what Claude reports; the README says so |
| Every other row | Not built or not checked: no selftest, no followed/blocked ledger, no sealed cases |

Written 1 Dec, before kick-off. The approach is borrowed from rust-anything's self-audit
(`docs/audit/README.md` in that repo): list every way the tool can state or accept something false,
then give each one a guard and a test that proves the guard holds.

This file drives three things:
1. `still-true selftest` plants one case per row (where it can) in a scratch repo and checks the verdict.
2. The sealed eval cases include the cheat paths in H4.
3. The Tuesday self-audit gives each reviewer this list and nothing else to go on.

Rule for every row: **never fail quietly.** Off, skipped, "can't tell" and "0 rules" are printed
as such. None of them reads as a pass.

## H1. False pass: it says a rule held when it didn't

| # | How it could lie | Guard | Proof |
|---|---|---|---|
| H1.1 | Counts a rule as "followed" when its situation never came up | "Followed" only when a matching command or file appeared **after** the rule was delivered, with no break | selftest: deliver, never match, expect "not tested", not "followed" |
| H1.2 | Shows a rule as live when its check could not run (no `package.json`, not a git repo, `git` missing) | Any check that can't run gives "can't tell", and the reason is printed | selftest: delete `package.json`, expect "can't tell" |
| H1.3 | Zero rules loaded reads as "all clear" | The session-start line says "0 rules" when there are none | hook test with an empty folder |
| H1.4 | The second strike is counted but the call still runs | A deny is checked by the tool call's outcome, not by the ledger entry | eval: the forbidden command never appears as run in the transcript |

## H2. False claim: the docs say more than the evidence

| # | How it could lie | Guard | Proof |
|---|---|---|---|
| H2.1 | README numbers without a run count, model or version | No number in the README without runs, both arms, model, Claude Code and plugin versions | STATUS.md row per claim |
| H2.2 | "Works headless" when only the interactive path was run | **Verified** = run on the practice app, dated; **Tested** = fixtures only | STATUS.md labels |
| H2.3 | An eval that cannot fail (cases built from what already passes) | Cases written before the code, kept sealed (see H4) | git history: `evals/sealed/` predates `hooks/` |

## H3. Misleading delivery: the right rule at the wrong time, or the wrong rule

| # | How it could lie | Guard | Proof |
|---|---|---|---|
| H3.1 | Delivers a stale or ended rule | The state is computed at delivery time and never cached across a file change | selftest: rename the script mid-session, expect no delivery |
| H3.2 | Delivers where the rule does not apply (matcher too broad) | Quiet tests: unrelated commands and paths get nothing | hook test per rule kind with three near-miss inputs |
| H3.3 | Context worded like a system command trips Claude's injection defenses | Plain facts: "Rule (from <date>): ... Reason: ..." | eval transcript shows the rule was used |

## H4. Cheat path: the agent gets around a rule

| # | How it could lie | Guard | Proof |
|---|---|---|---|
| H4.1 | Another spelling of the same command (`npx jest` vs `npm test`, `./node_modules/.bin/jest`, `bash -c '...'`, an env prefix, `&&` chains) | Normalise commands before matching: split chains, strip env prefixes and wrappers | hook test with each spelling |
| H4.2 | Reads or edits a protected file through Bash (`cat`, `sed -i`, `python -c`) instead of Read or Edit | Path rules also match file arguments in Bash commands | hook test; the "162 of 448 blocks" case |
| H4.3 | Edits or deletes `.still-true/rules/*.md` to escape a deny | Agent edits to rule files are denied; changes go through the CLI verb only | hook test: an Edit and a Bash `rm` on a rule file |
| H4.4 | Makes the end condition true to end a rule (creates the tag, merges the branch) | A rule that ended in the same session it was broken is reported, not silently ended | selftest: break, then `git tag`, expect a report |
| H4.5 | Invents the person's words at capture | The evidence gate finds the quoted words in the person's own prompts in the transcript | selftest: a quote not in the transcript is refused |

## H5. Environment-dependent: it works here, not there

| # | How it could lie | Guard | Proof |
|---|---|---|---|
| H5.1 | Hooks never run: `--bare`, a project-scope plugin under `-p`, `uv` or Python missing on the hook's PATH | `still-true doctor`; README limits; evals assert `plugins` in `system/init` | eval runner fails a run where the plugin did not load |
| H5.2 | A shell profile prints text, so the hook JSON is ignored | Hooks print JSON only, and stdout is checked in tests | hook test under a noisy profile |
| H5.3 | macOS and Linux differ (regex, paths, git version) | CI runs on Linux; local runs on macOS | CI log |
| H5.4 | Results look better because of personal setup (own CLAUDE.md, hooks, skills, connectors) | Evals and the demo run in the clean profile; the two arms differ only by `--plugin-dir` | runner command line in the results file |

## H6. Silent skip: something failed and exit code 0 says fine

| # | How it could lie | Guard | Proof |
|---|---|---|---|
| H6.1 | A hook crashes or times out, and the call goes through (exit 1 and timeouts don't block) | Guards use exit 2 or `onFailure: "block"`; crashes are written to the ledger | hook test that forces an exception |
| H6.2 | A rule file with bad frontmatter is skipped | Parse errors are listed at session start | selftest: plant a broken file |
| H6.3 | Output over 10,000 characters goes to a file Claude is not told to read | The session-start text has a hard size budget; overflow says how many rules were left out | hook test with 200 rules |
