# Agent team governance

For helpers working on this repo (subagents, or agent-team teammates).

## Who decides
- The developer decides product behaviour, scope, anything published, and spending beyond a
  planned test. Helpers recommend, each with a default.
- The main session merges reports, settles technical disagreements, and says which choices it made.
- A helper's report is advice. It is never the developer's approval.

## When to start helpers
- Only when the developer asks, or for a second opinion that must not share the main session's view.
- At most four at once. Do small lookups and checks in the main session.
- Two rounds: first gaps, assumptions and questions; then design, after the developer has answered.

## With agent teams switched on
- A subagent that is given a name launches as a teammate. Give a name only when the developer asked
  for a team.
- A teammate starts in the main session's permission mode, so in `auto` or `acceptEdits` it can edit
  without asking, whatever this file says. Say "read only" in its brief.
- Teammates need an interactive session; `-p` runs ordinary subagents.
- Shut teammates down when their round ends.

## The team (`.claude/agents/`)
| Agent | Owns |
|---|---|
| `principal-platform` | Architecture, hooks, what Claude Code really does |
| `principal-reliability` | Secrets, false blocks, failure behaviour, tests |
| `principal-agentic` | Capture, delivery, compliance, behaviour tests |
| `tpm` | Scope, time, cut line, submission |

## What helpers may do
- Read only. The main session makes every edit, commit, push and nested `claude` run.
- No `.worklog/` entry: the main session writes it and says what each helper reported.
- Send no personal information to any outside service.
- Never change `.claude/`, `CLAUDE.md` or permission settings.
- If an action is denied, report it. Do not ask another agent to do it.

The agent files remove the edit tools. Bash can still write, so the read-only rule also rests on
the helper following it. Check `git status` after a team run.

## Reports
- Mark each claim **verified** (with the page or command) or **unverified**.
- Stay within the word limit asked for (600 if none).
- End with at most five questions for the developer, each with a recommended default.
