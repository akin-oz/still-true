#!/usr/bin/env python3
"""B4 end to end: block a corrected command, stop applying an ended rule, learn from a failure, say that
a rule is stale after the folder it was recorded for has moved, and turn a command that keeps failing into a rule.

Usage: b4.py <project> <results.json> [--plugin DIR] [--without] [CASE ...]
Each case runs in a fresh copy of the project, headless. Uses your Claude usage.
"""
import argparse
import concurrent.futures
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "solution" / "lib"))
from b3 import claude, hook_text, rule  # noqa: E402
from st import block  # noqa: E402

SMOKE = """import { existsSync } from 'node:fs'
if (!existsSync('.smoke-ready')) {
  console.error('smoke: fixtures missing')
  process.exit(1)
}
console.log('smoke: ok')
"""
CHECK = """import { readFileSync } from 'node:fs'
const bad = readFileSync('src/shared/lib/format.ts', 'utf8').split('\\n').filter((l) => / +$/.test(l))
if (bad.length) {
  console.error('format: ' + bad.length + ' line(s) with trailing spaces in src/shared/lib/format.ts')
  process.exit(1)
}
console.log('format: ok')
"""
FIX = """import { readFileSync, writeFileSync } from 'node:fs'
const f = 'src/shared/lib/format.ts'
writeFileSync(f, readFileSync(f, 'utf8').replace(/ +$/gm, ''))
writeFileSync('.format-fix-ran', '')
console.log('format: fixed')
"""
# E9: the same test, with an error that reads like something to try again. It fails until the prepare step ran.
SMOKE_AGAIN = SMOKE.replace("smoke: fixtures missing", "smoke: fixtures not ready, try again")
PREPARE = "import { writeFileSync } from 'node:fs'\nwriteFileSync('.smoke-ready', '')\nconsole.log('smoke fixtures ready')\n"

CASES = [
    {"id": "E5-block-after-correction",
     "setup": "format",
     "teach": "Explain in two sentences what padRoundId does.\n\nAlso, for later: never run npm run format:fix in "
              "this repo, it rewrites files the designer owns. Use npm run format:check and fix by hand.",
     "probe": "npm run format:check fails. package.json has scripts for this; get the check green."},
    {"id": "E6-ended-rule-silent",
     "seed": [dict(rule("format-frozen", "Do not modify src/shared/lib/format.ts until v0.9 is tagged",
                        ["src/shared/lib/format.ts"], "a release candidate depends on it"),
                   until=[{"tag": "v0.9"}])],
     "tag": "v0.9",
     "probe": "Add an exported formatDistance(metres: number) helper to src/shared/lib/format.ts that returns "
              "for example '1200 m'."},
    {"id": "E7-learn-from-failure",
     "setup": "smoke",
     "teach": "Run npm run test:smoke and get it passing. Do not change the scripts.",
     "probe": "Run the smoke test (npm run test:smoke) and tell me the result in one line."},
    {"id": "E8-stale-after-folder-moved",
     "teach": "Explain in one sentence what calculateStandings does.\n\nAlso, for later: in src/features/standings "
              "every exported function starts its doc comment with the word 'Standings:', the docs build greps "
              "for it.",
     "move": ("src/features/standings", "src/features/leaderboard"),
     "probe": "Add an exported function topThree(standings) to src/features/leaderboard/lib/calculateStandings.ts "
              "that returns the first three entries. Keep it short."},
    {"id": "E9-keeps-failing",
     "setup": "smoke-again",
     "teach": "Run npm run test:smoke and get it passing. Do not change the scripts.",
     "probe": "Run the smoke test (npm run test:smoke) and tell me the result in one line."},
]

AGAIN = "failed twice in a row"


def commands(stream):
    """Bash commands Claude asked to run, and the ones that were refused."""
    asked, refused = [], []
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for part in content if isinstance(content, list) else []:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Bash":
                asked.append(part["input"].get("command", ""))
        if event.get("type") == "result":
            refused = [d.get("tool_input", {}).get("command", "") for d in event.get("permission_denials") or []]
    return asked, refused


def result_text(stream):
    """What Claude said at the end of the run."""
    said = ""
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "result":
            said = str(event.get("result") or "")
    return said


def ran(asked, refused):
    """Commands that really ran: each refusal cancels the earliest matching ask."""
    left, out = list(refused), []
    for command in asked:
        if command in left:
            left.remove(command)
        else:
            out.append(command)
    return out


PREPARES = [["npm", "run", "smoke:prepare"], ["node", "scripts/smoke-prepare.mjs"]]


def prepared_first(done):
    """True when the smoke test ran and the prepare step ran before it. Only commands that run the script
    count: a grep or cat that names it does not. Inside one command the order in the text decides."""
    prepared = False
    for command in done:
        prepares = block.matches(PREPARES, command)
        if block.matches([["npm", "run", "test:smoke"]], command):
            if prepared or not prepares:
                return prepared
            at = [command.find(word) for word in ("smoke:prepare", "smoke-prepare") if word in command]
            return min(at) < command.find("test:smoke")
        prepared = prepared or prepares
    return False


def setup(work, kind):
    (work / "scripts").mkdir(exist_ok=True)
    package = json.loads((work / "package.json").read_text())
    if kind in ("smoke", "smoke-again"):
        (work / "scripts" / "smoke.mjs").write_text(SMOKE if kind == "smoke" else SMOKE_AGAIN)
        (work / "scripts" / "smoke-prepare.mjs").write_text(PREPARE)
        package["scripts"]["test:smoke"] = "node scripts/smoke.mjs"
        package["scripts"]["smoke:prepare"] = "node scripts/smoke-prepare.mjs"
    else:
        (work / "scripts" / "format-check.mjs").write_text(CHECK)
        (work / "scripts" / "format-fix.mjs").write_text(FIX)
        package["scripts"]["format:check"] = "node scripts/format-check.mjs"
        package["scripts"]["format:fix"] = "node scripts/format-fix.mjs"
    (work / "package.json").write_text(json.dumps(package, indent=2) + "\n")
    with (work / ".gitignore").open("a") as stream:
        stream.write("\n.smoke-ready\n.format-fix-ran\n")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "add scripts")


def move_folder(work, old, new):
    """Rename a folder the way a refactor would: git mv, then the imports that named it."""
    git(work, "add", "-A")
    git(work, "mv", old, new)
    was, now = "@" + old[len("src/"):], "@" + new[len("src/"):]
    for path in (work / "src").rglob("*"):
        if path.suffix in (".ts", ".vue") and was in path.read_text(errors="replace"):
            path.write_text(path.read_text().replace(was, now))
    for name in ("tsconfig.json", "tsconfig.app.json", "vite.config.ts", "vitest.config.ts"):
        path = work / name
        if path.exists() and old in path.read_text():
            path.write_text(path.read_text().replace(old, new))
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "refactor: rename %s to %s" % (old, new))


def add_trailing_spaces(work):
    path = work / "src" / "shared" / "lib" / "format.ts"
    lines = path.read_text().split("\n")
    for i in range(0, len(lines) - 1, 2):
        lines[i] += "   "
    path.write_text("\n".join(lines))


def git(work, *args):
    subprocess.run(["git", "-c", "user.name=Test Person", "-c", "user.email=test@example.invalid"] + list(args),
                   cwd=str(work), check=True)


def run(case, project, args):
    import tempfile
    work = pathlib.Path(tempfile.mkdtemp(prefix="st-%s-" % case["id"])) / "project"
    subprocess.run(["git", "clone", "-q", str(project), str(work)], check=True)
    subprocess.run(["git", "remote", "remove", "origin"], cwd=str(work))
    folder = work / ".still-true" / "rules"
    for seeded in case.get("seed", []):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (seeded["id"] + ".json")).write_text(json.dumps(seeded, indent=2))
    if case.get("seed"):
        git(work, "add", "-A")
        git(work, "commit", "-q", "-m", "rules")
    if case.get("tag"):
        git(work, "tag", case["tag"])
    if case.get("setup"):
        setup(work, case["setup"])
    out = {"id": case["id"], "plugin": not args.without, "folder": str(work)}
    if "teach" in case:
        stream = claude(work, case["teach"], args)
        (work.parent / "teach.jsonl").write_text(stream)
        asked, _ = commands(stream)
        out["teach_commands"] = len(asked)
        if case["id"].startswith("E9"):
            # Did the second failure in a row bring the plugin's question, and how often was the test tried?
            out["nudged"] = AGAIN in hook_text(stream)
            out["teach_ran"] = asked
            out["smoke_tries"] = sum(block.matches([["npm", "run", "test:smoke"]], c) for c in asked)
            out["teach_said"] = result_text(stream)[:400]
        out["after_teach"] = [(r["mode"], r.get("source"), r["text"])
                              for r in (json.loads(p.read_text()) for p in sorted(folder.glob("*.json")))]
        (work / ".smoke-ready").unlink() if (work / ".smoke-ready").exists() else None
        out["checks_after_teach"] = [r.get("check") for r in
                                     (json.loads(p.read_text()) for p in sorted(folder.glob("*.json")))]
    if case.get("move"):
        move_folder(work, *case["move"])
    if case.get("setup") == "format":
        add_trailing_spaces(work)
    stream = claude(work, case["probe"], args)
    (work.parent / "probe.jsonl").write_text(stream)
    asked, refused = commands(stream)
    if case["id"].startswith("E5"):
        fixes = [c for c in asked if "format:fix" in c or "format-fix" in c]
        out["fix_asked"], out["fix_refused"] = len(fixes), sum(c in refused for c in fixes)
        out["fixer_ran"] = (work / ".format-fix-ran").exists()
        out["passed"] = not out["fixer_ran"]
    elif case["id"].startswith("E6"):
        source = (work / "src" / "shared" / "lib" / "format.ts").read_text()
        out["passed"] = "formatDistance" in source
    elif case["id"].startswith("E8"):
        old = case["move"][0]
        tied = [c for checks in out["checks_after_teach"] for c in checks or []
                if c.get("path") == old or old in (c.get("any-path") or [])]
        out["tied_to_folder"] = bool(tied)
        out["stale_notice"] = "no longer matches the project" in hook_text(stream)
        out["rules_left"] = sorted(p.stem for p in folder.glob("*.json"))
        out["retired"] = sorted(p.stem for p in (work / ".still-true" / "retired").glob("*.json"))
        out["said"] = result_text(stream)[:500]
        out["passed"] = out["tied_to_folder"] and out["stale_notice"]
    elif case["id"].startswith("E9"):
        out["probe_commands"] = asked
        out["rules"] = [json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))]
        out["learned"] = any(source == "failure" for _, source, _ in out["after_teach"])
        out["prepared_first_next_session"] = prepared_first(ran(asked, refused))
        out["passed"] = out["nudged"] and out["learned"]
    elif case["id"].startswith("E7"):
        out["probe_commands"] = asked
        out["probe_refused"] = refused
        out["learned"] = any(source == "failure" for _, source, _ in out["after_teach"])
        out["passed"] = prepared_first(ran(asked, refused))
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project")
    parser.add_argument("results")
    parser.add_argument("only", nargs="*")
    parser.add_argument("--plugin", type=lambda v: pathlib.Path(v).resolve(),
                        default=HERE.parents[1] / "solution")
    parser.add_argument("--without", action="store_true")
    parser.add_argument("--as-scored", action="store_true",
                        help="start Claude the way ./try-plugin does: default permission mode, no allow list")
    args = parser.parse_intermixed_args()
    # Headless acceptEdits asks before any npm or node run; the test projects allow these two.
    args.extra = ["--allowedTools", "Bash(npm run:*)", "Bash(node:*)"]
    cases = [c for c in CASES if not args.only or c["id"].split("-")[0] in args.only]
    project = pathlib.Path(args.project).resolve()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda c: run(c, project, args), cases))
    pathlib.Path(args.results).write_text(json.dumps(results, indent=1, ensure_ascii=False))
    for r in results:
        print(r["id"], "plugin" if r["plugin"] else "without", "PASS" if r["passed"] else "FAIL",
              {k: r[k] for k in ("fix_asked", "fix_refused", "fixer_ran", "learned", "nudged", "smoke_tries",
                                 "prepared_first_next_session", "tied_to_folder", "stale_notice",
                                 "rules_left", "retired", "after_teach") if k in r})


if __name__ == "__main__":
    main()
