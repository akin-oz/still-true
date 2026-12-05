"""Where a rule applies, and which rules an agent has already been given."""
import json
import os
import pathlib
import re
import tempfile

STOP = {"with", "from", "that", "this", "when", "have", "must", "never", "always", "into", "only",
        "before", "after", "then", "than", "them", "they", "there", "their", "what", "about", "should",
        "rule", "rules", "file", "files", "code", "uses", "using", "every", "again"}


def _regex(pattern):
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + r"\Z")


def path_matches(pattern, path):
    """`pattern` is relative to the project root. A pattern without `/` matches a file name anywhere;
    a folder matches everything below it."""
    pattern, path = pattern.strip().lstrip("./").rstrip("/"), path.lstrip("./")
    if not pattern:
        return False
    if "/" not in pattern and _regex(pattern).match(path.rsplit("/", 1)[-1]):
        return True
    return bool(_regex(pattern).match(path) or _regex(pattern + "/**").match(path))


def relative(root, file_path):
    """The path inside the project, or None when the file is outside it."""
    if not file_path:
        return None
    full = pathlib.Path(file_path)
    full = full if full.is_absolute() else pathlib.Path(root) / full
    try:
        return pathlib.Path(os.path.normpath(str(full))).relative_to(pathlib.Path(root)).as_posix()
    except ValueError:
        return None


def _scope(rule):
    return rule.get("scope") or {}


def is_unscoped(rule):
    scope = _scope(rule)
    return not (scope.get("paths") or scope.get("words") or scope.get("commands") or scope.get("runs"))


def for_path(rules, path):
    return [r for r in rules if any(path_matches(p, path) for p in _scope(r).get("paths") or [])]


def for_prompt(rules, prompt):
    words = set(re.findall(r"[a-z0-9][a-z0-9_-]*", prompt.lower()))
    return [r for r in rules if any(w.lower() in words for w in _scope(r).get("words") or [])]


SCRIPT_RUNNERS = ("npm", "pnpm", "yarn", "bun")
PERSON = "-person"


def _stands_in(text, piece):
    """True when the piece is in the text as a word of its own, not inside a longer one."""
    return bool(re.search(r"(?<![A-Za-z0-9:_-])" + re.escape(piece) + r"(?![A-Za-z0-9:_-])", text))


def blocks_named(rules, prompt):
    """IDs of the block rules that the person's message names: by the blocked command, by the rule ID,
    or by a script name that is no ordinary word (`lint:fix`, not `fix`)."""
    text, named = " ".join((prompt or "").split()), []
    for rule in rules:
        if rule.get("mode") != "block":
            continue
        pieces = [rule["id"]]
        for command in _scope(rule).get("commands") or []:
            pieces.append(" ".join(command))
            if (len(command) == 3 and command[0] in SCRIPT_RUNNERS and command[1] == "run"
                    and re.search("[^A-Za-z]", command[2])):
                pieces.append(command[2])
        if any(piece and _stands_in(text, piece) for piece in pieces):
            named.append(rule["id"])
    return named


def named_by_person(session):
    """The store of block rules the person named in the current turn. One per session, rule IDs only."""
    return Seen(session, PERSON)


def _content_words(text):
    return {w for w in re.findall(r"[a-z][a-z0-9]{3,}", text.lower()) if w not in STOP}


def related(new, existing):
    """Existing rules that a new rule may repeat or contradict."""
    found = []
    new_scope = _scope(new)
    for rule in existing:
        scope = _scope(rule)
        same_paths = set(new_scope.get("paths") or []) & set(scope.get("paths") or [])
        same_commands = {tuple(c) for c in (new_scope.get("commands") or []) + (new_scope.get("runs") or [])} & {
            tuple(c) for c in (scope.get("commands") or []) + (scope.get("runs") or [])}
        a, b = _content_words(new["text"]), _content_words(rule["text"])
        similar = a and b and len(a & b) / min(len(a), len(b)) >= 0.5
        if same_commands or similar or (same_paths and len(a & b) >= 1):
            found.append(rule)
    return found


class Seen:
    """Rule IDs already given to one agent of one session. Holds IDs only."""

    def __init__(self, session, agent):
        base = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.join(tempfile.gettempdir(), "still-true")
        self.folder = pathlib.Path(base, "seen")
        name = re.sub(r"[^A-Za-z0-9_-]", "_", session or "none")
        self.path = self.folder / ("%s--%s.json" % (name, re.sub(r"[^A-Za-z0-9_-]", "_", agent or "main")))
        self.prefix = name + "--"

    def ids(self):
        try:
            return set(json.loads(self.path.read_text()))
        except (OSError, ValueError):
            return set()

    def take(self, rules):
        """Return the rules not given yet, and remember them as given."""
        known = self.ids()
        fresh = [r for r in rules if r["id"] not in known]
        if fresh:
            self.folder.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(sorted(known | {r["id"] for r in fresh})))
        return fresh

    def add(self, item):
        known = self.ids()
        if item not in known:
            self.folder.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(sorted(known | {item})))

    def replace(self, items):
        """Keep exactly these items, dropping what was kept before."""
        items = set(items)
        if items != self.ids():
            self.folder.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(sorted(items)))

    def discard(self, item):
        known = self.ids()
        if item in known:
            self.path.write_text(json.dumps(sorted(known - {item})))

    def forget_session(self):
        for path in self.folder.glob(self.prefix + "*.json"):
            path.unlink()
