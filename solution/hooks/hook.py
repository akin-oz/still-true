"""All hook events. Fails open: on any error it says nothing and the session goes on."""
import json
import os
import pathlib
import sys

MINIMUM = (3, 9)
TOO_OLD = ("still-true is installed but not running in this session: it needs python3 %d.%d or later, and the "
           "python3 on the PATH is older. No project rules are recorded, shown or enforced, and the `still-true` "
           "command may not work. Say this to the person once, then work as usual." % MINIMUM)


def step_aside():
    """On an older Python: one notice at session start, silence for every other event. Never an error."""
    try:
        if json.load(sys.stdin).get("hook_event_name") == "SessionStart":
            print(json.dumps({
                "systemMessage": "still-true is not running: it needs python3 %d.%d or later on the PATH." % MINIMUM,
                "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": TOO_OLD}}))
    except Exception:
        pass
    sys.exit(0)


# Before the plugin's own modules are loaded: they are written for 3.9 and later.
if tuple(sys.version_info[:2]) < MINIMUM:
    step_aside()

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "lib"))
from st import block, guard, notes, rules, scope, state  # noqa: E402

CONTRACT = """still-true keeps this project's agreements in committed rule files, so later sessions have them.
Worth recording: a correction, a decision, a standing preference, a temporary restriction, or how the project turned out to work after a failure. It counts even when said in passing during another task.
Not recorded: one-off instructions, questions, ideas still undecided, anything the code already states, and secrets of any kind.
Recording is part of the current task and needs no confirmation. Run it as its own command, never chained to another:
still-true record --rule '...' --why '...' --quote '...' (--new [--separate] | --replaces ID | --duplicate ID) [--not '<command that must not run>' --use '<command to run instead>'] [--runs '<command the rule is about>'] [--paths 'glob,glob'] [--check KIND:VALUE] [--until KIND:VALUE] [--source failure|claude-md] [--retire-line '<exact CLAUDE.md line this makes outdated>']
KIND:VALUE is script:NAME, path:FILE, absent:FILE, contains:FILE::TEXT, tag:NAME or date:YYYY-MM-DD.
--not is only for a command that must never run. A command that is fine when the person asks for it is a rule without --not. --replaces and --duplicate take the ID of a still-true rule; `still-true list` shows all rules and IDs. If record names related rules, decide which applies. To replace a CLAUDE.md line, use --new with --retire-line. When the person drops a rule: `still-true retire ID --why '...'`. Values are single-quoted and contain no apostrophe. --why is the person's reason, or 'not given'.
After a failure: --source failure, --why says what failed and the error it gave, --quote is the error line, and --runs names the command it is about."""

PER_PROMPT = ("still-true: if this message holds something that should still apply in a later session, "
              "it gets recorded with `still-true record` along with doing the task.")


def project(data):
    return rules.project_root(os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or ".")


TAMPER = {"permissionDecision": "deny", "permissionDecisionReason": (
    "still-true: rule files change only through `still-true record` (with --replaces ID to change a rule) or "
    "`still-true retire ID --why '...'` when the person drops a rule. The person can also edit them by hand.")}
START_BUDGET = 4000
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
    if path is None:
        return None
    if path.startswith(".still-true/"):
        return TAMPER if data.get("tool_name") in EDIT_TOOLS else None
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


def shell_file_rules(data, root, command, found):
    """A rule for files also reaches a shell command that names one of them: a command that could
    change the file is stopped once with the rule, a command that only reads gets it as context."""
    scoped = [rule for rule in found if (rule.get("scope") or {}).get("paths")]
    if not scoped:
        return None
    start, hit, changing = data.get("cwd") or str(root), [], set()
    for named, could_change in block.files_named(command):
        full = os.path.normpath(os.path.join(start, named))
        path = scope.relative(root, full)
        if path is None or path.startswith(".still-true"):
            continue
        rules_here = scope.for_path(scoped, path)
        if not rules_here and os.path.isdir(full):
            rules_here = scope.for_path(scoped, path + "/_")
        for rule in rules_here:
            if rule not in hit:
                hit.append(rule)
            if could_change:
                changing.add(rule["id"])
    fresh = for_agent(data).take(hit)
    if not fresh:
        return None
    said = "\n".join(rules.describe(rule) for rule in fresh)
    if any(rule["id"] in changing for rule in fresh):
        return {"permissionDecision": "deny", "permissionDecisionReason": said + (
            "\nThis command was stopped once so the rule above is seen first. "
            "If the command follows it, run it again.")}
    return {"additionalContext": said}


def start_text(found, broken, notices=()):
    unscoped = [rule for rule in found if scope.is_unscoped(rule)]
    lines, used = [], 0
    for rule in unscoped:
        said = rules.describe(rule)
        if used + len(said) > START_BUDGET:
            lines.append("still-true: %d more rules for everywhere did not fit here; `still-true list` shows them."
                         % (len(unscoped) - len(lines)))
            break
        lines.append(said)
        used += len(said) + 1
    # A block is named here too, so that Claude knows it even when a command is written in a form the
    # matcher cannot read. One short line each.
    blocks = [rule for rule in found if rule.get("mode") == "block" and (rule.get("scope") or {}).get("commands")]
    for at, rule in enumerate(blocks):
        said = "still-true rule %s blocks %s: %s." % (
            rule["id"], ", ".join("`%s`" % " ".join(c) for c in rule["scope"]["commands"]),
            str(rule.get("text") or "").rstrip("."))
        if rule.get("use"):
            said += " Use instead: %s." % rule["use"]
        if used + len(said) > START_BUDGET:
            lines.append("still-true: %d more commands are blocked; `still-true list` shows them."
                         % (len(blocks) - at))
            break
        lines.append(said)
        used += len(said) + 1
    rest = len(found) - len(unscoped) - len(blocks)
    if rest:
        lines.append("still-true: %d more rules apply only to some files or tasks; each is shown when it applies. "
                     "`still-true list` shows all." % rest)
    lines += ["still-true: rule file %s could not be read, so it is not applied." % name for name in broken]
    notices = list(notices)
    if len(notices) > 10:
        notices = notices[:10] + ["still-true: %d more rules stopped applying; `still-true list` shows all rules."
                                  % (len(notices) - 10)]
    return lines + notices


def denied(command, found):
    for rule in found:
        if rule.get("mode") == "block" and block.matches((rule.get("scope") or {}).get("commands") or [], command,
                                                         rule.get("use") or ""):
            if rule.get("file"):
                # A `never run` line of CLAUDE.md, read just now. No rule file stands behind it.
                said = "%s line %d says: %s" % (rule["file"], rule["line"], rule["text"])
                if rule.get("use"):
                    said += "\nUse instead: %s" % rule["use"]
                return {"permissionDecision": "deny", "permissionDecisionReason": said + (
                    "\nThis command is blocked because of that line. Only the person can change it: they can run "
                    "the command themselves, or change the line. Do not edit the line to get the command through.")}
            said = rules.describe(rule)
            if rule.get("use"):
                said += " Use instead: %s" % rule["use"]
            return {"permissionDecision": "deny", "permissionDecisionReason": said + (
                "\nThis command is blocked by an agreed project rule. Only the person can lift it: they can run "
                "the command themselves, or say in their own message that it is allowed again. When their message "
                "names the command or the rule ID, `still-true retire %s --why '...'` goes through; otherwise they "
                "are asked first." % rule["id"])}
    return None


def lifts_a_block(data, root, command):
    """The block rule this retire or replace would drop without the person having named it, or None.
    A replacement that still blocks every command the old rule blocked is not a lift."""
    named = scope.named_by_person(data.get("session_id")).ids()
    target = guard.changes_rule(command)
    if target:
        rule_id, still_blocked = target
        found, _ = rules.load(root)
        rule = next((r for r in found if r["id"] == rule_id and r.get("mode") == "block"), None)
        blocked = ((rule or {}).get("scope") or {}).get("commands") or []
        if rule and not (blocked and all(one in still_blocked for one in blocked)) and rule_id not in named:
            return rule
    line = guard.retires_line(command)
    if line:
        # `--retire-line` rewrites a CLAUDE.md line; a `never run` line there is a block too.
        text, still_blocked = line
        for rule in notes.parse(notes.read(root, "CLAUDE.md") or "", "CLAUDE.md"):
            if (rule["text"] == text.strip() and rule["scope"]["commands"][0] not in still_blocked
                    and rule["id"] not in named):
                return rule
    return None


def ask_about_lines(data, lines):
    """Ask the person before `never run` lines are removed or weakened, unless their message named them."""
    named = scope.named_by_person(data.get("session_id")).ids()
    held = [rule for rule in lines if rule["id"] not in named]
    if not held:
        return None
    rule = held[0]
    return {"permissionDecision": "ask", "permissionDecisionReason": (
        "still-true: this would remove or weaken a line of %s that blocks a command (line %d: %s). That goes "
        "through by itself only when the person's own message in this turn names the command `%s`. Otherwise "
        "the person decides." % (rule["file"], rule["line"], rule["text"], " ".join(rule["scope"]["commands"][0])))}


def notes_edit(data, root):
    """An Edit, Write or MultiEdit of the project's CLAUDE.md that would take a `never run` line away."""
    tool = data.get("tool_input") or {}
    path = scope.relative(root, tool.get("file_path"))
    if path not in notes.FILES or data.get("tool_name") not in ("Edit", "Write", "MultiEdit"):
        return None
    text = notes.read(root, path)
    before = notes.parse(text, path) if text else []
    if not before:
        return None
    after = notes.after_edit(text, data.get("tool_name"), tool)
    if after is None:
        return None
    return ask_about_lines(data, notes.lifted(before, notes.parse(after, path)))


def notes_shell_change(data, root, command, lines):
    """A shell command that could change a CLAUDE.md with `never run` lines: what it leaves cannot be
    told beforehand, so every such line of that file counts as at risk."""
    if not lines:
        return None
    start, touched = data.get("cwd") or str(root), set()
    for named, could_change in block.files_named(command):
        path = scope.relative(root, os.path.normpath(os.path.join(start, named))) if could_change else None
        if path in notes.FILES:
            touched.add(path)
        elif path == ".claude":
            touched.add(".claude/CLAUDE.md")
    return ask_about_lines(data, [rule for rule in lines if rule["file"] in touched])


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
    # Only the first word as typed is kept between calls, so no argument can end up in the stored name.
    names = block.typed_programs((data.get("tool_input") or {}).get("command", ""))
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
        # Which blocks the person names in this message; the next message starts again from nothing.
        named = []
        try:
            named = scope.blocks_named(rules.load(root)[0] + notes.never_run(root), data.get("prompt") or "")
        finally:
            # Also when reading the rules failed: an earlier message must not go on counting.
            scope.named_by_person(data.get("session_id")).replace(named)
        fresh = for_agent(data).take(scope.for_prompt(found, data.get("prompt") or ""))
        return {"additionalContext": "\n".join([PER_PROMPT] + [rules.describe(rule) for rule in fresh])}
    if event == "PreToolUse" and data.get("tool_name") == "Bash":
        tool = data.get("tool_input", {})
        if (data.get("permission_mode") != "plan" and not tool.get("run_in_background")
                and not tool.get("dangerouslyDisableSandbox")
                and guard.is_record_command(tool.get("command", ""), root, data.get("cwd") or str(root))):
            held = lifts_a_block(data, root, tool.get("command", ""))
            if held:
                return {"permissionDecision": "ask", "permissionDecisionReason": (
                    "still-true: this would lift a block the person set (rule %s: %s). The plugin approves that by "
                    "itself only when the person's own message in this turn names the blocked command or the rule "
                    "ID. Otherwise the person decides." % (held["id"], str(held.get("text") or "").rstrip(".")))}
            return {"permissionDecision": "allow", "permissionDecisionReason": "still-true record"}
        if block.touches_rules(tool.get("command", "")):
            return TAMPER
        found, _, _ = live(root)
        command, lines = tool.get("command", ""), notes.never_run(root)
        return (denied(command, found + lines) or notes_shell_change(data, root, command, lines)
                or before_running(data, command, found) or shell_file_rules(data, root, command, found))
    if event == "PreToolUse":
        found, _, _ = live(root)
        return notes_edit(data, root) or file_rules(data, root, found)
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
