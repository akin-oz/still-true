"""Secret scan and the one command the plugin approves by itself."""
import os
import pathlib
import re
import shlex
import subprocess

# Prefixes count only at the start of a word, so the middle of a hyphenated word is never read as a key.
SHAPES = re.compile("|".join((
    r"(?<![A-Za-z0-9])sk-(?=[A-Za-z_-]*\d)[A-Za-z0-9_-]{16,}",
    r"(?<![A-Za-z0-9])(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{16,}",
    r"(?<![A-Za-z0-9])(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{20,}",
    r"(?<![A-Za-z0-9])github_pat_[A-Za-z0-9_]{20,}",
    r"(?<![A-Za-z0-9])(?:glpat-|whsec_)[A-Za-z0-9_-]{20,}",
    # No underscore inside: `npm_config_legacy_peer_deps` is a setting, not a token.
    r"(?<![A-Za-z0-9])(?:hf_|npm_)[A-Za-z0-9]{20,}",
    r"(?<![A-Za-z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}",
    r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{30,}",
    r"(?<![A-Za-z0-9])SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}",
    r"(?<![A-Za-z0-9])xox[abprs]-[A-Za-z0-9-]{10,}",
    r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    r"[a-z][a-z0-9+.-]*://[^/\s:@]*:[^/\s@]+@",
    r"[Bb]earer (?=[A-Za-z._~+/-]*\d)[A-Za-z0-9._~+/-]{16,}",
    r"(?<![A-Za-z0-9])[0-9a-fA-F]{32,}(?![A-Za-z0-9])",
    # `-u 1000:1000` is a user and group number, not a login.
    r"(?:^|\s)(?:-u|--user)\s+(?!\d+:\d+(?:\s|$))[^\s:]+:(?!\$)\S{4,}",
    # Shapes with no vendor prefix: a UUID, a base32 seed, a Basic header, a chat webhook address.
    r"(?<![0-9A-Za-z])[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}(?![0-9A-Za-z])",
    r"(?<![A-Za-z0-9])(?=(?:[A-Z]*[2-7]){2})[A-Z2-7]{16,}(?![A-Za-z0-9])",
    r"[Bb]asic (?=[A-Za-z0-9+/]*[0-9+/=])[A-Za-z0-9+/]{12,}={0,2}",
    r"hooks\.slack\.com/services/\S{20,}",
    r"discord(?:app)?\.com/api/webhooks/\d+/\S{20,}",
    r"--(?:password|passwd|pwd)[= ]\s*(?=[^\s$]*\d)[^\s$]{4,}",
)))
_LABEL = r"(?:password|passwd|pwd|passphrase|secret|token|api[_ -]?key|access[_ -]?key|private[_ -]?key)"
# In each form the last group is the value; a first group, when there are two, is the name or the words before it.
ASSIGNED = (
    # token = X, api_key: X. X needs a digit.
    re.compile(r"(?i)(" + _LABEL + r"\w*)['\"]?\s*(?:=|:)\s*['\"]?((?=[^\s'\"]*\d)[^\s'\"]{6,})"),
    re.compile(r"(?i)" + _LABEL + r"\w*\s+['\"]((?=[^\s'\"]*\d)[^\s'\"]{6,})['\"]"),
    # token X, with no "is" or "=": X needs two digits and a letter.
    re.compile(r"(?i)" + _LABEL + r"\s+((?=\S*\d\S*\d)(?=\S*[A-Za-z])[^\s'\"]{10,})"),
    # DB_PASSWORD=words-only still counts when the name is written like an environment variable.
    # The secret word must be a whole part of the name: PWDEBUG and KEYCLOAK_URL are not secrets.
    re.compile(r"(?<![A-Za-z0-9_])((?:[A-Z0-9]+_)*(?:PASSWORD|PASSWD|PWD|SECRET|TOKEN|KEY|APIKEY)(?:_[A-Z0-9]+)*)"
               r"=['\"]?([^\s'\"]{6,})"),
    # ...?key=X in an address.
    re.compile(r"(?i)[?&](?:key|api_?key|token|access_token|auth|sig|signature|secret)=([^&\s'\"]{8,})"),
)
# "the password for staging is X". Group 1 is what stands between the label and "is", group 2 the value.
SAID = re.compile(r"(?i)" + _LABEL + r"\b([^.\n]{0,40}?)\b(?:is|was)\s+['\"]?([^\s'\"]{6,})")
# A value after a label counts whatever its shape. Three ways to give one: "the password is X" (also
# "the password for staging is X"), "password=X" or "password: X", and "the token 'X'". X is the last group.
PLAINLY = re.compile(r"(?i)" + _LABEL + r"\b(?:\s+(?:for|to|of|on|in|at|here|there|we use|you need)\b[^.,;:\n]{0,30}?)?"
                     r"\s+(?:is|was)\s+['\"]?([^\s'\"]+)")
GIVEN = re.compile(r"(?i)(?<![A-Za-z0-9])([\w-]*" + _LABEL + r"[\w-]*)['\"]?\s*[=:]\s*['\"]?([^\s'\"]+)")
QUOTED = re.compile(r"(?i)" + _LABEL + r"\b\s+['\"]([^\s'\"]+)['\"]")
LABEL_WORDS = ("password", "passwd", "pwd", "passphrase", "secret", "token", "apikey", "accesskey", "privatekey")
# Ordinary words that say something about a secret instead of giving it: "the password is required",
# "token: rotate it monthly". A word that is not here, after a label, is taken for the value. Nouns that
# are passwords in real life ("admin", "default", "staging") are left out on purpose.
ORDINARY = frozenset("""
    that this these those what which where when whatever there here then than them they their your yours ours
    with without from into onto over under after before between about above below inside outside only also
    just still already always never sometimes often usually currently today again once twice every each some
    none nothing something anything everything somewhere elsewhere everywhere nowhere both either neither more
    less most very really quite much many same different other another such like unlike because since until
    while unless although though whether however therefore plus even ever soon later back away down long short
    being been have does done will would should could must might shall cannot first second last next what's
    likely unlikely probably possibly maybe almost nearly exactly simply basically essentially actually
    typically normally generally automatically manually strictly fully partly completely entirely
    required optional mandatory needed necessary important sensitive insensitive secret private public personal
    shared unique random generated derived created issued minted signed unsigned encrypted unencrypted encoded
    decoded hashed salted stored kept saved held written read loaded fetched pulled injected mounted provided
    supplied passed sent returned given taken used unused reused unset defined undefined configured managed
    handled owned controlled rotated refreshed renewed replaced changed updated reset revoked removed deleted
    dropped gone missing absent present empty blank null invalid valid wrong right correct incorrect expired
    stale fresh current outdated temporary permanent lived limited unlimited scoped bound tied linked checked
    validated verified tested logged masked redacted hidden visible shown printed exposed leaked compromised
    safe unsafe secure insecure weak strong fine okay good enough broken working available unavailable ready
    case time single based level specific wide side free aware dependent independent readable writable opaque
    base64 known unknown documented described listed named called located found placed committed tracked
    ignored excluded included allowed forbidden blocked denied accepted rejected refused expected cached synced
    copied going coming getting supposed meant intended designed considered treated assumed guaranteed
    rotate keep store save don't dont send pass load fetch check change refresh renew generate create copy take
    treat make mask redact hide hash encrypt sign verify validate test print share commit remove delete revoke
    replace update request require expect avoid prefer inject mount export import define configure manage
    handle look find pull push write call wait note remember leave move give tell please
    string number boolean object bytes true false
""".split())

# Words that show a sentence is about the thing, not its value: "token lifetime is 15min".
ABOUT = re.compile(r"(?i)\b(?:hash(?:ing|ed|es)?|field|endpoint|lifetime|length|policy|rotation|expir\w*|format|header|"
                   r"name|file|manager|reset|prompt|form|input|column|type|strength|scheme|algorithm|check|"
                   r"validation|rules?|storage|store|table|page|screen|flow|ttl|timeout|prefix|url|path)\b")
# A name that ends like this holds a setting of the secret, not the secret: TOKEN_TTL=604800.
SETTING = re.compile(r"(?i)(?:ttl|timeout|expiry|expires(?:_in)?|lifetime|length|size|count|limit|url|uri|host|port|"
                     r"path|file|dir|name|endpoint|algorithm|alg|type|header|prefix|enabled|region|debug)$")
# A reference to a value, or a file path, is not the value.
NOT_A_VALUE = re.compile(r"^(?:\$|<|/|process\.env|os\.environ|import\.meta\.env)"
                         r"|^[\w./-]*/[\w.-]+\.[A-Za-z0-9]{1,5}$")
WORD = re.compile(r"[A-Za-z0-9+_=-]{20,}")
SLASHED = re.compile(r"(?<![\w/+.-])[A-Za-z0-9/+]{32,}(?![\w/+.-])")
SECRET_NAME = re.compile(r"(?i)KEY|TOKEN|SECRET|PASS|PWD|CREDENTIAL|AUTH|DSN")
# Environment variables whose name looks secret but which hold a folder or a socket.
NOT_SECRET_ENV = {"PWD", "OLDPWD", "SSH_AUTH_SOCK", "XAUTHORITY"}
ENV_FILES = {".flaskenv", ".npmrc", ".pypirc"}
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


NO_VALUE = {"--new", "--separate"}


def _words(command):
    prefix = _CD.match(command)
    try:
        return shlex.split(command[prefix.end():] if prefix else command)
    except ValueError:
        return []


def _record_flags(words):
    """The flags of a `still-true record` command with their values, or None for another command."""
    if words[:2] != ["still-true", "record"]:
        return None
    given, at = {}, 2
    while at < len(words):
        if words[at] in NO_VALUE:
            at += 1
            continue
        given.setdefault(words[at], []).append(words[at + 1] if at + 1 < len(words) else "")
        at += 2
    return given


def _still_blocked(given):
    # After a failure `--not` is only shown before the command, it does not block.
    if "failure" in given.get("--source", []):
        return []
    return [c.split() for c in given.get("--not", []) if c.split()]


def changes_rule(command):
    """For a command `is_record_command` accepted: (rule ID, commands the new rule would block) when it
    retires or replaces a rule, else None. A retire blocks nothing afterwards."""
    words = _words(command)
    if words[:2] == ["still-true", "retire"] and len(words) > 2:
        return words[2], []
    given = _record_flags(words)
    if not given or "--replaces" not in given:
        return None
    return given["--replaces"][0], _still_blocked(given)


def retires_line(command):
    """(the CLAUDE.md line a record command replaces, commands the new rule would block), or None."""
    given = _record_flags(_words(command))
    if not given or "--retire-line" not in given:
        return None
    return given["--retire-line"][0], _still_blocked(given)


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
            if not (name.startswith(".env") or name.endswith(".env") or name in ENV_FILES):
                continue
            if name.endswith((".example", ".sample", ".template")):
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
    letters = len(re.findall("[A-Za-z]", text))
    if not letters or not re.search(r"\d", text):
        return False
    if re.search("[a-z]", text) and re.search("[A-Z]", text):
        in_words = sum(len(run) for run in re.findall("[a-z]{3,}", text))
        if in_words * 3 < letters:
            return True
    # One case only: letters and digits keep taking turns, and few letters stand in runs long enough to be words.
    turns = len(re.findall(r"(?<=[A-Za-z])\d|(?<=\d)[A-Za-z]", text))
    in_runs = sum(len(run) for run in re.findall("[A-Za-z]{4,}", text))
    return turns >= 4 and in_runs * 2 < letters


def _names_a_secret(name):
    """Whether a label is a whole part of the name: `dbPassword` and `API_TOKEN` yes, `PWDEBUG` and `tokenizer` no."""
    parts = [part.lower() for part in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z]+|\d+", name)]
    whole = set(parts) | {a + b for a, b in zip(parts, parts[1:])}
    return any(label in whole or label + "s" in whole for label in LABEL_WORDS)


def _plain_value(word):
    """Whether the word that follows a label has to be taken for its value. Its shape plays no part: only a
    reference, a path, a word with under four letters and digits or an ordinary word about secrets passes."""
    word = word.rstrip(".,;:!?)")
    # Fewer than four letters and digits: a short word ("the", "set") or a placeholder ("...", "****").
    if len(re.findall("[A-Za-z0-9]", word)) < 4 or NOT_A_VALUE.search(word):
        return False
    low = word.lower()
    return not (low in ORDINARY or all(part in ORDINARY for part in low.split("-")))


def _after_label(text):
    if any(_plain_value(match.group(1)) for match in PLAINLY.finditer(text)):
        return True
    if any(_plain_value(match.group(1)) for match in QUOTED.finditer(text)):
        return True
    for match in GIVEN.finditer(text):
        name = match.group(1)
        if _names_a_secret(name) and not SETTING.search(name) and _plain_value(match.group(2)):
            return True
    return False


def _assigned(text):
    if _after_label(text):
        return True
    for form in ASSIGNED:
        for match in form.finditer(text):
            if NOT_A_VALUE.search(match.group(match.lastindex)):
                continue
            if match.lastindex == 2 and SETTING.search(match.group(1)):
                continue
            return True
    for match in SAID.finditer(text):
        value = match.group(2).rstrip(".,;:")
        if len(value) < 6 or ABOUT.search(match.group(1)) or NOT_A_VALUE.search(value):
            continue
        if re.search(r"\d", value):
            return True
        # No digit: a passphrase of three or more parts, or one with symbols. "read-only" is neither.
        if len(value) >= 8 and (len(re.findall(r"[-_.]", value)) >= 2 or re.search(r"[!@#$%^&*]", value)):
            return True
    return False


def shape_of_secret(text):
    """Why one string looks like a secret by its shape alone, or None."""
    if SHAPES.search(text) or _assigned(text):
        return "it looks like a key, token or password"
    if any(_random_looking(word) for word in WORD.findall(text) + SLASHED.findall(text)):
        return "it holds a long random-looking string"
    return None


def find_secret(texts, root):
    """Return why the texts look secret, or None. The reason never contains the value."""
    joined = "\n".join(t for t in texts if t)
    # The project's own folder can look random (a temp folder, a hash in a checkout path) and is no secret.
    place = os.path.realpath(str(root))
    shown = joined.replace(place, "") if len(place) > 1 else joined
    reason = shape_of_secret(shown)
    if reason:
        return reason
    known = [(k, v) for k, v in os.environ.items() if SECRET_NAME.search(k) and k not in NOT_SECRET_ENV]
    for key, value in known + list(_env_values(root)):
        named = bool(SECRET_NAME.search(key))
        if len(value) < 6 or value.lower() in HARMLESS or (value.isdigit() and not named):
            continue
        # As a whole word: SECRET_KEY=secret must not refuse a rule that says "secrets".
        if not re.search(r"(?<![A-Za-z0-9])" + re.escape(value) + r"(?![A-Za-z0-9])", joined):
            continue
        if named or not _committed(root, value):
            return "it holds a value from .env or the environment"
    return None
