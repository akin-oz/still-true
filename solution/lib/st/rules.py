"""Rule files in .still-true/rules/: load them, and the only code that writes them."""
import json
import os
import pathlib
import re
import subprocess
import tempfile
import time

from st import guard, scope, state

FOLDER = pathlib.Path(".still-true", "rules")
CHECK_KINDS = ("script", "path", "absent", "contains", "tag", "date")
LIMIT = 300


class Refused(Exception):
    """Nothing was written. The message is safe to print."""


def git(root, *args):
    done = subprocess.run(("git",) + args, cwd=str(root), capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


# Who a rule came from when git has no user name, in or outside a repository. The rule's `session` field
# still says which session it was recorded in.
NO_GIT_NAME = "the person in the session (git has no user name)"


def person(root):
    return git(root, "config", "user.name") or NO_GIT_NAME


def project_root(start):
    top = git(start, "rev-parse", "--show-toplevel")
    return pathlib.Path(top or start).resolve()


def load(root):
    """Return (rules, names of files that could not be read)."""
    found, broken = [], []
    for path in sorted((root / FOLDER).glob("*.json")):
        try:
            rule = json.loads(path.read_text())
            rule["id"], rule["text"] = str(rule["id"]), str(rule["text"])
            found.append(rule)
        except (OSError, ValueError, KeyError, TypeError):
            broken.append(path.name)
    return found, broken


def describe(rule):
    return "still-true rule %s: %s. Reason: %s. From %s, %s." % (
        rule["id"], rule["text"].rstrip("."), str(rule.get("why", "not given")).rstrip("."),
        rule.get("who", "unknown"), rule.get("when", "unknown date"))


def parse_conditions(values):
    parsed = []
    for value in values or []:
        kind, _, rest = value.partition(":")
        if kind == "contains" and not all(rest.partition("::")[::2]):
            raise Refused("A contains condition is written contains:FILE::TEXT.")
        if kind not in CHECK_KINDS or not rest:
            raise Refused("--check and --until take KIND:VALUE, with KIND one of " + ", ".join(CHECK_KINDS))
        parsed.append({kind: rest})
    return parsed


def _inside(root, path):
    """Refuse symlinks and anything that resolves outside the project."""
    here = path
    while here != root:
        if here.is_symlink():
            raise Refused("%s is a symlink, so nothing was written." % here.name)
        here = here.parent


def _write(path, text):
    """Replace the file in one step, keeping its line endings as given and its mode."""
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    handle, temp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-")
    with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
        stream.write(text)
    os.chmod(temp, mode)
    os.replace(temp, str(path))


MARKER = re.compile(r"\s*(?:(?:[-*+]|\d+[.)])\s+)?")


def _notes(root):
    """The project's CLAUDE.md as (path, lines). Each line keeps its own `\r`, so line ends survive."""
    notes, lines = root / "CLAUDE.md", []
    _inside(root, notes)
    if notes.is_file():
        with notes.open(encoding="utf-8", newline="") as stream:
            lines = stream.read().split("\n")
    return notes, lines


def _line_of(root, rule_id):
    """(path, lines, index) of the one CLAUDE.md line this plugin wrote for a rule; index None if there is none."""
    try:
        notes, lines = _notes(root)
    except (Refused, OSError, UnicodeError):
        return None, [], None
    tag = "(still-true rule %s," % rule_id
    hits = [i for i, line in enumerate(lines) if tag in line and "<!--" not in line]
    return notes, lines, hits[0] if len(hits) == 1 else None


def _notes_line(rule, who):
    line = rule["text"].rstrip(".") + "."
    if rule["why"] and rule["why"].strip().lower() != "not given":
        line += " Reason: %s." % rule["why"].rstrip(".")
    return line + " (still-true rule %s, %s, %s)" % (rule["id"], who, rule["when"])


def _slug(text, taken):
    base = "-".join(re.findall("[a-z0-9]+", text.lower()))[:40].strip("-") or "rule"
    candidate, number = base, 2
    while candidate in taken:
        candidate, number = "%s-%d" % (base, number), number + 1
    return candidate


def _split(value):
    return [part.strip() for part in (value or "").split(",") if part.strip()]


def retire(root, rule_id, why):
    """Move one rule to .still-true/retired/ with who retired it, when and why. Raises Refused first."""
    if not why or len(why) > LIMIT or any(ord(c) < 32 for c in why):
        raise Refused("--why is one line of at most %d characters." % LIMIT)
    found, _ = load(root)
    rule = next((r for r in found if r["id"] == rule_id), None)
    if rule is None:
        raise Refused("No rule has that ID. `still-true list` shows them.")
    who = person(root)
    if guard.find_secret([why], root) or guard.shape_of_secret(who):
        raise Refused("Not retired: the reason looks like it holds a secret. Nothing was changed.")
    rule["retired"] = {"why": why, "who": who, "when": time.strftime("%Y-%m-%d")}
    folder = root / ".still-true" / "retired"
    _inside(root, folder)
    folder.mkdir(parents=True, exist_ok=True)
    _write(folder / (rule["id"] + ".json"), json.dumps(rule, indent=2, ensure_ascii=False) + "\n")
    (root / FOLDER / (pathlib.Path(rule["id"]).name + ".json")).unlink()
    said = ["Retired rule %s; it is kept in .still-true/retired/ with the reason." % rule["id"]]
    notes, lines, at = _line_of(root, rule["id"])
    if at is not None:
        # The line would otherwise keep telling Claude a rule the person dropped.
        del lines[at]
        _write(notes, "\n".join(lines))
        said.append("Removed its line from CLAUDE.md; a line it once replaced stays in the comment there.")
    return said


def applies(scope):
    """Where a rule applies, in plain words, for the person and for a careful reader."""
    parts = []
    if scope.get("commands"):
        parts.append("the command " + ", ".join(" ".join(c) for c in scope["commands"]))
    if scope.get("runs"):
        parts.append("running " + ", ".join(" ".join(c) for c in scope["runs"]))
    if scope.get("paths"):
        parts.append("files matching " + ", ".join(scope["paths"]))
    if scope.get("words"):
        parts.append("tasks that mention " + ", ".join(scope["words"]))
    return "; ".join(parts) or "everywhere in this project"


def record(root, args):
    """Add or replace one rule. Returns the lines to print. Raises Refused before any write."""
    inputs = [args.rule, args.why, args.quote, args.paths, args.words, args.use, args.retire_line]
    inputs += (args.banned or []) + (args.runs or []) + (args.check or []) + (args.until or [])
    for value in filter(None, inputs):
        if len(value) > LIMIT or any(ord(c) < 32 for c in value):
            raise Refused("Each value is one line of at most %d characters." % LIMIT)
    existing, _ = load(root)
    by_id = {rule["id"]: rule for rule in existing}
    old = None
    if args.replaces:
        old = by_id.get(args.replaces)
        if old is None:
            raise Refused("No rule has that ID. To replace a CLAUDE.md line, use --new with --retire-line.")
    who = person(root)
    session = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if guard.find_secret([session], root):
        session = ""
    history = list(old.get("replaced", [])) + [old["text"]] if old else []
    if args.retire_line:
        history.append(args.retire_line)
    # The author comes from git, not from the agent: .env often repeats it, so check only its shape.
    reason = guard.find_secret(inputs + history, root) or guard.shape_of_secret(who)
    if reason:
        raise Refused("Not recorded: %s. Nothing was written. Never record the value itself. If the rule is "
                      "worth keeping, record it again without the value: say what it is for, not what it is." % reason)

    if args.duplicate:
        if args.duplicate not in by_id:
            raise Refused("No rule has that ID.")
        return ["Already recorded as %s. Nothing changed." % args.duplicate]
    if existing and not (args.new or old):
        listing = [describe(rule) for rule in existing]
        raise Refused("Say how this relates: --new, --replaces ID or --duplicate ID.", *listing)
    if any(rule["text"].lower() == args.rule.lower() for rule in existing if rule is not old):
        raise Refused("A rule with this text already exists.")
    banned = [command.split() for command in args.banned or [] if command.split()]
    runs = [command.split() for command in args.runs or [] if command.split()]
    # After the secret check, so that a pattern can be named in the refusal.
    paths = [scope.from_root(root, pattern) for pattern in scope.split_patterns(args.paths)]
    for pattern in paths:
        reason = scope.cannot_match(pattern)
        if reason:
            raise Refused("Not recorded: the path pattern %s cannot match a file of this project: %s. Nothing "
                          "was written. Give each path from the project root; *, **, ? and {a,b} are read."
                          % (pattern, reason))
    if args.source == "failure":
        # Only a person's correction blocks. What Claude learned from its own failure is shown before the command.
        runs, banned = runs + [c for c in banned if c not in runs], []
    candidate = {"text": args.rule, "scope": {"commands": banned, "paths": paths, "runs": runs}}
    near = [rule for rule in scope.related(candidate, existing) if rule is not old]
    if args.new and near and not args.separate:
        raise Refused("Not recorded: these rules look related. If the new rule changes one, use --replaces ID; "
                      "if it says the same, --duplicate ID; if it is a separate rule, add --separate.",
                      *[describe(rule) for rule in near])

    notes, lines, plain, mirror = root / "CLAUDE.md", [], [], None
    if args.retire_line:
        notes, lines = _notes(root)
        plain = [line.rstrip("\r") for line in lines]
        if plain.count(args.retire_line) != 1:
            raise Refused("--retire-line must match exactly one whole line of CLAUDE.md.")
    if old:
        # The line this plugin wrote for the rule being replaced, if it wrote one.
        found = _line_of(root, old["id"])
        if found[2] is not None:
            notes, lines, mirror = found
    if args.retire_line or mirror is not None:
        # CLAUDE.md follows `@path` as an import and hides what is inside a comment.
        if any(re.search(r"^@|\s@[~./]|<!--|-->", value or "") for value in (args.rule, args.why)):
            raise Refused("A rule written into CLAUDE.md cannot start an import or a comment.")

    checks = parse_conditions(args.check)
    # What the rule is tied to must still be there: the script it blocks or is about, the place its files are in.
    derived = state.implied(banned + runs, root) + state.from_paths(paths, root)
    checks += [condition for condition in derived if condition not in checks]
    # Unreadable files keep their names too, so they are never written over.
    rule_id = _slug(args.rule, set(by_id) | {path.stem for path in (root / FOLDER).glob("*.json")})
    rule = {
        "id": rule_id, "text": args.rule, "why": args.why, "who": who,
        "when": time.strftime("%Y-%m-%d"),
        "session": session,
        "source": args.source, "quote": args.quote,
        "scope": {"commands": banned, "paths": paths, "words": _split(args.words), "runs": runs},
        "applies": applies({"commands": banned, "paths": paths, "words": _split(args.words),
                            "runs": runs}),
        "mode": "block" if banned else "tell",
        "use": args.use or "",
        "check": checks, "until": parse_conditions(args.until),
        "replaced": history,
    }

    folder = root / FOLDER
    _inside(root, folder)
    folder.mkdir(parents=True, exist_ok=True)
    _write(folder / (rule_id + ".json"), json.dumps(rule, indent=2, ensure_ascii=False) + "\n")
    said = ["Recorded rule %s in %s." % (rule_id, FOLDER / (rule_id + ".json"))]
    if old:
        path = folder / (pathlib.Path(old["id"]).name + ".json")
        if path.is_file():
            path.unlink()
        said.append("It replaces %s; the old text is kept in the new file." % old["id"])
    at = plain.index(args.retire_line) if args.retire_line else None
    if at is not None and at != mirror:
        end = "\r" if lines[at].endswith("\r") else ""
        kept = re.sub("-(?=-)", "- ", args.retire_line)
        line = MARKER.match(args.retire_line).group(0) + _notes_line(rule, who)
        lines[at] = "%s%s\n<!-- still-true replaced: %s -->%s" % (line, end, kept, end)
        if mirror is not None:
            del lines[mirror]
        _write(notes, "\n".join(lines))
        said.append("Changed one line of CLAUDE.md; the old line is kept in a comment below it.")
    elif mirror is not None:
        # Otherwise CLAUDE.md would go on stating the replaced rule, under an ID that no longer exists.
        end = "\r" if lines[mirror].endswith("\r") else ""
        lines[mirror] = MARKER.match(lines[mirror]).group(0) + _notes_line(rule, who) + end
        _write(notes, "\n".join(lines))
        said.append("Changed the line in CLAUDE.md that carried the replaced rule.")
    return said
