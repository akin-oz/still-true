"""Does a shell command run a banned command? Token by token, segment by segment, never substrings."""
import posixpath
import re
import shlex

SEPARATORS = re.compile(r"&&|\|\||[;|&\n()]")
# `>`, `>>`, `<`, `2>`, `>&`, `<&`, `>|`, `&>` and `&>>`: the whole operator, without its target.
REDIRECTION = re.compile(r"\d*(?:&>>?|>>?[&|]?|<[&>]?)")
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


def _delimiter(command, i):
    """The word after `<<`: (the word without its quotes, where it ends, whether `<<-` strips tabs,
    whether the shell expands the body, which it does unless a part of the word is quoted)."""
    strip, expands = command.startswith("-", i), True
    i += strip
    while i < len(command) and command[i] in " \t":
        i += 1
    word = ""
    while i < len(command) and command[i] not in " \t\n;&|()<>":
        char = command[i]
        if char in "'\"":
            end = command.find(char, i + 1)
            if end == -1:
                return "", i, strip, False
            word, i, expands = word + command[i + 1:end], end + 1, False
        elif char == "\\" and i + 1 < len(command):
            word, i, expands = word + command[i + 1], i + 2, False
        else:
            word, i = word + char, i + 1
    return word, i, strip, expands


def _read(command):
    """Read a command line the way the shell does, as far as this plugin needs it.
    Returns (parts, heredocs). `parts` are the commands between operators, as text, in order; an empty
    one stands where two operators met. `heredocs` has one (first, last, open, expands, body) per heredoc:
    the parts of the line that opened it, whether that line ended on a pipe or `&&`, whether the shell
    expands `$( )` in the body, and the body.
    - A heredoc body is data. It is taken out of the command and never split into commands here.
    - `2>&1`, `>&2`, `&>file` and `>|file` are redirections: their `&` and `|` separate nothing.
    - A backslash before a line break joins the two lines, outside quotes and inside double quotes.
    - A backslash before any other character keeps that character from being an operator or a quote.
    - `#` at the start of a word begins a comment that runs to the end of the line.
    Raises ValueError for a quote that is never closed."""
    parts, heredocs, current, quote = [], [], "", ""
    waiting, line_start, arithmetic, after_pipe = [], 0, 0, False
    i, end = 0, len(command)
    while i < end:
        char = command[i]
        if quote:
            if char == "\\" and quote == '"' and i + 1 < end:
                if command[i + 1] != "\n":
                    current += command[i:i + 2]
                i += 2
                continue
            current += char
            if char == quote:
                quote = ""
            i += 1
            continue
        if char == "\\":
            if i + 1 < end and command[i + 1] != "\n":
                current += command[i:i + 2]
            i += 2
            continue
        if char in "'\"":
            quote, current, i = char, current + char, i + 1
            continue
        if char == "#" and (not current or current[-1] in " \t"):
            stop = command.find("\n", i)
            i = end if stop == -1 else stop
            continue
        if char == "<" and command.startswith("<<<", i):
            current, i = current + " <<< ", i + 3
            continue
        if char == "<" and command.startswith("<<", i) and not arithmetic:
            word, after, strip, expands = _delimiter(command, i + 2)
            if word:
                waiting.append((word, strip, expands))
                current, i = current + " ", after
                continue
        if char in "<>" or command.startswith("&>", i):
            # One redirection, with the `&` or `|` that is part of it. Digits right before it are its
            # file descriptor (`2>file`); any other word ends here (`lint:fix>out.log`).
            found, digits = REDIRECTION.match(command, i), len(current) - len(current.rstrip("0123456789"))
            if current[:len(current) - digits][-1:] not in ("", " ", "\t") or (digits and char == "&"):
                current += " "
            current, i = current + found.group(), found.end()
            continue
        if char == "\n":
            after_pipe = after_pipe and not current.strip()
            parts.append(current)
            current, i = "", i + 1
            for word, strip, expands in waiting:
                body = []
                while i < end:
                    stop = command.find("\n", i)
                    line = command[i:] if stop == -1 else command[i:stop]
                    i = end if stop == -1 else stop + 1
                    if (line.lstrip("\t") if strip else line) == word:
                        break
                    body.append(line)
                heredocs.append((line_start, len(parts) - 1, after_pipe, expands, "\n".join(body)))
            waiting, line_start, after_pipe = [], len(parts), False
            continue
        found = SEPARATORS.match(command, i)
        if found:
            if command.startswith("((", i):
                arithmetic += 1
            elif arithmetic and command.startswith("))", i):
                arithmetic -= 1
            after_pipe = found.group() in ("|", "||", "&&")
            parts.append(current)
            current, i = "", found.end()
            continue
        current, i = current + char, i + 1
    if quote:
        raise ValueError("unclosed quote")
    parts.append(current)
    return parts, heredocs


# Shells that run what they are fed when they are started without a script of their own.
INPUT_SHELLS = SHELLS | {"ksh", "mksh", "ash", "fish", "csh", "tcsh"}


def _takes_its_script_from_input(tokens):
    """True when a command starts a shell without a script of its own: `bash`, `sh -s`, `sudo -u x bash -e`,
    `docker exec -i web sh`, `su - deploy`, `sudo -i`, `source /dev/stdin`. What that shell is fed, a
    heredoc for one, is then the script it runs. A word that names a shell counts wherever it stands, so
    that a wrapper this reader does not know cannot hide it. A shell given `-c` or a script file reads
    its input as data."""
    for at, token in enumerate(tokens):
        name, rest, plain = token.rsplit("/", 1)[-1], tokens[at + 1:], []
        if name in ("source", ".") and rest[:1] in (["/dev/stdin"], ["/dev/fd/0"]):
            return True
        if name == "sudo" and any(word in ("-s", "-i", "--shell", "--login") for word in rest):
            return True
        if name not in INPUT_SHELLS and name != "su":
            continue
        while rest:
            if rest[0] in ("-o", "+o") or REDIRECTION.fullmatch(rest[0]):
                rest = rest[2:]
            elif REDIRECTION.match(rest[0]):
                rest = rest[1:]
            else:
                plain, rest = plain + [rest[0]], rest[1:]
        if any(word.startswith("-") and not word.startswith("--") and "c" in word for word in plain):
            continue
        if name == "su" or "-s" in plain or all(word.startswith(("-", "+")) for word in plain):
            return True
    return False


def _substitutions(text):
    """What stands inside each `$( ... )` of a text."""
    found, i = [], text.find("$(")
    while i != -1:
        depth, j = 1, i + 2
        while j < len(text) and depth:
            depth += {"(": 1, ")": -1}.get(text[j], 0)
            j += 1
        found.append(text[i + 2:j] if depth else text[i + 2:j - 1])
        i = text.find("$(", j)
    return found


def _segments(command, bodies=True, depth=0):
    """The commands of a command line, each as its list of words. A heredoc body is data and is left out,
    but for the two ways a body does run:
    - the command line starts a shell that takes its script from its input (`bash <<EOF`,
      `cat <<EOF | sh`): the body is a script and its commands are read;
    - the delimiter is not quoted: the shell runs each `$( ... )` in the body, so those are read.
    With `bodies` off nothing of any body is read. Raises ValueError for a command that cannot be read."""
    parts, heredocs = _read(command)
    segments = [shlex.split(part) for part in parts if part.strip()]
    if not (bodies and heredocs and depth < 3):
        return segments
    script = any(_takes_its_script_from_input(segment) for segment in segments)
    for _, _, _, expands, body in heredocs:
        if script:
            segments += _segments(body, True, depth + 1)
        elif expands:
            for inner in _substitutions(body):
                try:
                    segments += _segments(inner, True, depth + 1)
                except ValueError:
                    pass                    # prose such as `$(it's`: skipped, the rest is still read
    return segments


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
    Unlike `programs`, nothing after the first word is ever returned, so an option value cannot be,
    and no heredoc body is read, not even one that is fed to a shell."""
    try:
        segments = _segments(command, bodies=False)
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
        parts, heredocs = _read(command)
        for first, last, open_line, _, body in heredocs:
            # A heredoc that names the folder counts, unless everything on its line only passes its input
            # on (`cat > notes.md <<EOF`). A program that runs its input, `python3 - <<EOF`, may change it.
            fed = [run for part in parts[first:last + 1] if part.strip() for run in _unwrap(shlex.split(part))]
            if ".still-true" in body and (open_line or any(run[0] not in PASS_ON for run in fed)):
                return True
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
PASS_ON = READERS | {"tee"}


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
            redirect = REDIRECTION.match(token)
            if redirect and ">" in redirect.group():
                token, target = token[redirect.end():], True
                if redirect.group().endswith("&") and (token.isdigit() or token == "-"):
                    target = False          # `2>&1`, `>&2`, `2>&-`: another output, not a file
                    continue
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
