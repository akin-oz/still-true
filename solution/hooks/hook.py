"""All hook events. Fails open: on any error it says nothing and the session goes on."""
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
from st import block, guard, rules, scope, state  # noqa: E402

CONTRACT = """still-true keeps this project's agreements in committed rule files, so later sessions have them.
Worth recording: a correction, a decision, a standing preference, a temporary restriction, or how the project turned out to work after a failure. It counts even when said in passing during another task.
Not recorded: one-off instructions, questions, ideas still undecided, anything the code already states, and secrets of any kind.
Recording is part of the current task and needs no confirmation. Run it as its own command, never chained to another:
still-true record --rule '...' --why '...' --quote '...' (--new [--separate] | --replaces ID | --duplicate ID) [--not '<command that must not run>' --use '<command to run instead>'] [--runs '<command the rule is about>'] [--paths 'glob,glob'] [--check KIND:VALUE] [--until KIND:VALUE] [--source failure|claude-md] [--retire-line '<exact CLAUDE.md line this makes outdated>']
KIND:VALUE is script:NAME, path:FILE, absent:FILE, contains:FILE::TEXT, tag:NAME or date:YYYY-MM-DD.
--not is only for a command that must never run. A command that is fine when the person asks for it is a rule without --not. --replaces and --duplicate take the ID of a still-true rule; `still-true list` shows all rules and IDs. If record names related rules, decide which applies. To replace a CLAUDE.md line, use --new with --retire-line. Values are single-quoted and contain no apostrophe. --why is the person's reason, or 'not given'.
After a failure: --source failure, --why says what failed and the error it gave, --quote is the error line, and --runs names the command it is about."""

PER_PROMPT = ("still-true: if this message holds something that should still apply in a later session, "
              "it gets recorded with `still-true record` along with doing the task.")


def project(data):
    return rules.project_root(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")


EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def live(root):
    """Rules that apply now, unreadable file names, and notices for rules that stopped applying."""
    found, broken = rules.load(root)
    applying, notices = state.split(found, root)
    return applying, broken, notices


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


def start_text(found, broken, notices=()):
    unscoped = [rule for rule in found if scope.is_unscoped(rule)]
    lines = [rules.describe(rule) for rule in unscoped]
    rest = len(found) - len(unscoped)
    if rest:
        lines.append("still-true: %d more rules apply only to some files or tasks; each is shown when it applies. "
                     "`still-true list` shows all." % rest)
    lines += ["still-true: rule file %s could not be read, so it is not applied." % name for name in broken]
    return lines + list(notices)


def denied(command, found):
    for rule in found:
        if rule.get("mode") == "block" and block.matches((rule.get("scope") or {}).get("commands") or [], command):
            said = rules.describe(rule)
            if rule.get("use"):
                said += " Use instead: %s" % rule["use"]
            return {"permissionDecision": "deny", "permissionDecisionReason": said + (
                "\nThis command is blocked by an agreed project rule. If the person now wants it, they can run it "
                "themselves, or the rule can be replaced with `still-true record --replaces %s`." % rule["id"])}
    return None


def before_running(data, command, found):
    """A rule about a command is shown once, just before that command first runs."""
    about = [rule for rule in found if block.matches((rule.get("scope") or {}).get("runs") or [], command)]
    fresh = for_agent(data).take(about)
    if not fresh:
        return None
    return {"permissionDecision": "deny", "permissionDecisionReason": "\n".join(rules.describe(r) for r in fresh) + (
        "\nThis command was stopped once so the rule above is seen first. If it still fits, run it again.")}


LEARN = ("still-true: a command failed earlier and now one worked. If this showed how the project really works "
         "(a needed setup step, the right command, an order of steps) and it should hold in later sessions, record "
         "it with `still-true record ... --source failure`. Skip it for a typo or a one-off.")


def learned(data):
    """Failure, then success with the same program: ask once to record what was learned."""
    if data.get("tool_name") != "Bash" or data.get("is_interrupt"):
        return None
    names = block.programs((data.get("tool_input") or {}).get("command", ""))
    seen = for_agent(data)
    if data.get("hook_event_name") == "PostToolUseFailure":
        if names:
            seen.add("failed:" + names[-1])
        return None
    for name in names:
        if "failed:" + name in seen.ids():
            seen.discard("failed:" + name)
            return {"additionalContext": LEARN}
    return None


def respond(data):
    event = data.get("hook_event_name")
    root = project(data)
    if event == "UserPromptSubmit":
        found, _, _ = live(root)
        fresh = for_agent(data).take(scope.for_prompt(found, data.get("prompt") or ""))
        return {"additionalContext": "\n".join([PER_PROMPT] + [rules.describe(rule) for rule in fresh])}
    if event == "PreToolUse" and data.get("tool_name") == "Bash":
        tool = data.get("tool_input", {})
        if (data.get("permission_mode") != "plan" and not tool.get("run_in_background")
                and not tool.get("dangerouslyDisableSandbox")
                and guard.is_record_command(tool.get("command", ""), root, data.get("cwd") or str(root))):
            return {"permissionDecision": "allow", "permissionDecisionReason": "still-true record"}
        found, _, _ = live(root)
        return denied(tool.get("command", ""), found) or before_running(data, tool.get("command", ""), found)
    if event == "PreToolUse":
        found, _, _ = live(root)
        return file_rules(data, root, found)
    if event == "SessionStart":
        for_agent(data).forget_session()
        found, broken, notices = live(root)
        return {"additionalContext": "\n".join([CONTRACT] + start_text(found, broken, notices))}
    if event in ("PostToolUse", "PostToolUseFailure"):
        return learned(data)
    if event == "SubagentStart":
        found, broken, _ = live(root)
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
