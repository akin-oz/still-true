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
    Returns (parts, heredocs, nested). `parts` are the commands between operators, as text, in order; an
    empty one stands where two operators met. `nested` holds the text inside each pair of backticks and
    inside each `$( )` of a double-quoted word: the shell runs those too, and in `parts` only `` or `$()`
    is left where they stood. `heredocs` has one (first, last, open, expands, body) per heredoc: the parts
    of the line that opened it, whether that line ended on a pipe or `&&`, whether the shell expands
    `$( )` in the body, and the body.
    - A heredoc body is data. It is taken out of the command and never split into commands here.
    - `2>&1`, `>&2`, `&>file` and `>|file` are redirections: their `&` and `|` separate nothing.
    - A backslash before a line break joins the two lines, outside quotes and inside double quotes.
    - A backslash before any other character keeps that character from being an operator or a quote.
    - `#` at the start of a word begins a comment that runs to the end of the line.
    Raises ValueError for a quote that is never closed."""
    parts, heredocs, nested, current, quote = [], [], [], "", ""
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
            if quote == '"' and (char == "`" or (command.startswith("$(", i) and not command.startswith("$((", i))):
                stop = command.find("`", i + 1) + 1 if char == "`" else _closing(command, i + 2)
                if stop > 0:
                    nested.append(command[i + 1:stop - 1] if char == "`" else command[i + 2:stop - 1])
                    current, i = current + ("``" if char == "`" else "$()"), stop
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
        if char == "`" and command.find("`", i + 1) != -1:
            stop = command.find("`", i + 1)
            nested.append(command[i + 1:stop])
            current, i = current + "``", stop + 1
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
    return parts, heredocs, nested


def _closing(text, i):
    """Where the `$(` that opened just before `i` ends: the place after its `)`, or 0 when it never closes.
    A `)` inside quotes, after a backslash, in a heredoc body or in a `$( )` further in does not end it."""
    depth, quote, waiting, end = 1, "", [], len(text)
    while i < end:
        char = text[i]
        if char == "\\" and quote != "'":
            i += 2
        elif quote == "'":
            quote, i = ("" if char == "'" else quote), i + 1
        elif text.startswith("$(", i) and not text.startswith("$((", i):
            i = _closing(text, i + 2)
            if not i:
                return 0
        elif quote:
            quote, i = ("" if char == '"' else quote), i + 1
        elif char in "'\"":
            quote, i = char, i + 1
        elif text.startswith("<<<", i):
            i += 3
        elif text.startswith("<<", i):
            word, i, strip, _ = _delimiter(text, i + 2)
            waiting += [(word, strip)] if word else []
        elif char == "\n" and waiting:
            i += 1
            for word, strip in waiting:
                while i < end:
                    stop = text.find("\n", i)
                    line, i = (text[i:], end) if stop == -1 else (text[i:stop], stop + 1)
                    if (line.lstrip("\t") if strip else line) == word:
                        break
            waiting = []
        else:
            depth, i = depth + {"(": 1, ")": -1}.get(char, 0), i + 1
            if not depth:
                return i
    return 0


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
    What stands inside backticks, or inside `$( )` in a double-quoted word, runs as well and is read.
    With `bodies` off nothing of any body, backtick or quoted `$( )` is read: only the commands as typed.
    Raises ValueError for a command that cannot be read."""
    parts, heredocs, nested = _read(command)
    segments = [shlex.split(part) for part in parts if part.strip()]
    if not bodies or depth >= 3:
        return segments
    for inner in nested:
        try:
            segments += _segments(inner, True, depth + 1)
        except ValueError:
            pass                            # not shell that can be read: skipped, the rest is still read
    script = heredocs and any(_takes_its_script_from_input(segment) for segment in segments)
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
          "--filter", "-F", "-C", "--cwd", "--dir", "--prefix", "-w", "--workspace"}
XARGS_VALUED = {"-n", "-I", "-P", "-L", "-s", "-d", "-E", "-a", "-J", "-R", "-S", "--max-args", "--max-procs",
                "--max-lines", "--max-chars", "--delimiter", "--arg-file"}
FIND_RUNS = {"-exec", "-execdir", "-ok", "-okdir"}
PYTHON = re.compile(r"(?:python|pypy)[0-9.]*\Z|py\Z")


# For pnpm `-w` is --workspace-root and takes no value; for npm and npx it names a package.
NOT_VALUED = {"pnpm": {"-w"}}


def _skip_options(tokens, tool=""):
    plain = NOT_VALUED.get(tool, ())
    while tokens and tokens[0].startswith("-"):
        tokens = tokens[2:] if tokens[0] in VALUED and tokens[0] not in plain else tokens[1:]
        if tokens and tokens[0] == "--":
            return tokens[1:]
    return tokens


def _strip_runner(tokens):
    """`uv run X`, `poetry run X`, `npx X`, `python -m X` all run X. Returns the inner command, or None."""
    name = tokens[0].rsplit("/", 1)[-1]
    if name in RUN_WORD:
        rest = _skip_options(tokens[1:], name)
        if rest and rest[0] in RUN_WORD[name]:
            return _skip_options(rest[1:], name) or None
        return None
    if name in DIRECT:
        return _skip_options(tokens[1:], name) or None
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


def _after_options(tokens, valued):
    while tokens and tokens[0].startswith("-") and tokens[0] != "--":
        tokens = tokens[2:] if tokens[0] in valued else tokens[1:]
    return tokens[1:] if tokens[:1] == ["--"] else tokens


def _find_runs(tokens):
    """The commands a `find` starts: what stands between `-exec` (or `-execdir`, `-ok`) and its `;` or `+`."""
    runs, i = [], 1
    while i < len(tokens):
        if tokens[i] in FIND_RUNS:
            end = i + 1
            while end < len(tokens) and tokens[end] not in (";", "+"):
                end += 1
            runs, i = runs + [tokens[i + 1:end]], end
        i += 1
    return [run for run in runs if run]


def _unwrap(tokens, depth=0, typed=False, skip=None):
    """Yield the token lists that really run, after env, wrappers, runners, `sh -c`, `eval`, `xargs` and
    `find -exec`. `eval`, `xargs` and `find` are given too, after what they start, so a ban on one of them
    holds. With `typed` the words stay as typed; without it script forms get one spelling (`_normal`).
    `skip` is asked about each command before it is taken apart: one it accepts is left out whole.
    Raises ValueError when a `sh -c` or `eval` string cannot be read."""
    if skip and skip(tokens):
        return
    while tokens:
        tokens = _peel(tokens)
        inner = _strip_runner(tokens) if tokens else None
        if not inner:
            break
        tokens = inner
    if not tokens:
        return
    name = tokens[0].rsplit("/", 1)[-1]
    if depth < 3:
        script = None
        if name in SHELLS:
            for i, token in enumerate(tokens[1:], 1):
                if token.startswith("-") and "c" in token and i + 1 < len(tokens):
                    script = tokens[i + 1]
                    break
        elif name == "eval" and len(tokens) > 1:
            script = " ".join(tokens[1:])
        if script is not None:
            for inner in _segments(script):
                yield from _unwrap(inner, depth + 1, typed, skip)
            if name in SHELLS:
                return
        if name == "xargs":
            inner = _after_options(tokens[1:], XARGS_VALUED)
            if inner:
                yield from _unwrap(inner, depth + 1, typed, skip)
        if name == "find":
            for inner in _find_runs(tokens):
                yield from _unwrap(inner, depth + 1, typed, skip)
    yield ([name] + tokens[1:]) if typed else _normal(tokens)


def _spelled(tokens):
    """One spelling for a command as typed, to tell whether it is the replacement a rule names: what
    stands in front of it is taken off, options of a runner are dropped (`uv run --frozen X` is
    `uv run X`) and the short form of a script is written out (`pnpm build` is `pnpm run build`).
    The tool stays the one that was typed."""
    tokens = _peel(tokens)
    if not tokens:
        return tokens
    name = tokens[0].rsplit("/", 1)[-1]
    if name in RUN_WORD:
        rest = _skip_options(tokens[1:], name)
        if rest and rest[0] in RUN_WORD[name]:
            return [name, rest[0]] + _skip_options(rest[1:], name)
    if name in DIRECT:
        return [name] + _skip_options(tokens[1:], name)
    if name in RUNNERS:
        normal = _normal([name] + tokens[1:])
        if normal[:2] == ["npm", "run"]:
            return [name] + normal[1:]
    return [name] + tokens[1:]


def _normal(tokens):
    tokens = [tokens[0].rsplit("/", 1)[-1]] + tokens[1:]
    if tokens[0] == "git":
        rest, out = tokens[1:], ["git"]
        while len(rest) >= 2 and rest[0] in ("-C", "-c", "--git-dir", "--work-tree"):
            rest = rest[2:]
        return out + rest
    if tokens[0] in RUNNERS:
        # One spelling for "run the project's script X", whichever tool and form: `pnpm run X`, `yarn X`, `npm test`.
        rest = _skip_options(tokens[1:], tokens[0])
        if tokens[0] == "yarn" and len(rest) >= 3 and rest[0] == "workspace":
            return _normal(["yarn"] + rest[2:])                 # `yarn workspace web X`
        if tokens[0] == "yarn" and rest[:2] == ["workspaces", "foreach"]:
            return _normal(["yarn"] + rest[2:])
        if len(rest) >= 2 and rest[0] in ("run", "run-script"):
            return ["npm", "run"] + _skip_options(rest[1:], tokens[0])
        if rest and tokens[0] == "npm" and rest[0] in NPM_SCRIPT_WORDS:
            return ["npm", "run", NPM_SCRIPT_WORDS[rest[0]]] + rest[1:]
        if (rest and tokens[0] != "npm" and rest[0] not in BUILT_IN and rest[0] not in ("run", "run-script")
                and not (tokens[0] == "bun" and rest[0] in BUN_ONLY)):
            return ["npm", "run"] + rest
    return tokens


def _runs(banned, typed):
    """The program and subcommand must match in order; later banned flags may sit anywhere after them.
    `typed` is one command from `_unwrap(..., typed=True)`. A ban on a script covers every tool that runs
    scripts (`pnpm X` for a ban on `npm run X`). A ban on such a tool alone (`npm`) is a ban on that tool
    as typed, not on the others."""
    banned = next(_unwrap(list(banned)), None) or _normal(list(banned))
    head = [t for t in banned if not t.startswith("-")]
    flags = [t for t in banned if t.startswith("-")]
    tokens = typed if len(head) == 1 and head[0] in RUNNERS else _normal(typed)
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
# Programs that only print, test or look: naming the folder to them changes nothing in it. Left out on
# purpose: readers that an option can make run another program (`bat --pager`, `ag --pager`) or write a
# file (`sort -o`, `uniq IN OUT`, `sed`, `awk`).
NAMES_ONLY = {"echo", "printf", "test", "[", "true", "false", "find", "du", "nl", "od", "cut", "cmp", "basename",
              "dirname", "realpath", "readlink", "md5", "shasum", "sha256sum", "strings", "more", "pwd",
              "which", "type"}
FIND_CHANGES = {"-delete", "-exec", "-execdir", "-ok", "-okdir", "-fprint", "-fprint0", "-fprintf", "-fls"}
# Git subcommands that leave the files of the working folder as they are. `commit` is here: its message may
# name the folder, and a commit changes no file.
GIT_READ = {"log", "show", "diff", "status", "blame", "add", "ls-files", "commit", "ls-tree", "cat-file",
            "check-ignore", "rev-parse", "rev-list", "shortlog"}
GIT_PLAIN_OPTIONS = {"--no-pager", "-P", "--paginate", "--no-optional-locks"}
NOWHERE = {"/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty"}
# A pipe, or a command whose output is put into another command.
FEEDS = re.compile(r"(?<!\|)\|(?!\|)|\$\(|`|<\(")


def _redirections(run):
    """Split one command into its words and the files it writes through a redirection.
    `2>/dev/null` and `2> /dev/null` are one redirection each; `2>&1` writes no file; `< file` reads."""
    words, written, i = [], [], 0
    while i < len(run):
        token = run[i]
        found = REDIRECTION.match(token)
        if not found:
            words.append(token)
            i += 1
            continue
        sign, target = found.group(), token[found.end():]
        if not target and i + 1 < len(run):
            target, i = run[i + 1], i + 1
        i += 1
        reads = "<" in sign and ">" not in sign
        copies = sign.endswith("&") and (target.isdigit() or target == "-")
        if not reads and not copies:
            written.append(target)
    return words, written


def _reads_only(words):
    """Whether a command, given without its redirections, leaves files alone."""
    if not words:
        return True
    if words[0] == "git":
        rest = words[1:]
        while rest and rest[0] in GIT_PLAIN_OPTIONS:
            rest = rest[1:]
        return bool(rest) and rest[0] in GIT_READ
    if words[0] == "find":
        return not any(word in FIND_CHANGES for word in words)
    return words[0] in READ_ONLY or words[0] in NAMES_ONLY


def touches_rules(command):
    """True when a shell command could change files under .still-true/. Reading them, or naming the folder
    in a message, is fine. A command that cannot be read and names the folder counts as a change."""
    if ".still-true" not in command:
        return False
    try:
        runs = [run for segment in _segments(command) for run in _unwrap(segment)]
        parts, heredocs, _ = _read(command)
        for first, last, open_line, _, body in heredocs:
            # A heredoc that names the folder counts, unless everything on its line only passes its input
            # on (`cat > notes.md <<EOF`). A program that runs its input, `python3 - <<EOF`, may change it.
            fed = [run for part in parts[first:last + 1] if part.strip() for run in _unwrap(shlex.split(part))]
            if ".still-true" in body and (open_line or any(run[0] not in PASS_ON for run in fed)):
                return True
    except ValueError:
        return True
    split = [_redirections(run) for run in runs]
    # When one command's output can reach another, a program that prints the folder's name (`echo`, `find`)
    # passes only if nothing in the whole command changes files: `echo .still-true | xargs rm` must not pass.
    fed_on = bool(FEEDS.search(command)) and not all(_reads_only(words) for words, _ in split)
    inside = False
    for words, written in split:
        # A redirection into the folder, one whose target is worked out at run time, or any file written
        # after a `cd` into the folder.
        if any(".still-true" in target or "$" in target or "`" in target or (inside and target not in NOWHERE)
               for target in written):
            return True
        mentions = any(".still-true" in word for word in words)
        if words and words[0] == "cd" and mentions:
            inside = True
            continue
        if (mentions or inside) and not _reads_only(words):
            return True
        if mentions and fed_on and words[0] in NAMES_ONLY:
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
    Paths are as written, joined to any `cd` or `pushd` earlier in the same command; `popd` goes back.
    An unreadable command names nothing."""
    try:
        runs = [run for segment in _segments(command) for run in _unwrap(segment)]
    except ValueError:
        return []
    named, folder, left = [], "", []
    for run in runs:
        if not run or run[0] == "still-true":
            continue
        if run[0] == "cd":
            folder = posixpath.join(folder, run[1]) if len(run) > 1 else folder
            continue
        if run[0] == "pushd":
            left.append(folder)
            folder = posixpath.join(folder, run[1]) if len(run) > 1 and run[1][:1] not in "+-" else folder
            continue
        if run[0] == "popd":
            folder = left.pop() if left else folder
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
    `instead` is the command the rule says to use: a command that starts with it, in any spelling of the
    same command (`_spelled`), is let through even when it wraps the banned one (`uv run X` for a ban on X).
    That holds one level down too: inside `sh -c`, `eval`, `xargs` and `find -exec`.
    One exception: when the banned command itself starts with the replacement ("never `git push --force`,
    use `git push`"), a command that is the banned one as typed is not let through. A replacement that
    the ban covers as well ("never `docker compose up`, use `docker compose up -d`") still runs."""
    try:
        segments = _segments(command)
    except ValueError:
        return False
    try:
        allowed = _spelled(shlex.split(instead)) if instead else []
    except ValueError:
        allowed = []
    # The bans the replacement does not fall under by itself: only these can be hidden behind it.
    stricter = [banned for banned in banned_list if banned and allowed and not _runs(banned, allowed)]

    def is_the_replacement(tokens):
        spelled = _spelled(tokens) if allowed else []
        return (bool(allowed) and spelled[:len(allowed)] == allowed
                and not any(_runs(banned, spelled) for banned in stricter))

    for segment in segments:
        try:
            runs = list(_unwrap(segment, typed=True, skip=is_the_replacement))
        except ValueError:
            continue                        # a `sh -c` or `eval` string the shell could not read either
        if any(_runs(banned, run) for run in runs for banned in banned_list if banned):
            return True
    return False
