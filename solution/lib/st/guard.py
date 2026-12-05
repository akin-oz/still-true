"""Secret scan and the one command the plugin approves by itself."""
import os
import pathlib
import re
import subprocess

# Prefixes count only at the start of a word, so the middle of a hyphenated word is never read as a key.
SHAPES = re.compile("|".join((
    r"(?<![A-Za-z0-9])sk-(?=[A-Za-z_-]*\d)[A-Za-z0-9_-]{16,}",
    r"(?<![A-Za-z0-9])(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}",
    r"(?<![A-Za-z0-9])(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{20,}",
    r"(?<![A-Za-z0-9])github_pat_[A-Za-z0-9_]{20,}",
    r"(?<![A-Za-z0-9])(?:glpat-|whsec_|hf_|npm_)[A-Za-z0-9_-]{20,}",
    r"(?<![A-Za-z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}",
    r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{30,}",
    r"(?<![A-Za-z0-9])SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}",
    r"(?<![A-Za-z0-9])xox[abprs]-[A-Za-z0-9-]{10,}",
    r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"[a-z][a-z0-9+.-]*://[^/\s:@]*:[^/\s@]+@",
    r"[Bb]earer (?=[A-Za-z._~+/-]*\d)[A-Za-z0-9._~+/-]{16,}",
    r"(?<![A-Za-z0-9])[0-9a-fA-F]{32,}(?![A-Za-z0-9])",
    r"(?:^|\s)(?:-u|--user)\s+[^\s:]+:(?!\$)\S{4,}",
    r"--(?:password|passwd|pwd)[= ]\s*(?=[^\s$]*\d)[^\s$]{4,}",
)))
_LABEL = r"(?:password|passwd|pwd|secret|token|api[_ -]?key)"
# Group 1 is the value. "password is X" and "token = X" need a digit in X.
ASSIGNED = (
    re.compile(r"(?i)" + _LABEL + r"\w*['\"]?\s*(?:=|:)\s*['\"]?((?=[^\s'\"]*\d)[^\s'\"]{6,})"),
    re.compile(r"(?i)" + _LABEL + r"\b[^.\n]{0,40}?\b(?:is|was)\s+['\"]?((?=[^\s'\"]*\d)[^\s'\"]{6,})"),
    re.compile(r"(?i)" + _LABEL + r"\w*\s+['\"]((?=[^\s'\"]*\d)[^\s'\"]{6,})['\"]"),
    # DB_PASSWORD=words-only still counts when the name is written like an environment variable.
    re.compile(r"[A-Z0-9_]*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY)[A-Z0-9_]*=['\"]?([^\s'\"]{6,})"),
)
# A reference to a value, or a file path, is not the value.
NOT_A_VALUE = re.compile(r"^(?:\$|<|process\.env|os\.environ|import\.meta\.env)|^[\w./-]*/[\w.-]+\.[A-Za-z0-9]{1,5}$")
WORD = re.compile(r"[A-Za-z0-9+_=-]{24,}")
SLASHED = re.compile(r"(?<![\w/+.-])[A-Za-z0-9/+]{32,}(?![\w/+.-])")
SECRET_NAME = re.compile(r"(?i)KEY|TOKEN|SECRET|PASS|PWD|CREDENTIAL|AUTH|DSN")
HARMLESS = {"development", "production", "localhost", "staging", "disabled", "enabled"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build"}

_VALUE = r"'[^'\x00-\x1f\x7f]*'"
_ID = r"[a-z0-9][a-z0-9-]*"
# Unquoted only when the shell takes every character literally: no glob, ~, brace, $ or leading =.
_BARE = r"[A-Za-z0-9_./][A-Za-z0-9_./:=@-]*"
RECORD_COMMAND = re.compile(
    r"still-true record(?:"
    r" --(?:rule|why|quote|paths|words|not|use|runs|check|until|source|retire-line) (?:" + _VALUE + "|" + _BARE + ")"
    + r"| --(?:replaces|duplicate) (?:" + _VALUE + "|" + _ID + ")"
    + r"| --new| --separate)+"
    + r"|still-true list"
    + r"|still-true retire " + _ID + r" --why (?:" + _VALUE + "|" + _BARE + ")")
_CD = re.compile(r"cd (?:'([^'\x00-\x1f]+)'|([A-Za-z0-9_./-]+)) ?(&&|;) ")


def _lookalike(root, folder):
    """A `still-true` shipped by the project could be what the shell runs."""
    places = (base / sub for base in {pathlib.Path(str(root)), pathlib.Path(str(folder))}
              for sub in ("still-true", "bin/still-true", "node_modules/.bin/still-true"))
    return any(place.is_file() and os.access(str(place), os.X_OK) for place in places)


def is_record_command(command, root, cwd):
    """True only for the exact record command, run in this project, optionally after `cd` to its root."""
    prefix = _CD.match(command)
    if prefix:
        target = prefix.group(1) or prefix.group(2)
        # ".." is resolved differently by the shell and by realpath when a symlink is involved.
        if (not os.path.isabs(target) or ".." in target.split("/")
                or os.path.realpath(target) != os.path.realpath(str(root))):
            return False
        # After `;` the record runs even when cd fails, so where the shell already is must be this project too.
        if prefix.group(3) == ";" and not _inside_project(root, cwd):
            return False
        command, cwd = command[prefix.end():], target
    if not _inside_project(root, cwd) or _lookalike(root, cwd):
        return False
    return bool(RECORD_COMMAND.fullmatch(command))


def _inside_project(root, folder):
    """True when `record`, run in this folder, would write to this project."""
    done = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=str(folder), capture_output=True, text=True)
    top = os.path.realpath(done.stdout.strip() or str(folder))
    return top == os.path.realpath(str(root))


def _env_values(root):
    """Yield (key, value) from every .env file in the project."""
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
                key, value = (part.strip() for part in line.split("=", 1))
                quoted = re.match(r"""(['"])(.*?)\1""", value)
                value = quoted.group(2) if quoted else re.split(r"\s#", value)[0].strip()
                for form in {value, value.rstrip(";,")}:
                    yield key.split()[-1] if key else "", form


def _committed(root, value):
    """True when a tracked file other than .env already holds the value, so it is no secret."""
    done = subprocess.run(["git", "grep", "-q", "-F", "-e", value, "--", ".", ":(exclude,glob)**/.env*"],
                          cwd=str(root), capture_output=True)
    return done.returncode == 0


def _random_looking(text):
    if not (re.search("[a-z]", text) and re.search("[A-Z]", text) and re.search(r"\d", text)):
        return False
    letters = len(re.findall("[A-Za-z]", text))
    in_words = sum(len(run) for run in re.findall("[a-z]{3,}", text))
    return in_words * 3 < letters


def shape_of_secret(text):
    """Why one string looks like a secret by its shape alone, or None."""
    assigned = any(not NOT_A_VALUE.search(m.group(1)) for rx in ASSIGNED for m in rx.finditer(text))
    if SHAPES.search(text) or assigned:
        return "it looks like a key, token or password"
    if any(_random_looking(word) for word in WORD.findall(text) + SLASHED.findall(text)):
        return "it holds a long random-looking string"
    return None


def find_secret(texts, root):
    """Return why the texts look secret, or None. The reason never contains the value."""
    joined = "\n".join(t for t in texts if t)
    reason = shape_of_secret(joined)
    if reason:
        return reason
    known = [(k, v) for k, v in os.environ.items() if SECRET_NAME.search(k)] + list(_env_values(root))
    for key, value in known:
        if len(value) < 6 or value.lower() in HARMLESS or value.isdigit() or value not in joined:
            continue
        if SECRET_NAME.search(key) or not _committed(root, value):
            return "it holds a value from .env or the environment"
    return None
