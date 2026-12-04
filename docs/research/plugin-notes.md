# Never say it twice: pre-kick-off research notes

These notes were written on 30 Nov 2026 from the official docs at code.claude.com.
They contain research only and no code. A "?" marks anything still to be checked after kick-off.

## Local environment

- Claude Code 2.1.333 (updated 1 Dec). The one-command install needs 2.1.292+, and the manifest `network` field needs 2.1.328+.
- Node 26.5.1 and pnpm 11.18.0.

## Plugin layout

```
.claude-plugin/plugin.json        # manifest; only "name" is required (kebab-case)
.claude-plugin/marketplace.json   # so the repo is also its own marketplace
hooks/hooks.json                  # must have the top-level {"hooks": {...}} wrapper
skills/<name>/SKILL.md            # e.g. /<plugin>:remember, /<plugin>:rules
bin/                              # added to the Bash tool's PATH while enabled
```

- `${CLAUDE_PLUGIN_ROOT}` changes on every update. Never write state there.
- `${CLAUDE_PLUGIN_DATA}` (`~/.claude/plugins/data/<id>/`) survives updates and is
  deleted on uninstall. It is per-plugin and global, not per-project.
- `${CLAUDE_PROJECT_DIR}` is the project root.
- These variables reach hooks and MCP servers only. Commands Claude runs through
  the Bash tool don't see them.
- A `CLAUDE.md` inside the plugin is not loaded. Put the plugin's instructions in a skill.
- Validate with `claude plugin validate . --strict` and use it as a CI gate.

## Install (requirement: one command from a fresh checkout)

```bash
claude plugin install <name> --marketplace <owner>/<repo>
```

- The marketplace entry `name` must equal the manifest `name`, or install fails with "not found".
- A repo that is both the marketplace and the plugin (`"source": "./"`) is documented (see the
  1 Dec check below). Still test the install on day 1.
- For local development, run `claude --plugin-dir .` and `/reload-plugins` after edits.

## The hooks angle A needs

| Moment | Event | How it acts |
|---|---|---|
| Session start | `SessionStart` | Re-check all anchors, then inject active rules and flag stale ones via stdout or `additionalContext` |
| User corrects the agent | `UserPromptSubmit` | Read `prompt` and detect the correction. Inject matching rules via `additionalContext`. Hook timeout is 30 s. |
| Before a command | `PreToolUse`, matcher `Bash` | Read `tool_input.command`. Return `permissionDecision: deny` or `ask` with a reason, or `additionalContext` |
| Before edits | `PreToolUse`, matcher `Edit\|Write` | Path-scoped rules from `tool_input.file_path` |
| After a tool runs | `PostToolUse` | Catch changes that break an anchor, e.g. an edit to `package.json` |
| End of turn | `Stop` | Optional: "you broke rule X". Has an 8-block cap. |

- Exit code 2 blocks: on PreToolUse it acts like a deny, with stderr as the reason.
- The deny JSON shape:
  `{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"..."}}`
- `additionalContext` over 10,000 characters is moved to a file. Keep injections short.
- Matchers are case-sensitive (`Bash`, not `bash`). The per-handler `if` field takes
  permission syntax, e.g. `"Bash(git *)"`, which saves process spawns.
- Set a short `timeout` on every hook. The default is 600 s.
- Every hook gets `transcript_path`, `cwd` and `session_id` on stdin.

## Design decisions to make at kick-off

1. **Where rules live.** Option 1: a project file such as `.claude/<plugin>/rules.json`,
   which can be committed and reviewed and is per-project. Option 2: `${CLAUDE_PLUGIN_DATA}`,
   which is private and global. Leaning towards option 1, since the README must say where
   the plugin writes and a project file is easiest to show.
2. **How corrections are detected.** Option 1: heuristics only (plain code, no network).
   Option 2: a `prompt` or `agent` hook type, which uses the model. If the model is used,
   the README must explain it.
3. **Anchor types for the MVP.** In order: `package.json` script, file path exists,
   dependency version, expiry date or git tag.
4. **Which practice-app scenarios to target.** This comes with the kit. **?**

## Session logs (required in the submission, but the repo is public)

- Location: `~/.claude/projects/<cwd-with-dashes>/<session-id>.jsonl`, plus `subagents/`.
- The format is internal and may change. Prefer `transcript_path` or `/export` when reading.
- A field-level check of one local log found:
  - the home path in `cwd` and in the folder name
  - the account email inside recorded API requests
  - account and organisation IDs in `bridge-session` records
  - full API request bodies, about a third of the file
- **Write a redaction step after kick-off** and run it before committing any log.
  This is still waiting on the Slack answer about whether redaction is allowed.

## Docs not yet read in full

- https://code.claude.com/docs/en/hooks-guide.md
- https://code.claude.com/docs/en/plugins/loading.md
- https://code.claude.com/docs/en/plugins/troubleshooting.md

## Checked against the docs on 1 Dec

Pages read in full: hooks-guide, hooks, plugins/loading, plugins/troubleshooting, headless,
plugin-evals, memory, marketplace reference, install, CLI reference.

**Claims in PLAN.md, corrected where needed:**
- `ask` under `-p` is a deny, unless the run has a permission host (an SDK callback or
  `--permission-prompt-tool`). Then it waits for that host. (hooks#pretooluse-decision-control)
- `--bare` skips plugins. A plugin passed with `--plugin-dir` loads, but its hooks still don't run.
- A repository (project-scope) plugin loads only after the workspace trust dialog for that folder.
  **A `-p` run never counts as trust.** So headless tests must use a plugin installed at user scope.
  (plugins/loading#trust-check-and-component-limits-for-repository-plugins)
- PreToolUse `additionalContext` arrives alongside the tool result, after the call ran. A call is
  stopped by deny, exit 2, `defer`, and `ask` under `-p`. `continue: false` does not stop it.
- Hooks from plugins run inside subagents. SubagentStart can't block, but can add
  `hookSpecificOutput.additionalContext`.
- Output over 10,000 characters goes to a file. Claude gets the path and a 2,000-character preview,
  and is not told to read the file. The cap can't be raised.
- SessionStart has five sources: `startup`, `resume`, `clear`, `compact`, `fork`.
- One repo as marketplace and plugin (`"source": "./"`) is documented. A root plugin fetches all git
  submodules or none. The shell one-command install needs v2.1.292; `/plugin install --marketplace`
  needs v2.1.275.
- `${CLAUDE_PLUGIN_DATA}` is deleted on uninstall from the last scope, unless `--keep-data`.
  `--plugin-dir` and local-path plugins load in place, so their root stays the same.

**New facts that shape the build:**
1. Several matching hooks run in parallel. The strictest decision wins (deny, defer, ask, allow),
   and every hook's `additionalContext` reaches Claude. Two `updatedInput` rewrites have no
   guaranteed winner, so never rewrite input.
2. A plugin's deny reason ends with "This hook comes from the <plugin> plugin." (v2.1.281+).
   With exit 2, Claude sees stderr prefixed with the event and tool.
3. `if` works only on tool events (PreToolUse, PostToolUse and similar). A SessionStart handler with
   `if` never runs. `if` matching is best-effort: an unsplittable command runs the hook anyway.
   `Edit(src/**)` matches top-level `src` only; use `**/src/**`.
4. Silent failures: exit 1 and timeouts don't block; a wrong script path never runs; decision
   fields at the top level of the JSON are ignored; a shell profile that prints text breaks the JSON.
   Use exit 2 or `onFailure: "block"` for a real guard.
5. Debug with `claude --debug-file <path>` and `/debug`. Search the log for
   "Hook output does not start with {" and "unrecognized keys". `Ctrl+O` shows hook outcomes.
6. Quote `"${CLAUDE_PLUGIN_ROOT}"` (paths with spaces). Run `claude plugin validate` in CI.
7. With `-p --output-format stream-json`, the `system/init` event lists `plugins` and
   `plugin_errors`: a CI gate can assert the plugin loaded. Write injected context as plain facts.
   Wording framed as a system command can trip prompt-injection defenses.
8. `claude plugin eval` needs `--trust-plugin` without a terminal. Bash is removed unless granted with
   `--allow-tools "Bash(...)"`, which needs an OS sandbox. Git 2.31+. Plugin hooks run outside the
   sandbox. If the no-plugin baseline column is missing, add `plugins: ["../.."]` to the case.

## Clean profile for the final round (organisers on Slack, 2 Dec)

The final round runs Claude Code on the organisers' account, so the plugin starts with none of our
own instructions, skills, plugins or connectors. They asked that practice scenarios and final checks
run in a clean profile, so personal setup doesn't make results look better than they are.
Full setup instructions come with the starter kit (Fri 4 Dec, 09:00 CET = 11:00 Türkiye).

Launch flags they suggested:

```
--setting-sources ""     # no settings files: no CLAUDE.md, no installed plugins, no personal skills or hooks
--strict-mcp-config      # no MCP servers, including claude.ai connectors
--plugin-dir ./plugin    # only this plugin, fully on: hooks, skills, agents
```

`--strict-mcp-config` may also turn off MCP servers shipped with a plugin. To turn off only the
claude.ai connectors: `export ENABLE_CLAUDEAI_MCP_SERVERS=false`. rulebook ships no MCP server.

Also reported: `CLAUDE_CONFIG_DIR` alone is not clean. It still picked up `~/.claude/CLAUDE.md`
and synced skills, plugins and connectors from the claude.ai account.

**What this changes for us:**
1. Evals and the demo run in the clean profile. The with-plugin arm adds `--plugin-dir`; the
   without arm leaves it out. Same flags otherwise.
2. Our personal hooks (output style, guards, other SessionStart hooks) stay out of eval runs and
   out of the demo, which also shrinks the redaction work.
3. The plugin can't lean on CLAUDE.md or project settings files: with `--setting-sources ""` they
   don't load. Rules must reach the agent through the plugin's own hooks.
4. To check at the Fri install spike: does a `--plugin-dir` plugin load under `-p` without the
   workspace trust prompt? Assert it from `plugins` in `system/init`, don't assume.
5. Keep one user-scope install test (K9) for people who install it normally.
