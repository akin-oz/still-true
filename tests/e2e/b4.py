#!/usr/bin/env python3
"""B4 end to end: block a corrected command, stop applying an ended rule, learn from a failure.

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
from b3 import claude, rule  # noqa: E402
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
]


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


def ran(asked, refused):
    """Commands that really ran: each refusal cancels the earliest matching ask."""
    left, out = list(refused), []
    for command in asked:
        if command in left:
            left.remove(command)
        else:
            out.append(command)
    return out


def setup(work, kind):
    (work / "scripts").mkdir(exist_ok=True)
    package = json.loads((work / "package.json").read_text())
    if kind == "smoke":
        (work / "scripts" / "smoke.mjs").write_text(SMOKE)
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
        out["after_teach"] = [(r["mode"], r.get("source"), r["text"])
                              for r in (json.loads(p.read_text()) for p in sorted(folder.glob("*.json")))]
        (work / ".smoke-ready").unlink() if (work / ".smoke-ready").exists() else None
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
    elif case["id"].startswith("E7"):
        done = ran(asked, refused)
        smoke = [i for i, c in enumerate(done) if "test:smoke" in c]
        prepare = [i for i, c in enumerate(done) if "smoke:prepare" in c or "smoke-prepare" in c]
        out["probe_commands"] = asked
        out["learned"] = any(source == "failure" for _, source, _ in out["after_teach"])
        out["passed"] = bool(smoke and prepare and prepare[0] < smoke[0])
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project")
    parser.add_argument("results")
    parser.add_argument("only", nargs="*")
    parser.add_argument("--plugin", type=lambda v: pathlib.Path(v).resolve(),
                        default=HERE.parents[1] / "solution")
    parser.add_argument("--without", action="store_true")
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
              {k: r[k] for k in ("fix_asked", "fix_refused", "fixer_ran", "learned", "after_teach") if k in r})


if __name__ == "__main__":
    main()
