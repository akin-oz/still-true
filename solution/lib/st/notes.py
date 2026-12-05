"""`never run` lines in the project's CLAUDE.md, read as blocks. Nothing here is written to disk.

Deliberately narrow, because a false block costs more than a missed one. A line counts only when,
after a list marker, it starts with "never run", "do not run" or "don't run" and names the command
in backticks. A line with a condition after the command ("without asking", "unless ...") is left to
Claude's own reading, and so is everything inside a code fence."""
import pathlib
import re

FILES = ("CLAUDE.md", ".claude/CLAUDE.md")
MARKER = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)?")
PHRASE = re.compile(r"(?:never run|do not run|don[’']t run)\b", re.I)
SPAN = re.compile(r"`([^`]+)`")
CONDITION = re.compile(r"\b(?:without|unless|until|if|when|before|after|except|ask(?:s|ed|ing)?)\b", re.I)
USE = re.compile(r"\buse\s+`([^`]+)`", re.I)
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
        span = SPAN.search(rest, phrase.end()) if phrase else None
        if not span or not span.group(1).split():
            continue
        after = rest[span.end():]
        if CONDITION.search(SPAN.sub(" ", after)):
            continue
        use = USE.search(after)
        found.append({
            "id": "claude-md:%s:%d" % (name, number), "text": line.strip(), "source": "claude-md", "mode": "block",
            "file": name, "line": number, "use": " ".join(use.group(1).split()) if use else "",
            "scope": {"commands": [span.group(1).split()], "paths": [], "words": [], "runs": []},
            "check": [], "until": []})
    return found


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
    """The lines of `before` whose command `after` no longer blocks."""
    still = [rule["scope"]["commands"][0] for rule in after]
    return [rule for rule in before if rule["scope"]["commands"][0] not in still]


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
