"""Does a shell command run a banned command? Token by token, segment by segment, never substrings."""
import re
import shlex

SEPARATORS = re.compile(r"&&|\|\||[;|&\n()]")
WRAPPERS = {"time", "nice", "nohup", "sudo", "command", "exec", "builtin"}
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


def _unwrap(tokens, depth=0):
    """Yield the token lists that really run, after env, wrappers and `sh -c`."""
    while tokens:
        head = tokens[0]
        if ASSIGNMENT.match(head):
            tokens = tokens[1:]
        elif head == "env":
            tokens = tokens[1:]
            while tokens and (ASSIGNMENT.match(tokens[0]) or tokens[0].startswith("-")):
                tokens = tokens[1:]
        elif head in WRAPPERS:
            tokens = tokens[1:]
            while tokens and tokens[0].startswith("-"):
                tokens = tokens[1:]
        else:
            break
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
    if tokens[0] in RUNNERS and len(tokens) >= 3 and tokens[1] in ("run", "run-script"):
        return ["npm", "run"] + tokens[2:]
    return tokens


def _runs(banned, tokens):
    """The program and subcommand must match in order; later banned flags may sit anywhere after them."""
    banned = _normal(list(banned))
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


def matches(banned_list, command):
    """True when any banned command runs. An unreadable command is allowed."""
    try:
        runs = [run for segment in _segments(command) for run in _unwrap(segment)]
    except ValueError:
        return False
    return any(_runs(banned, run) for banned in banned_list if banned for run in runs)
