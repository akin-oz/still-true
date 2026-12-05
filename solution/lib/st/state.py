"""Whether a rule still applies, worked out from the project every time. Nothing is stored."""
import datetime
import json
import os
import pathlib
import subprocess

LIVE, STALE, ENDED, UNKNOWN = "live", "stale", "ended", "unknown"


class CannotTell(Exception):
    pass


def _file(root, name):
    path = pathlib.Path(os.path.normpath(str(pathlib.Path(root) / name)))
    try:
        path.relative_to(pathlib.Path(root))
    except ValueError:
        raise CannotTell()
    return path


def _scripts(root):
    try:
        return json.loads((pathlib.Path(root) / "package.json").read_text()).get("scripts") or {}
    except (OSError, ValueError, AttributeError):
        raise CannotTell()


def holds(condition, root):
    """True or False for one KIND:VALUE condition; CannotTell when the project cannot answer."""
    (kind, value), = condition.items()
    if kind == "script":
        return value in _scripts(root)
    if kind == "path":
        return _file(root, value).exists()
    if kind == "absent":
        return not _file(root, value).exists()
    if kind == "contains":
        name, _, text = value.partition("::")
        path = _file(root, name)
        try:
            return path.is_file() and text in path.read_text(errors="replace")
        except OSError:
            raise CannotTell()
    if kind == "tag":
        done = subprocess.run(["git", "rev-parse", "-q", "--verify", "refs/tags/" + value], cwd=str(root),
                              capture_output=True)
        return done.returncode == 0
    if kind == "date":
        try:
            return datetime.date.today() >= datetime.date.fromisoformat(value)
        except ValueError:
            raise CannotTell()
    raise CannotTell()


def _implied(rule):
    """A blocked `npm run X` only makes sense while script X exists."""
    for command in (rule.get("scope") or {}).get("commands") or []:
        if len(command) >= 3 and command[0] in ("npm", "pnpm", "yarn", "bun") and command[1] == "run":
            yield {"script": command[2]}


def of(rule, root):
    """Return (state, the condition that decided it as 'kind value', or '')."""
    unknown = ""
    try:
        for condition in rule.get("until") or []:
            try:
                if holds(condition, root):
                    return ENDED, _say(condition)
            except CannotTell:
                unknown = unknown or _say(condition)
        for condition in list(rule.get("check") or []) + list(_implied(rule)):
            try:
                if not holds(condition, root):
                    return STALE, _say(condition)
            except CannotTell:
                unknown = unknown or _say(condition)
    except (AttributeError, TypeError, ValueError):
        return UNKNOWN, "a condition that cannot be read"
    return (UNKNOWN, unknown) if unknown else (LIVE, "")


def _say(condition):
    (kind, value), = condition.items()
    return "%s %s" % (kind, value)


def split(rules, root):
    """Rules that apply (live or unknown), and notices for the ones that stopped applying."""
    applying, notices = [], []
    for rule in rules:
        status, why = of(rule, root)
        if status in (LIVE, UNKNOWN):
            applying.append(rule)
        elif status == STALE:
            notices.append("still-true: rule %s no longer matches the project (%s fails), so it is not applied. "
                           "Ask the person whether to replace it (record --replaces %s) or drop it."
                           % (rule["id"], why, rule["id"]))
        else:
            notices.append("still-true: rule %s has ended (%s), so it is not applied." % (rule["id"], why))
    return applying, notices
