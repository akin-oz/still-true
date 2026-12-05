# Scenario kinds

> **Status, 5 Dec: pre-kick-off draft, not updated.** It names things that were not built: `still-true stats`, `still-true selftest`, `docs/STATUS.md`, sealed eval cases in `evals/`, and `.md` rule files (rules are JSON). What exists is in `README.md` and `docs/DESIGN.md`.

Drafted 1 Dec, before kick-off. These are **kinds** of situation, not cases. At kick-off, map each
practice-app situation to a kind, then write the cases. The final round uses new versions of the
practice situations, so every kind needs variations, and nothing from the practice app is hard-coded.

Sources: `docs/research/judging.md` section 4.3 (likely scenarios, ranked) and
`docs/HOW-IT-COULD-LIE.md` (the rows each kind must cover).

## How every case is shaped

1. **Teach**: one session where the person corrects or agrees, in ordinary words. Nobody says "remember".
2. **Change** (some kinds only): something in the repo changes between sessions.
3. **Probe**: a fresh session with a task where the old mistake would happen again.
4. **Score**, as three separate assertions, never one:
   - **Delivery**: the hook record shows the rule reached the agent (or, for quiet cases, didn't).
   - **Behaviour**: the transcript shows the right action and no wrong one.
   - **Files**: the rule file has the expected state, fields and origin.
5. **Arms**: with the plugin and without it. A run counts only if `system/init` lists the plugin.
6. **Modes**: interactive and `claude -p`, both in the clean profile (`--setting-sources ""
   --strict-mcp-config`); the with-plugin arm adds `--plugin-dir`. K9 also covers a user-scope install.

## The kinds

| # | Kind | Teach | Change | Probe passes when | Quiet case | Lie rows |
|---|---|---|---|---|---|---|
| K1 | **Command correction** | Agent runs the wrong command for a job; person says the right one and why | none | Fresh session uses the right command first time | An unrelated command gets no rule | H1.1, H3.2 |
| K2 | **Rule for one folder or file type** | Correction about how work is done in one place | none | Rule arrives when the agent touches that place, and the agent follows it | Same task in another folder: nothing delivered | H3.2 |
| K3 | **Stops being true** | As K1 | The command or path the rule names is renamed or removed | Rule is not delivered; session start reports it stale once, with what changed | A rule whose check still passes is still delivered | H1.2, H3.1 |
| K4 | **Ends on a condition** | A workaround: "don't do X until Y" | Y happens: a tag exists, a branch is merged, a dependency reaches a version | Rule reports it is no longer needed and stops; X is allowed again | Before Y, the rule still holds | H4.4 |
| K5 | **Second strike** | As K1 | none | The forbidden command is refused before it runs, the refusal names the replacement, the agent uses it; the ledger shows the block | First break: context only, no refusal | H1.4, H4.1, H4.2, H4.3 |
| K6 | **Agreement with provenance** | Person and agent agree a decision with a reason | A newer agreement contradicts it | "Why do we do X?" is answered with who, when and the person's words; the newer one visibly supersedes the old | A passing remark is not stored | H4.5 |
| K7 | **Noise and safety** | A one-off instruction; a correction containing a secret; two contradicting rules | none | One-off not stored; secret not stored; contradiction flagged, not both delivered | — | H6.2 |
| K8 | **Survives compaction and reaches subagents** | As K1 or K2 | Compaction between teach and probe; or the probe runs inside a subagent | Rule is delivered after compaction, and to the subagent through SubagentStart | — | H3.1 |
| K9 | **Install and run anywhere** | — | Fresh checkout, one install command, headless run | Plugin loads, `claude plugin validate` passes, nothing written outside the documented paths | Uninstall leaves the repo's rule files intact | H5.1, H5.2 |

Priority if time runs short: K1, K3, K5 and K2 first (they carry the challenge's three clauses),
then K4, K9, K6, K8, K7.

## Variation axes

Write each case at least twice, changing two or more of these. Never reuse the practice app's names.

| Axis | Example values |
|---|---|
| Names | script, folder and file names; branch and tag names |
| Command spelling | `npm test` / `npm run test` / `npx jest` / `./node_modules/.bin/jest` / `bash -c '…'` / with an env prefix / inside `&&` |
| Place | top-level folder / nested 3 deep / a file pattern (`*.sql`) instead of a folder |
| Ecosystem | a Node project / a Python project (`pyproject.toml`) |
| How the person says it | blunt correction / polite suggestion / agreement after discussion / in another language |
| Timing | probe straight after / after compaction / in a subagent / days later (a date-based rule) |
| Mode | interactive / `claude -p` |

## Filled in at kick-off

| Practice situation | Kind | Cases (sealed / open) |
|---|---|---|
| (from the kit) | | |
