"""Stub hooks for the capture test. Standard library only, Python 3.9+."""
import json
import os
import pathlib
import re
import sys

VALUE = r"'[^'\x00-\x1f\x7f]*'"
RULE_ID = r"[a-z0-9][a-z0-9-]*"
FLAGS = (r"(?: --(?:rule|why|quote|paths|command|until|retire-line) " + VALUE
         + r"| --(?:replaces|duplicate) (?:'" + RULE_ID + r"'|" + RULE_ID + r")| --new)+")
ALLOWED = re.compile(r"still-true record" + FLAGS)

CONTRACT = """still-true keeps this project's agreements in committed rule files, so later sessions have them.
Worth recording: a correction, a decision, a standing preference, a temporary restriction, or how the project turned out to work after a failure. It counts even when said in passing during another task.
Not recorded: one-off instructions, questions, ideas still undecided, anything the code already states, and secrets of any kind.
Recording is part of the current task and needs no confirmation:
still-true record --rule '...' --why '...' --quote '...' (--new | --replaces ID | --duplicate ID) [--paths '...'] [--command '...'] [--until '...'] [--retire-line '<exact CLAUDE.md line this makes outdated>']
Values are single-quoted and contain no apostrophe. --why is the person's reason, or 'not given'."""

PER_PROMPT = ("still-true: if this message holds something that should still apply in a later session, "
              "it gets recorded with `still-true record` along with doing the task.")

NUDGE = ("still-true: no rule was recorded. If the person said something that should apply in later "
         "sessions, record it now. If not, no action or comment is needed.")


def rules(root):
    out = []
    for path in sorted(root.glob(".still-true/rules/*.json")):
        try:
            data = json.loads(path.read_text())
            out.append("still-true rule %s: %s. Reason: %s." % (data["id"], data["text"], data["why"]))
        except (ValueError, KeyError):
            pass
    return out


def emit(event, **fields):
    fields["hookEventName"] = event
    print(json.dumps({"hookSpecificOutput": fields}))


def main():
    data = json.load(sys.stdin)
    event = data.get("hook_event_name")
    root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")
    if event == "SessionStart":
        emit(event, additionalContext="\n".join([CONTRACT] + rules(root)))
    elif event == "UserPromptSubmit":
        emit(event, additionalContext=PER_PROMPT)
    elif event == "PreToolUse":
        tool = data.get("tool_input", {})
        if (data.get("permission_mode") != "plan" and not tool.get("run_in_background")
                and not tool.get("dangerouslyDisableSandbox")
                and ALLOWED.fullmatch(tool.get("command", ""))):
            emit(event, permissionDecision="allow", permissionDecisionReason="still-true record")
    elif event == "Stop":
        if (os.environ.get("STILL_TRUE_NUDGE") == "1" and not data.get("stop_hook_active")
                and not (root / ".still-true" / "recorded").exists()):
            emit(event, additionalContext=NUDGE)


if __name__ == "__main__":
    main()
