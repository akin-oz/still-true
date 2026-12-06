"""Does a shell command run a banned command? Token by token, segment by segment, never substrings."""
import posixpath
import re
import shlex

SEPARATORS = re.compile(r"&&|\|\||[;|&\n()]")
WRAPPERS = {"time", "nice", "nohup", "sudo", "command", "exec", "builtin"}
# Words the shell puts in front of a command that still runs: `then X`, `do X`, `! X`, `{ X`.
KEYWORDS = {"if", "then", "else", "elif", "while", "until", "do", "!", "{"}
TIMEOUTS = {"timeout", "gtimeout"}
TIMEOUT_VALUED = {"-s", "--signal", "-k", "--kill-after"}
# After pnpm, yarn or bun these are the tool's own subcommands, not a script of the project.
BUILT_IN = {"install", "i", "add", "remove", "rm", "uninstall", "un", "update", "up", "upgrade", "link", "unlink",
            "exec", "dlx", "x", "init", "create", "publish", "pack", "audit", "outdated", "list", "ls", "why",
            "store", "cache", "config", "set", "get", "env", "rebuild", "prune", "dedupe", "import", "patch",
            "setup", "login", "logout", "whoami", "root", "bin", "info", "view", "version", "help", "pm",
            "workspace", "workspaces", "global", "repl"}
BUN_ONLY = {"test", "build"}
NPM_SCRIPT_WORDS = {"test": "test", "t": "test", "tst": "test", "start": "start", "stop": "stop",
                    "restart": "restart"}
SHELLS = {"sh", "bash", "zsh", "dash"}
RUNNERS = {"npm", "pnpm", "yarn", "bun"}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=")


def _segments(command):
    """Split on operators outside quotes. Raises ValueError for a command shlex cannot read."""
    parts, current, quote = [], "", ""
    i = 0
    while i < len(command):
        char = command[i]
        if quote:
            current += char
            if char == quote:
                quote = ""
            elif char == "\\" and quote == '"' and i + 1 < len(command):
                current, i = current + command[i + 1], i + 1
        elif char in "'\"":
            quote, current = char, current + char
        else:
            found = SEPARATORS.match(command, i)
            if found:
                parts.append(current)
                current, i = "", found.end()
                continue
            current += char
        i += 1
    if quote:
        raise ValueError("unclosed quote")
    parts.append(current)
    return [shlex.split(part) for part in parts if part.strip()]


RUN_WORD = {"uv": ("run",), "poetry": ("run",), "pipenv": ("run",), "pdm": ("run",), "hatch": ("run",),
            "rye": ("run",), "pnpm": ("exec", "dlx"), "yarn": ("exec", "dlx"), "npm": ("exec",)}
DIRECT = {"npx", "bunx", "pipx", "uvx"}
# Options of those runners that take a value, so the value is not read as the program.
VALUED = {"--with", "--python", "-p", "--project", "--directory", "--extra", "--group", "--env-file", "--package",
          "--filter", "-C", "--cwd"}
PYTHON = re.compile(r"(?:python|pypy)[0-9.]*\Z|py\Z")


def _skip_options(tokens):
    while tokens and tokens[0].startswith("-"):
        tokens = tokens[2:] if tokens[0] in VALUED else tokens[1:]
        if tokens and tokens[0] == "--":
            return tokens[1:]
    return tokens


def _strip_runner(tokens):
    """`uv run X`, `poetry run X`, `npx X`, `python -m X` all run X. Returns the inner command, or None."""
    name = tokens[0].rsplit("/", 1)[-1]
    if name in RUN_WORD:
        rest = _skip_options(tokens[1:])
        if rest and rest[0] in RUN_WORD[name]:
            return _skip_options(rest[1:]) or None
        return None
    if name in DIRECT:
        return _skip_options(tokens[1:]) or None
    if PYTHON.match(name):
        rest = tokens[1:]
        while rest and rest[0].startswith("-") and rest[0] not in ("-m", "-c"):
            rest = rest[1:]
        if len(rest) >= 2 and rest[0] == "-m":
            return rest[1:]
    return None


def _peel(tokens):
    """Take off what stands in front of a command without changing which command runs: shell keywords,
    `VAR=x`, `env`, `time` and the like, and `timeout 60`. Runners such as `uv run` are left on."""
    while tokens:
        head = tokens[0]
        if ASSIGNMENT.match(head) or head in KEYWORDS:
            tokens = tokens[1:]
        elif head == "env":
            tokens = tokens[1:]
            while tokens and (ASSIGNMENT.match(tokens[0]) or tokens[0].startswith("-")):
                tokens = tokens[1:]
        elif head in WRAPPERS:
            tokens = tokens[1:]
            while tokens and tokens[0].startswith("-"):
                tokens = tokens[1:]
        elif head.rsplit("/", 1)[-1] in TIMEOUTS:
            tokens = tokens[1:]
            while tokens and tokens[0].startswith("-"):
                tokens = tokens[2:] if tokens[0] in TIMEOUT_VALUED else tokens[1:]
            tokens = tokens[1:]  # the duration
        else:
            break
    return tokens


def _unwrap(tokens, depth=0):
    """Yield the token lists that really run, after env, wrappers, runners and `sh -c`."""
    while tokens:
        tokens = _peel(tokens)
        inner = _strip_runner(tokens) if tokens else None
        if not inner:
            break
        tokens = inner
    if not tokens:
        return
    if tokens[0].rsplit("/", 1)[-1] in SHELLS and depth < 3:
        for i, token in enumerate(tokens[1:], 1):
            if token.startswith("-") and "c" in token and i + 1 < len(tokens):
                for inner in _segments(tokens[i + 1]):
                    yield from _unwrap(inner, depth + 1)
                return
    yield _normal(tokens)


def _normal(tokens):
    tokens = [tokens[0].rsplit("/", 1)[-1]] + tokens[1:]
    if tokens[0] == "git":
        rest, out = tokens[1:], ["git"]
        while len(rest) >= 2 and rest[0] in ("-C", "-c", "--git-dir", "--work-tree"):
            rest = rest[2:]
        return out + rest
    if tokens[0] in RUNNERS:
        # One spelling for "run the project's script X", whichever tool and form: `pnpm run X`, `yarn X`, `npm test`.
        rest = _skip_options(tokens[1:])
        if len(rest) >= 2 and rest[0] in ("run", "run-script"):
            return ["npm", "run"] + rest[1:]
        if rest and tokens[0] == "npm" and rest[0] in NPM_SCRIPT_WORDS:
            return ["npm", "run", NPM_SCRIPT_WORDS[rest[0]]] + rest[1:]
        if (rest and tokens[0] != "npm" and rest[0] not in BUILT_IN and rest[0] not in ("run", "run-script")
                and not (tokens[0] == "bun" and rest[0] in BUN_ONLY)):
            return ["npm", "run"] + rest
    return tokens


def _runs(banned, tokens):
    """The program and subcommand must match in order; later banned flags may sit anywhere after them."""
    banned = next(_unwrap(list(banned)), None) or _normal(list(banned))
    head = [t for t in banned if not t.startswith("-")]
    flags = [t for t in banned if t.startswith("-")]
    words = [t for t in tokens if not t.startswith("-")]
    if words[:len(head)] != head:
        return False
    return all(flag in tokens for flag in flags)


LOOKUPS = {"grep", "rg", "ag", "test", "[", "diff", "cmp", "find", "ls", "cat", "head", "tail", "wc", "stat",
           "file", "which", "type", "still-true", "echo", "printf", "true", "false"}
SAFE_NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{0,30}")


def programs(command):
    """Names of the programs a command runs, lookups left out. Only names, never arguments."""
    try:
        runs = [run for segment in _segments(command) for run in _unwrap(segment)]
    except ValueError:
        return []
    return [run[0] for run in runs if run[0] not in LOOKUPS and SAFE_NAME.fullmatch(run[0])]


def typed_programs(command):
    """The first word of each part of a command, as typed: `uv` for `uv run X`, `npx` for `npx X`.
    Unlike `programs`, nothing after the first word is ever returned, so an option value cannot be."""
    try:
        segments = _segments(command)
    except ValueError:
        return []
    names = [_as_typed(segment)[0] for segment in segments if _as_typed(segment)]
    return [name for name in names if name not in LOOKUPS and name != "cd" and SAFE_NAME.fullmatch(name)]


READ_ONLY = {"cat", "ls", "head", "tail", "grep", "rg", "jq", "wc", "stat", "file", "less", "tree", "diff",
             "still-true"}
GIT_READ = {"log", "show", "diff", "status", "blame", "add", "ls-files"}


def _reads_only(run):
    if run[0] == "git":
        return len(run) > 1 and run[1] in GIT_READ
    return run[0] in READ_ONLY and not any(">" in token for token in run)


def touches_rules(command):
    """True when a shell command could change files under .still-true/. Reading them is fine."""
    if ".still-true" not in command:
        return False
    try:
        runs = [run for segment in _segments(command) for run in _unwrap(segment)]
    except ValueError:
        return True
    inside = False
    for run in runs:
        mentions = any(".still-true" in token for token in run)
        if run[0] == "cd" and mentions:
            inside = True
            continue
        if (mentions or inside) and not _reads_only(run):
            return True
    return False


READERS = READ_ONLY | LOOKUPS | {"od", "sort", "uniq", "cut", "awk", "nl", "xxd", "hexdump", "md5", "shasum",
                                  "sha256sum", "du", "realpath", "basename", "dirname", "readlink", "more",
                                  "strings", "pwd", "bat"}
GIT_CHANGES = {"checkout", "restore", "rm", "mv", "apply", "reset", "clean", "stash", "merge", "revert",
               "cherry-pick", "am"}
REDIRECT = re.compile(r"\d*>>?\|?")


def _changes_files(run):
    program = run[0].rsplit("/", 1)[-1]
    if program == "git":
        return len(run) > 1 and run[1] in GIT_CHANGES
    if program == "sed":
        return any(token.startswith("-i") or token == "--in-place" for token in run[1:])
    if program == "find":
        return any(token in ("-delete", "-exec", "-execdir") for token in run[1:])
    return program not in READERS


def files_named(command):
    """Each word of a shell command that could be a file, as (path, could the command change it).
    Paths are as written, joined to any `cd` earlier in the same command. An unreadable command names nothing."""
    try:
        runs = [run for segment in _segments(command) for run in _unwrap(segment)]
    except ValueError:
        return []
    named, folder = [], ""
    for run in runs:
        if not run or run[0] == "still-true":
            continue
        if run[0] == "cd":
            folder = posixpath.join(folder, run[1]) if len(run) > 1 else folder
            continue
        changes, target = _changes_files(run), False
        for token in run[1:]:
            redirect = REDIRECT.match(token)
            if redirect:
                token, target = token[redirect.end():], True
                if not token:
                    continue
            elif token.startswith("-"):
                if "=" not in token:
                    continue
                token = token.split("=", 1)[1]
            if token and not token.startswith("<") and not re.search(r"\s", token):
                named.append((posixpath.join(folder, token), changes or target))
            target = False
    return named


def _as_typed(tokens):
    while tokens and ASSIGNMENT.match(tokens[0]):
        tokens = tokens[1:]
    return tokens


def matches(banned_list, command, instead=""):
    """True when any banned command runs. An unreadable command is allowed.
    `instead` is the command the rule says to use: a part of the command line that starts with it,
    as typed, is let through even when it wraps the banned command (`uv run X` for a ban on X)."""
    try:
        segments = _segments(command)
        allowed = shlex.split(instead) if instead else []
    except ValueError:
        try:
            segments, allowed = _segments(command), []
        except ValueError:
            return False
    for segment in segments:
        if allowed and _peel(segment)[:len(allowed)] == allowed:
            continue
        if any(_runs(banned, run) for run in _unwrap(segment) for banned in banned_list if banned):
            return True
    return False
