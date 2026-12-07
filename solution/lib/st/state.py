"""Whether a rule still applies, worked out from the project every time. Nothing is stored."""
import datetime
import json
import os
import pathlib
import re
import subprocess

from st import scope

LIVE, STALE, ENDED, UNKNOWN = "live", "stale", "ended", "unknown"


class CannotTell(Exception):
    """A condition the project cannot answer. Its text is the reason, in words for the person."""


def _file(root, name):
    """The file or folder a condition names. CannotTell when it is outside the project, also when a symlink
    on the way leads out of it: a condition is answered only from the project's own files."""
    path = pathlib.Path(os.path.normpath(str(pathlib.Path(root) / name)))
    try:
        path.relative_to(pathlib.Path(root))
    except ValueError:
        raise CannotTell("it is outside the project")
    home, real = os.path.realpath(str(root)), os.path.realpath(str(path))
    if real != home and not real.startswith(home.rstrip(os.sep) + os.sep):
        raise CannotTell("a symlink leads it outside the project")
    return path


SKIPPED_FOLDERS = {"node_modules", "dist", "build", "vendor", "target", "coverage"}
DEPTH = 4


def _scripts_in(path):
    """The script names of one package.json, or None when it cannot be read."""
    try:
        scripts = json.loads(path.read_text()).get("scripts") or {}
        return set(scripts) if isinstance(scripts, dict) else set()
    except (OSError, ValueError, AttributeError):
        return None


def _scripts_below(root):
    """(script names, was any package.json readable) for the folders under the root, a few levels deep.
    Installed packages and build output are not the project's own scripts."""
    names, readable, top = set(), False, str(root)
    for folder, folders, files in os.walk(top):
        deep = os.path.relpath(folder, top).count(os.sep) + 1 if folder != top else 0
        folders[:] = [] if deep >= DEPTH else sorted(
            f for f in folders if f not in SKIPPED_FOLDERS and not f.startswith("."))
        if folder != top and "package.json" in files:
            found = _scripts_in(pathlib.Path(folder) / "package.json")
            if found is not None:
                names, readable = names | found, True
    return names, readable


def has_script(root, name, walked=None):
    """True when any package.json of the project has the script: the root's, or a sub-package's
    (a workspace, a `frontend/` folder). CannotTell when the project has no readable package.json.
    `walked` lets one caller reuse the walk for several rules."""
    top = _scripts_in(pathlib.Path(root) / "package.json")
    if top is not None and name in top:
        return True
    walked = {} if walked is None else walked
    if "below" not in walked:
        walked["below"] = _scripts_below(root)
    names, readable = walked["below"]
    if name in names:
        return True
    if top is None and not readable:
        raise CannotTell("the project has no package.json that can be read")
    return False


def holds(condition, root, walked=None):
    """True or False for one KIND:VALUE condition; CannotTell when the project cannot answer."""
    (kind, value), = condition.items()
    if kind == "script":
        return has_script(root, value, walked)
    if kind == "path":
        return _file(root, value).exists()
    if kind == "any-path":
        return any(_file(root, one).exists() for one in value)
    if kind == "absent":
        return not _file(root, value).exists()
    if kind == "contains":
        name, _, text = value.partition("::")
        path = _file(root, name)
        try:
            return path.is_file() and text in path.read_text(errors="replace")
        except OSError:
            raise CannotTell("the file cannot be read")
    if kind == "tag":
        done = subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/tags/" + value], cwd=str(root),
                              capture_output=True)
        return done.returncode == 0
    if kind == "date":
        try:
            return datetime.date.today() >= datetime.date.fromisoformat(value)
        except ValueError:
            raise CannotTell("it is not a date written YYYY-MM-DD")
    raise CannotTell("the plugin does not know this kind of condition")


def implied(commands, root):
    """A blocked `npm run X` only makes sense while script X exists. Worked out once, when the rule
    is recorded, and only for a script that exists then: a rule about a script that is already gone
    (renamed, removed) must still apply."""
    found, walked = [], {}
    for command in commands:
        if len(command) >= 3 and command[0] in ("npm", "pnpm", "yarn", "bun") and command[1] == "run":
            try:
                if has_script(root, command[2], walked) and {"script": command[2]} not in found:
                    found.append({"script": command[2]})
            except CannotTell:
                pass
    return found


def of(rule, root, walked=None):
    """Return (state, what decided it). Stale and ended: the condition, as 'kind value'. Unknown: which
    condition cannot be checked and why, as words that follow "but". Live: ''.
    A condition that cannot be checked never drops a rule; one that can be checked still decides."""
    unknown, where = "", "its conditions"
    try:
        for field, decided in (("until", ENDED), ("check", STALE)):
            where = "its `%s`" % field
            for number, condition in enumerate(rule.get(field) or [], 1):
                where = "condition %d of its `%s`" % (number, field)
                try:
                    if holds(condition, root, walked) == (field == "until"):
                        return decided, _say(condition)
                except CannotTell as cannot:
                    unknown = unknown or "its condition `%s` cannot be checked: %s" % (
                        _say(condition), cannot.args[0] if cannot.args else "the project cannot answer it")
                except OSError:
                    unknown = unknown or ("its condition `%s` cannot be checked: the file, or git, could not be "
                                          "read" % _say(condition))
    except (AttributeError, TypeError, ValueError):
        return UNKNOWN, "%s cannot be checked: it is not written as one KIND with a VALUE" % where
    return (UNKNOWN, unknown) if unknown else (LIVE, "")


def _say(condition):
    (kind, value), = condition.items()
    return "%s %s" % (kind, ", ".join(value) if isinstance(value, list) else value)


WILD = re.compile(r"[*?\[{]")


def _anchor(pattern):
    """The part of a path pattern before its first wildcard, as a folder or file: `src/api` for
    `src/api/**`, `docs` for `docs/*.md`, nothing for `**/x.ts`."""
    parts = []
    for part in pattern.strip("/").split("/"):
        if WILD.search(part):
            break
        parts.append(part)
    return "/".join(part for part in parts if part not in ("", "."))


def places(paths):
    """The fixed start of each path pattern, as `from_paths` would tie a rule to it."""
    found = [_anchor(one) for given in paths for one in scope.braces(given)]
    return [place for place in found if place]


def scripts(commands):
    """The package scripts a list of commands runs, as `implied` reads them."""
    return [command[2] for command in commands
            if len(command) >= 3 and command[0] in ("npm", "pnpm", "yarn", "bun") and command[1] == "run"]


def from_paths(paths, root):
    """The check a rule for files gets when it is recorded: the place it is tied to must still be there.
    Only when every pattern has a fixed start and at least one of those places exists now, so a rule about
    a folder that is still to be made, or about files anywhere, is never dropped for it. With several
    places, also from one brace pattern, the rule holds while any one of them is left."""
    anchors = []
    try:
        for pattern in (one for given in paths for one in scope.braces(given)):
            anchor = _anchor(pattern)
            if not anchor:
                return []
            # A name without a folder (`.env`, `README.md`) matches in any folder, so it is tied to no place,
            # unless it is a folder of the project root (`docs`).
            if "/" not in scope.clean(pattern) and not _file(root, anchor).is_dir():
                return []
            if anchor not in anchors:
                anchors.append(anchor)
        if not any(_file(root, anchor).exists() for anchor in anchors):
            return []
    except (OSError, ValueError, CannotTell):
        return []
    return [{"path": anchors[0]}] if len(anchors) == 1 else [{"any-path": anchors}]


def split(rules, root, unchecked=None):
    """Rules that apply (live or unknown), and notices for the ones that stopped applying.
    `unchecked`, when a list is given, gets one line for each rule that is applied although one of its
    conditions cannot be checked: which rule, which condition, why."""
    applying, notices, walked = [], [], {}
    for rule in rules:
        status, why = of(rule, root, walked)
        if status in (LIVE, UNKNOWN):
            applying.append(rule)
            if status == UNKNOWN and unchecked is not None:
                unchecked.append("still-true: rule %s is still applied, but %s. Say this to the person once."
                                 % (rule["id"], why))
        elif status == STALE:
            said = str(rule.get("text") or "").rstrip(".")
            instead = " Use instead: %s." % rule["use"] if rule.get("use") else ""
            notices.append("still-true: rule %s no longer matches the project (%s fails), so it is not applied. "
                           "It said: %s.%s Ask the person whether to replace it (record --replaces %s) or drop it."
                           % (rule["id"], why, said, instead, rule["id"]))
        else:
            notices.append("still-true: rule %s has ended (%s), so it is not applied." % (rule["id"], why))
    return applying, notices
