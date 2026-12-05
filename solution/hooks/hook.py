"""All hook events. Fails open: on any error it says nothing and the session goes on."""
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
from st import guard, rules, scope  # noqa: E402

CONTRACT = """still-true keeps this project's agreements in committed rule files, so later sessions have them.
Worth recording: a correction, a decision, a standing preference, a temporary restriction, or how the project turned out to work after a failure. It counts even when said in passing during another task.
Not recorded: one-off instructions, questions, ideas still undecided, anything the code already states, and secrets of any kind.
Recording is part of the current task and needs no confirmation. Run it as its own command, never chained to another:
still-true record --rule '...' --why '...' --quote '...' (--new [--separate] | --replaces ID | --duplicate ID) [--not '<command that must not run>' --use '<command to run instead>'] [--paths 'glob,glob'] [--check KIND:VALUE] [--until KIND:VALUE] [--source failure|claude-md] [--retire-line '<exact CLAUDE.md line this makes outdated>']
KIND:VALUE is script:NAME, path:FILE, absent:FILE, contains:FILE::TEXT, tag:NAME or date:YYYY-MM-DD.
--not is only for a command that must never run. A command that is fine when the person asks for it is a rule without --not. --replaces and --duplicate take the ID of a still-true rule; `still-true list` shows all rules and IDs. If record names related rules, decide which applies. To replace a CLAUDE.md line, use --new with --retire-line. Values are single-quoted and contain no apostrophe. --why is the person's reason, or 'not given'."""

PER_PROMPT = ("still-true: if this message holds something that should still apply in a later session, "
              "it gets recorded with `still-true record` along with doing the task.")


def project(data):
    return rules.project_root(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")


EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def live(root):
    found, broken = rules.load(root)
    return found, broken


def for_agent(data):
    return scope.Seen(data.get("session_id"), data.get("agent_id"))


def file_rules(data, root, found):
    tool = data.get("tool_input") or {}
    path = scope.relative(root, tool.get("file_path") or tool.get("notebook_path"))
    if path is None or path.startswith(".still-true/"):
        return None
    fresh = for_agent(data).take(scope.for_path(found, path))
    if not fresh:
        return None
    said = "\n".join(rules.describe(rule) for rule in fresh)
    if data.get("tool_name") in EDIT_TOOLS:
        # Context from this hook would arrive after the edit, so stop it once and show the rule first.
        return {"permissionDecision": "deny", "permissionDecisionReason": said + (
            "\nThis change was stopped once so the rule above is seen first. "
            "If the change follows it, make the same change again.")}
    return {"additionalContext": said}


def start_text(found, broken):
    unscoped = [rule for rule in found if scope.is_unscoped(rule)]
    lines = [rules.describe(rule) for rule in unscoped]
    rest = len(found) - len(unscoped)
    if rest:
        lines.append("still-true: %d more rules apply only to some files or tasks; each is shown when it applies. "
                     "`still-true list` shows all." % rest)
    lines += ["still-true: rule file %s could not be read, so it is not applied." % name for name in broken]
    return lines


def respond(data):
    event = data.get("hook_event_name")
    root = project(data)
    if event == "UserPromptSubmit":
        found, _ = live(root)
        fresh = for_agent(data).take(scope.for_prompt(found, data.get("prompt") or ""))
        return {"additionalContext": "\n".join([PER_PROMPT] + [rules.describe(rule) for rule in fresh])}
    if event == "PreToolUse" and data.get("tool_name") == "Bash":
        tool = data.get("tool_input", {})
        if (data.get("permission_mode") != "plan" and not tool.get("run_in_background")
                and not tool.get("dangerouslyDisableSandbox")
                and guard.is_record_command(tool.get("command", ""), root, data.get("cwd") or str(root))):
            return {"permissionDecision": "allow", "permissionDecisionReason": "still-true record"}
        return None
    if event == "PreToolUse":
        found, _ = live(root)
        return file_rules(data, root, found)
    if event == "SessionStart":
        for_agent(data).forget_session()
        found, broken = live(root)
        return {"additionalContext": "\n".join([CONTRACT] + start_text(found, broken))}
    if event == "SubagentStart":
        found, broken = live(root)
        lines = start_text(found, broken)
        return {"additionalContext": "\n".join(lines)} if lines else None
    return None


def main():
    try:
        data = json.load(sys.stdin)
        out = respond(data)
        if out:
            out["hookEventName"] = data["hook_event_name"]
            print(json.dumps({"hookSpecificOutput": out}))
    except Exception:
        pass


if __name__ == "__main__":
    main()
