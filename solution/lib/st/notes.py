"""`never run` lines in the project's CLAUDE.md, read as blocks. Nothing here is written to disk.

Deliberately narrow, because a false block costs more than a missed one. The decision table in
docs/DESIGN.md (Block 3, N4) has a row for every form. A line blocks only when all of this holds:
1. After a list marker it starts with "never run", "do not run" or "don't run".
2. The command in backticks follows directly, or after "the", "the command" or "the script". Several
   commands may be listed with commas, "or", "and". None of them is a flag alone.
3. What follows the commands is nothing, a reason, or "use `Y`". A reason starts with punctuation
   (`, . ; : ! (` or a dash) or with "because", "since it", "as it". Any other word right after the
   command is a qualifier ("in watch mode", "on prod") and the line does not block. A few words add
   no condition and are skipped first: "script", "command", "directly", "here", "in this repo",
   "in this project", "at all", "again", "yourself", "please".
4. No condition word ("without", "unless", "when", "ask", ...) stands anywhere after the first command.
Everything else is left to Claude's own reading, and so is everything inside a code fence."""
import pathlib
import re

FILES = ("CLAUDE.md", ".claude/CLAUDE.md")
MARKER = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)?")
PHRASE = re.compile(r"(?:never run|do not run|don[’']t run)\b", re.I)
SPAN = re.compile(r"`([^`]+)`")
CONDITION = re.compile(r"\b(?:without|unless|until|if|when|before|after|except|ask(?:s|ed|ing)?)\b", re.I)
# The first command: right after the phrase, or after "the", "the command", "the script".
FIRST = re.compile(r"\s+(?:the\s+(?:(?:command|script)\s+)?)?`([^`]+)`", re.I)
# One more command of a list: ", `Y`", " or `Y`", ", and `Y`".
NEXT = re.compile(r"\s*(?:,\s*(?:(?:or|and)\s+)?|\s(?:or|and|nor)\s+)`([^`]+)`", re.I)
# Words after the command that add no condition.
NO_CONDITION = re.compile(r"\s+(?:scripts?|commands?|directly|here|in\s+this\s+(?:repo|project)|at\s+all|again|"
                          r"yourself|please)\b", re.I)
# How a reason starts. A hyphen needs a space after it, so that `--watch` is not read as one.
REASON = re.compile(r"[,.;:!(\u2013\u2014]|-\s|(?:because|since\s+it|as\s+it)\b", re.I)
USE = re.compile(r"\b(use|run)\s+`([^`]+)`", re.I)
NEGATED = re.compile(r"(?:never|not|n[\u2019']t)\s*\Z", re.I)
INSTEAD = re.compile(r"\binstead\b", re.I)
FENCE = re.compile(r"\s*(?:```|~~~)")
# A line this plugin wrote for one of its own rules: that rule already covers it.
OWN = "(still-true rule "


def parse(text, name):
    """The `never run` lines of one file as rules of the shape the block check reads."""
    found, fenced = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced or OWN in line:
            continue
        rest = line[MARKER.match(line).end():]
        phrase = PHRASE.match(rest)
        span = FIRST.match(rest, phrase.end()) if phrase else None
        if not span:
            continue
        commands, first_end, end = [span.group(1).split()], span.end(), span.end()
        while True:
            more = NEXT.match(rest, end)
            if not more:
                break
            commands, end = commands + [more.group(1).split()], more.end()
        if any(not command or command[0].startswith("-") for command in commands):
            continue
        if CONDITION.search(SPAN.sub(" ", rest[first_end:])):
            continue
        while True:
            skipped = NO_CONDITION.match(rest, end)
            if not skipped:
                break
            end = skipped.end()
        after = rest[end:].strip()
        if after and not REASON.match(after) and not _instead(after, at_start=True):
            continue
        found.append({
            "id": "claude-md:%s:%d" % (name, number), "text": line.strip(), "source": "claude-md", "mode": "block",
            "file": name, "line": number, "use": _instead(after),
            "scope": {"commands": commands, "paths": [], "words": [], "runs": []},
            "check": [], "until": []})
    return found


def _instead(after, at_start=False):
    """The command a line says to run instead: "use `Y`", or "run `Y`" when the line also says "instead".
    "Never run `Y`" later on the same line is not one. With `at_start`, only when the text begins with it."""
    for use in USE.finditer(after):
        if at_start and use.start():
            return ""
        if NEGATED.search(after[:use.start()]):
            continue
        if use.group(1).lower() == "run" and not INSTEAD.search(after):
            continue
        return " ".join(use.group(2).split())
    return ""


def read(root, name):
    try:
        return (pathlib.Path(root) / name).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def never_run(root):
    """Every `never run` line of the project's CLAUDE.md and .claude/CLAUDE.md, read now."""
    found = []
    for name in FILES:
        text = read(root, name)
        if text:
            found += parse(text, name)
    return found


def lifted(before, after):
    """The lines of `before` with a command that `after` no longer blocks."""
    still = [command for rule in after for command in rule["scope"]["commands"]]
    return [rule for rule in before if any(command not in still for command in rule["scope"]["commands"])]


def after_edit(text, tool, tool_input):
    """The file's text as the Edit, Write or MultiEdit would leave it, or None when that cannot be told."""
    if tool == "Write":
        return tool_input.get("content") or ""
    edits = tool_input.get("edits") if tool == "MultiEdit" else [tool_input]
    for edit in edits or []:
        old, new = edit.get("old_string") or "", edit.get("new_string") or ""
        if not old or old not in text:
            return None
        text = text.replace(old, new) if edit.get("replace_all") else text.replace(old, new, 1)
    return text
