"""Secret scan and the one command the plugin approves by itself."""
import os
import pathlib
import re

SHAPES = re.compile("|".join((
    r"sk-[A-Za-z0-9_-]{16,}",
    r"(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"npm_[A-Za-z0-9]{20,}",
    r"AKIA[0-9A-Z]{16}",
    r"AIza[0-9A-Za-z_-]{30,}",
    r"xox[abprs]-[A-Za-z0-9-]{10,}",
    r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"[a-z][a-z0-9+.-]*://[^/\s:@]+:[^/\s@]+@",
    r"[Bb]earer [A-Za-z0-9._~+/-]{16,}",
)))
# "password is X", "API_KEY=X": X counts when it holds a digit.
ASSIGNED = re.compile(r"(?i)(?:password|passwd|secret|token|api[_-]?key)\w*['\"]?\s*(?:is|=|:)\s*"
                      r"['\"]?(?=[^\s'\"]*\d)[^\s'\"]{6,}")
WORD = re.compile(r"[A-Za-z0-9+_=-]{24,}")
SECRET_NAME = re.compile(r"(?i)KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL")
HARMLESS = {"development", "production", "localhost", "staging", "disabled", "enabled"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build"}

_VALUE = r"'[^'\x00-\x1f\x7f]*'"
_ID = r"[a-z0-9][a-z0-9-]*"
# Unquoted only when the shell takes every character literally: no glob, ~, brace, $ or leading =.
_BARE = r"[A-Za-z0-9_./][A-Za-z0-9_./:=@-]*"
RECORD_COMMAND = re.compile(
    r"still-true record(?:"
    r" --(?:rule|why|quote|paths|words|not|use|check|until|source|retire-line) (?:" + _VALUE + "|" + _BARE + ")"
    + r"| --(?:replaces|duplicate) (?:" + _VALUE + "|" + _ID + ")"
    + r"| --new)+")
_CD = re.compile(r"cd (?:'([^'\x00-\x1f]+)'|([A-Za-z0-9_./-]+)) && ")


def is_record_command(command, root):
    """True only for the exact record command, optionally after `cd` into the project itself."""
    prefix = _CD.match(command)
    if prefix:
        target = prefix.group(1) or prefix.group(2)
        if not os.path.isabs(target) or os.path.realpath(target) != os.path.realpath(str(root)):
            return False
        command = command[prefix.end():]
    return bool(RECORD_COMMAND.fullmatch(command))


def _env_values(root):
    for folder, dirs, files in os.walk(str(root)):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.startswith(".env") or name.endswith((".example", ".sample", ".template")):
                continue
            # An unreadable .env raises: better no write than an unchecked one.
            for line in pathlib.Path(folder, name).read_text(errors="replace").splitlines():
                line = line.strip()
                if line.startswith("#") or "=" not in line:
                    continue
                yield line.split("=", 1)[1].strip().strip("'\"")


def find_secret(texts, root):
    """Return why the texts look secret, or None. The reason never contains the value."""
    joined = "\n".join(t for t in texts if t)
    if SHAPES.search(joined) or ASSIGNED.search(joined):
        return "it looks like a key, token or password"
    for word in WORD.findall(joined):
        if re.search("[a-z]", word) and re.search("[A-Z]", word) and len(re.findall(r"\d", word)) >= 3:
            return "it holds a long random-looking string"
    known = list(_env_values(root)) + [v for k, v in os.environ.items() if SECRET_NAME.search(k)]
    for value in known:
        if len(value) >= 6 and value.lower() not in HARMLESS and not value.isdigit() and value in joined:
            return "it holds a value from .env or the environment"
    return None
