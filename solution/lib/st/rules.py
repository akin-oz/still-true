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


KEPT = ("paths", "words", "runs", "use", "check", "until")


def _condition(condition):
    """A stored check or end condition as it is written on the command line: `tag:v2`."""
    if not isinstance(condition, dict) or len(condition) != 1:
        return str(condition)
    (kind, value), = condition.items()
    return "%s:%s" % (kind, ",".join(map(str, value)) if isinstance(value, list) else value)


def _as_given(kept):
    """What is kept, as the texts it was once given in, for the secret check."""
    texts = [str(item) for name in ("paths", "words") for item in kept.get(name) or []]
    texts += [" ".join(map(str, command)) for command in kept.get("runs") or []]
    texts += [_condition(item) for name in ("check", "until") for item in kept.get(name) or []]
    return texts + [str(kept.get("use") or "")]


def _kept(old, args):
    """What a replacement takes over from the rule it replaces: each field of KEPT that the new record
    does not give. A field that is given wins, also when it is given empty. A blocked command (`--not`)
    is never taken over: whether a block goes on is said anew each time."""
    scope_old, given = old.get("scope"), vars(args)
    scope_old = scope_old if isinstance(scope_old, dict) else {}
    kept = {name: scope_old.get(name) for name in ("paths", "words", "runs")}
    kept.update({name: old.get(name) for name in ("use", "check", "until")})
    return {name: value for name, value in kept.items()
            if given.get(name) is None and value and _has_its_shape(name, value)}


def _has_its_shape(name, value):
    """A field of a stored rule is taken over only in the shape `record` writes it in."""
    def texts(items):
        return isinstance(items, list) and all(isinstance(item, str) for item in items)
    if name == "use":
        return isinstance(value, str)
    if name == "runs":
        return isinstance(value, list) and all(texts(command) and command for command in value)
    if name in ("check", "until"):
        return isinstance(value, list) and all(
            isinstance(item, dict) and len(item) == 1 and all(
                isinstance(key, str) and (isinstance(inner, str) or texts(inner)) for key, inner in item.items())
            for item in value)
    return texts(value)


def _own_checks(old, banned, runs, paths):
    """The checks of the old rule that still say something about the new one. A check that came from the
    old rule's files or script (the folder of `--paths`, the script of a command) goes when the new rule
    no longer has that folder or script; `record` works it out again from what the new rule has."""
    scope_old = old.get("scope") or {}
    places_was, places_now = state.places(scope_old.get("paths") or []), state.places(paths)
    scripts_was = state.scripts((scope_old.get("commands") or []) + (scope_old.get("runs") or []))
    scripts_now = state.scripts(banned + runs)
    kept = []
    for condition in old.get("check") or []:
        kind, value = next(iter(condition.items())) if isinstance(condition, dict) and condition else ("", "")
        if kind == "path" and value in places_was and value not in places_now:
            continue
        if (kind == "any-path" and isinstance(value, list) and set(value) <= set(places_was)
                and not set(value) <= set(places_now)):
            continue
        if kind == "script" and value in scripts_was and value not in scripts_now:
            continue
        kept.append(condition)
    return kept


def _said_kept(old_id, kept):
    words = {"paths": lambda v: "files matching " + ", ".join(v), "words": lambda v: "tasks that mention " + ", ".join(v),
             "runs": lambda v: "running " + ", ".join(" ".join(c) for c in v), "use": lambda v: "use " + v,
             "check": lambda v: "check " + ", ".join(_condition(c) for c in v),
             "until": lambda v: "until " + ", ".join(_condition(c) for c in v)}
    return "Kept from %s: %s. Give a field again to change it; an empty value clears it." % (
        old_id, "; ".join(words[name](kept[name]) for name in KEPT if kept.get(name)))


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
    """Add or replace one rule. Returns the lines to print. Raises Refused before any write.
    A rule that replaces another keeps from it every field of KEPT that it is not given (`_kept`)."""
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
    kept = _kept(old, args) if old else {}
    if kept:
        # What is taken over is written again, so it passes the same check as what is given.
        if guard.find_secret(_as_given(kept), root):
            raise Refused("Not recorded: a value that would be kept from rule %s looks like a secret. Nothing "
                          "was written. Give --paths, --words, --runs, --use, --check and --until again, "
                          "without the value." % old["id"])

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
    runs = [list(command) for command in kept["runs"]] if "runs" in kept else runs
    words = list(kept["words"]) if "words" in kept else _split(args.words)
    use = kept["use"] if "use" in kept else args.use or ""
    # After the secret check, so that a pattern can be named in the refusal.
    paths = [scope.from_root(root, pattern) for pattern in scope.split_patterns(args.paths)]
    paths = list(kept["paths"]) if "paths" in kept else paths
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

    # With --replaces an empty --check or --until clears the field; on a new rule it is still refused.
    given = {name: [value for value in vars(args)[name] or [] if value or not old] for name in ("check", "until")}
    checks, until = parse_conditions(given["check"]), parse_conditions(given["until"])
    if "check" in kept:
        checks = _own_checks(old, banned, runs, paths)
        kept["check"] = list(checks)
    if "until" in kept:
        until = list(kept["until"])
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
        "scope": {"commands": banned, "paths": paths, "words": words, "runs": runs},
        "applies": applies({"commands": banned, "paths": paths, "words": words, "runs": runs}),
        "mode": "block" if banned else "tell",
        "use": use,
        "check": checks, "until": until,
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
        if any(kept.values()):
            said.append(_said_kept(old["id"], kept))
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
