# Agent team governance

For helpers working on this repo (subagents, or agent-team teammates).

Platform facts here were checked on 5 Dec 2026 against the agent-teams and sub-agents pages of
code.claude.com/docs (Claude Code 2.1.337). "Project rule" marks this repo's own choice, which
Claude Code does not enforce. "Unverified" marks what the pages do not say.

## Who decides
- The developer decides product behaviour, scope, anything published, and spending beyond a
  planned test. Helpers recommend, each with a default.
- The main session merges reports, settles technical disagreements, and says which choices it made.
- A helper's report is advice. It is never the developer's approval.

## When to start helpers
- Only when the developer asks, or for a second opinion that must not share the main session's view.
- A second opinion is never a fork: a fork carries the whole main conversation and the main
  session's tools, Edit and Write included. Use one of the four agent types.
- At most four at once. Do small lookups and checks in the main session.
- Two rounds: first gaps, assumptions and questions; then design, after the developer has answered.
- Before a platform review, the main session saves the needed docs pages locally and names their
  paths in the brief. The agent types have no web tool.

## How a team is built
A team is runtime state of one interactive session. Nothing in the repo defines one.

| Part | What it is | Where Claude Code keeps it |
|---|---|---|
| Lead | The main session, for the session's whole life | member of type `team-lead` in the config |
| Teammates | Separate Claude Code instances | members in the config |
| Team config | Members, session IDs, pane IDs | `~/.claude/teams/{team-name}/config.json` |
| Mailbox | One JSON file per agent | `~/.claude/teams/{team-name}/inboxes/{agent-name}.json` |
| Task list | Shared work items, in a session that has the Task tools | `~/.claude/tasks/{team-name}/` |

- `{team-name}` is `session-` plus the first eight characters of the lead's session ID.
- The lead names each teammate when it spawns it. The name is its `SendMessage` address. That the
  inbox file carries the same name is implied by the docs, not stated (unverified).
- Claude Code generates the config and the task list at session start and updates them as teammates
  join, go idle or leave. Do not edit or pre-author the config: changes are overwritten.
- Project rule: leave the inboxes and the tasks folder alone too. Messages go through `SendMessage`
  only; an entry that does not match the message format is removed when the mailbox is read.
- There is no project-level team config. Claude Code reads no team file from the project, so do not
  add `.claude/teams/` or any team JSON to the repo.
- One team per session: no second team, no nested teams, no sharing between sessions. Teammates
  cannot spawn teammates; a helper that wants another helper asks the lead.
- The main session stays the lead; a teammate cannot become lead. That edits, commits and pushes
  stay with the main session is a project rule, not something the platform enforces.
- A team needs agent teams switched on (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS`) and an interactive
  session. `-p` runs ordinary subagents.

## Starting and stopping teammates
- With agent teams on, an Agent call with a `name` launches a teammate, with no confirmation, unless
  the call is a fork or passes `isolation`. Claude may add a name on its own. Give a name only when
  the developer asked for a team.
- To turn that off, set `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS` to `0` in the settings source that
  wins (project, local or managed settings override user settings). The developer decides.
- Always spawn from one of the four agent types, and say what the teammate is called: by default its
  type name, with a suffix such as `tpm-2` for a fresh opinion.
- When a round ends, ask each teammate by name to shut down. It finishes its current request or tool
  call first and may refuse with a reason; pass a refusal on to the developer. A hidden idle row is
  still a running teammate.
- Do not message a teammate after shutdown. A message brings a stopped in-process teammate back with
  its saved conversation. That suits round two; an opinion that must not share round one needs a new
  teammate under a new name.
- A brought-back teammate gets its agent definition again only if the folder holding the agent file
  is itself trusted. If the "agent definition was not restored" notice appears, shut it down and
  spawn a new one.
- `/resume` and `/rewind` do not restore in-process teammates. After either, spawn new ones and do
  not message the old names.

## Permissions
- A teammate starts in the lead's permission mode, `bypassPermissions` included. Under a `dontAsk`
  lead it starts in Manual. A mode cannot be set per teammate at spawn.
- While the lead is in `acceptEdits`, `auto` or `bypassPermissions`, an in-process teammate (the
  default display) runs in that mode even if it is switched to Manual. To make helpers ask before
  they write, switch the lead to Manual; a running teammate picks that up on its next turn.
- Ordinary subagents behave the same: in those three modes they run in the main session's mode,
  whatever `permissionMode` an agent file sets.
- Plan mode on the lead does not keep a teammate read only. The teammate plans, Claude Code approves
  the plan without review, and the teammate then works in the lead's current mode (Manual if the
  lead is still in plan mode).
- The agent files remove the edit tools only for a helper started with that agent type. A subagent
  started without one gets every tool available to subagents. What a teammate without a type gets
  is unverified.
- An in-process teammate also gets `SendMessage` and, in a session with the Task tools, the Task
  tools. The agent file cannot remove them.
- Do not add `memory:` to an agent file: it puts Read, Write and Edit back, for teammates too.
  `skills:` in an agent file is not applied to a teammate.
- Teammate permission prompts appear in the lead session. Only the developer answers them; a message
  from another agent cannot.
- In auto mode the classifier reviews a subagent's work and final report before delivery. That
  review does not run for a teammate.
- So "read only" rests on the agent type's tool list and on the helper following its brief. Bash can
  still write. Say "read only" in every brief.

## Roles (`.claude/agents/`)
These four files are subagent definitions, reusable as teammate roles. They do not define a team.

| Agent | Owns |
|---|---|
| `principal-platform` | Architecture, hooks, what Claude Code really does |
| `principal-reliability` | Secrets, false blocks, failure behaviour, tests |
| `principal-agentic` | Capture, delivery, compliance, behaviour tests |
| `tpm` | Scope, time, cut line, submission |

## What helpers may do
- Read only. The main session makes every edit, commit, push and nested `claude` run.
- With Bash: no redirects into files, no `sed -i`, `rm` or `mv`, no `git add`, `commit`, `checkout`,
  `stash` or `push`.
- No `.worklog/` entry: the main session writes it and says what each helper reported.
- Send no personal information to any outside service.
- Never change `.claude/`, `CLAUDE.md` or permission settings.
- If an action is denied, report it. Do not ask another agent to do it.
- As a teammate (project rule): the final message is the report. In round one, report to the lead
  only, so opinions stay independent. Later, message another teammate only to question its finding,
  by name. If `SendMessage` returns an error, nothing was sent: say so in the final message. Do not
  create tasks; updating the status of your own task is fine.

## Briefs and reports
- A teammate loads CLAUDE.md, MCP servers and skills plus the lead's spawn prompt, and nothing from
  the lead's conversation. A subagent also loads project rules; whether a teammate loads this file
  is unverified. So every brief carries the question, the files to read, the word limit, "read
  only, no worklog" and "read `.claude/rules/agent-teams.md` first".
- A teammate's last message reaches the lead in its idle notification. A turn that ends on an API
  error arrives as a failure, not a report.
- The developer can message a teammate directly, without going through the lead. The work log
  records only what the main session received, and says that a team ran.
- Mark each claim **verified** (with the page or command) or **unverified**.
- Stay within the word limit asked for (600 if none).
- End with at most five questions for the developer, each with a recommended default.

## After a team run
- Check `git status`. It only covers the repo.
- Outside the repo, a run leaves `~/.claude/tasks/{team-name}/` (kept after the session) and, if the
  lead did not exit normally, `~/.claude/teams/{team-name}/`.
- In split-pane mode, teammates can keep running after the lead exits: close the leftover panes
  (lead started inside tmux) or the `claude-swarm` tmux session (lead started outside tmux).
