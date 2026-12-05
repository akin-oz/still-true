"""All hook events. Fails open: on any error it says nothing and the session goes on."""
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
from st import guard, rules  # noqa: E402

CONTRACT = """still-true keeps this project's agreements in committed rule files, so later sessions have them.
Worth recording: a correction, a decision, a standing preference, a temporary restriction, or how the project turned out to work after a failure. It counts even when said in passing during another task.
Not recorded: one-off instructions, questions, ideas still undecided, anything the code already states, and secrets of any kind.
Recording is part of the current task and needs no confirmation. Run it as its own command, never chained to another:
still-true record --rule '...' --why '...' --quote '...' (--new | --replaces ID | --duplicate ID) [--not '<command that must not run>' --use '<command to run instead>'] [--paths 'glob,glob'] [--check KIND:VALUE] [--until KIND:VALUE] [--source failure|claude-md] [--retire-line '<exact CLAUDE.md line this makes outdated>']
KIND:VALUE is script:NAME, path:FILE, absent:FILE, contains:FILE::TEXT, tag:NAME or date:YYYY-MM-DD.
--not is only for a command that must never run. A command that is fine when the person asks for it is a rule without --not. --replaces and --duplicate take the ID of a still-true rule. To replace a CLAUDE.md line, use --new with --retire-line. Values are single-quoted and contain no apostrophe. --why is the person's reason, or 'not given'."""

PER_PROMPT = ("still-true: if this message holds something that should still apply in a later session, "
              "it gets recorded with `still-true record` along with doing the task.")


def project(data):
    return rules.project_root(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")


def respond(data):
    event = data.get("hook_event_name")
    if event == "UserPromptSubmit":
        return {"additionalContext": PER_PROMPT}
    if event == "PreToolUse" and data.get("tool_name") == "Bash":
        tool = data.get("tool_input", {})
        if (data.get("permission_mode") != "plan" and not tool.get("run_in_background")
                and not tool.get("dangerouslyDisableSandbox")
                and guard.is_record_command(tool.get("command", ""), project(data),
                                            data.get("cwd") or str(project(data)))):
            return {"permissionDecision": "allow", "permissionDecisionReason": "still-true record"}
    if event == "SessionStart":
        root = project(data)
        found, broken = rules.load(root)
        lines = [CONTRACT] + [rules.describe(rule) for rule in found]
        lines += ["still-true: rule file %s could not be read, so it is not applied." % name for name in broken]
        return {"additionalContext": "\n".join(lines)}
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
