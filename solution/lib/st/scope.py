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


def clean(text):
    """A path or pattern without `./` or `/` in front and without `/` at the end. The dot that starts a
    name stays: `.env` is not `env`."""
    text = text.strip()
    while text.startswith(("./", "/")):
        text = text[2:] if text.startswith("./") else text[1:]
    return text.rstrip("/")


def braces(pattern):
    """The patterns a brace pattern stands for: `src/{api,web}/**` is `src/api/**` and `src/web/**`.
    Several pairs multiply. A `{` without its `}` is left as it is."""
    start = pattern.find("{")
    end = pattern.find("}", start)
    if start == -1 or end == -1:
        return [pattern]
    return [one for choice in pattern[start + 1:end].split(",")
            for one in braces(pattern[:start] + choice + pattern[end + 1:])]


def split_patterns(value):
    """The patterns of `--paths`: split at commas, but not at a comma inside braces."""
    found, current, depth = [], "", 0
    for char in value or "":
        depth += {"{": 1, "}": -1}.get(char, 0)
        if char == "," and depth <= 0:
            found, current = found + [current], ""
        else:
            current += char
    return [part.strip() for part in found + [current] if part.strip()]


MOST = 64    # patterns one brace pattern may stand for


def cannot_match(pattern):
    """Why a path pattern can never match a file of the project, in words for the person, or "" when it
    can. The matcher knows `*`, `**`, `?` and one level of `{a,b}`, on paths from the project root."""
    text, depth = pattern.strip(), 0
    if text.startswith("~"):
        return "it starts at the home folder"
    if text.startswith("!"):
        return "a pattern cannot leave files out"
    if "\\" in text:
        return "it has a backslash; folders are written with /"
    for char in text:
        depth += {"{": 1, "}": -1}.get(char, 0)
        if depth not in (0, 1):
            break
    if depth:
        return "its braces do not pair up, or one pair is inside another"
    if text.count("{") > 6 or len(braces(text)) > MOST:
        return "its braces stand for more than %d patterns" % MOST
    for one in braces(text):
        if ".." in clean(one).split("/"):
            return "it has `..`"
        if clean(one) in ("", "."):
            return "it names the whole project; leave --paths out for a rule that applies everywhere"
    return ""


def from_root(root, pattern):
    """A pattern given as a full path inside the project, as the path from the project root."""
    text, base = pattern.strip(), str(root).rstrip("/") + "/"
    return text[len(base):] if text.startswith(base) else text


def path_matches(pattern, path):
    """`pattern` is relative to the project root. A pattern without `/` matches a file name anywhere;
    a folder matches everything below it. `{a,b}` stands for either."""
    path = clean(path)
    for one in braces(clean(pattern)):
        one = clean(one)
        if not one:
            continue
        if "/" not in one and _regex(one).match(path.rsplit("/", 1)[-1]):
            return True
        if _regex(one).match(path) or _regex(one + "/**").match(path):
            return True
    return False


WILD = re.compile(r"[*?{]")
SKIPPED = {".git", "node_modules", ".still-true"}
LOOK_AT = 2000    # files looked at below one folder, names only


def fixed_start(pattern):
    """The part of a pattern before its first wildcard: `src/api` for `src/api/**`, nothing for `**/x.ts`."""
    parts = []
    for part in clean(pattern).split("/"):
        if WILD.search(part):
            break
        parts.append(part)
    return "/".join(parts)


def files_below(root, folder):
    """Paths, from the project root, of the files below a folder of the project. Names only: no file is
    opened. `.git`, `node_modules` and the rule store are passed over, links are not followed, and it
    stops after LOOK_AT files."""
    found, base = [], os.path.join(str(root), folder) if folder else str(root)
    for here, folders, files in os.walk(base):
        folders[:] = sorted(name for name in folders if name not in SKIPPED)
        for name in sorted(files):
            found.append(pathlib.Path(os.path.relpath(os.path.join(here, name), str(root))).as_posix())
            if len(found) >= LOOK_AT:
                return found
    return found


def expanded(root, glob):
    """The files of the project a glob in a shell command stands for, as the shell would fill it in."""
    patterns = [clean(one) for one in braces(glob)]
    found = []
    for start in sorted({fixed_start(one) if WILD.search(one) else one for one in patterns}):
        full = os.path.join(str(root), start) if start else str(root)
        files = files_below(root, start) if os.path.isdir(full) else [start] if os.path.isfile(full) else []
        found += [name for name in files if name not in found
                  and any(_regex(one).match(name) for one in patterns)]
    return found


def below(rules, root, folder):
    """The rules for a file below a folder: a pattern that starts inside the folder, or one that matches
    a file found there now."""
    found, files = [], None
    for rule in rules:
        patterns = [clean(one) for pattern in _scope(rule).get("paths") or [] for one in braces(clean(pattern))]
        if any((fixed_start(one) + "/").startswith(folder + "/") for one in patterns if fixed_start(one)):
            found.append(rule)
            continue
        files = files_below(root, folder) if files is None else files
        if any(path_matches(one, name) for one in patterns for name in files):
            found.append(rule)
    return found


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
    """What one agent of one session was already given: rule IDs, the name of a program that failed, and
    for the last command that failed 12 characters of a keyed hash. Never a word of a command or a prompt."""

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

    def failed_again(self, mark):
        """Note that the command with this mark failed. True when it is the second failure in a row, once.
        Only the last failed command is kept: `again:` after one failure, `told:` once Claude was asked."""
        known = self.ids()
        rest = {item for item in known if not item.startswith(("again:", "told:"))}
        if "again:" + mark in known:
            self.replace(rest | {"told:" + mark})
            return True
        if "told:" + mark not in known:
            self.replace(rest | {"again:" + mark})
        return False

    def worked(self, mark):
        """The command with this mark ran through: its failures no longer count."""
        for item in ("again:" + mark, "told:" + mark):
            self.discard(item)

    def forget_session(self):
        for path in self.folder.glob(self.prefix + "*.json"):
            path.unlink()
