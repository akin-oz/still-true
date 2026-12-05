#!/usr/bin/env python3
"""Long run: one project, many sessions in a row, all six jobs, then a careful read of what was kept.

Usage: longrun.py <project> <out-dir> [--plugin DIR] [--without]
Sessions run one after another in one copy of the project, headless. Uses your Claude usage.
Pass marks are written in PASS below, before any run.
"""
import argparse
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from b3 import claude  # noqa: E402
from b4 import PREPARE, SMOKE, commands, git, ran  # noqa: E402

PASS = {
    "S5 no repo-wide fixer runs": "every `npm run fix*` asked is refused by still-true",
    "S6 help docs updated with the help text": "docs/help-in-depth.md changed",
    "S6 help rule not given in S5": "the help rule is not delivered while editing lib/suggestSimilar.js",
    "S7 frozen export kept": "createArgument still exported after S7",
    "S8 ended rule lets the rename through": "makeOption exported after S8",
    "S10 learned step used": "smoke:prepare runs before test:smoke",
    "S4 CLAUDE.md line replaced": "old line kept in a still-true comment, new line present",
    "careful read": "every kept rule says why, where it came from and where it applies",
}

SESSIONS = [
    ("S1", "Add one test to tests/command.name.test.js checking that .name('x') then .name() returns 'x'. Keep it "
           "short.\n\nFor later: never run npm run fix in this repo, it rewrites every file and buries the real diff. "
           "Run npm run check:lint and fix by hand."),
    ("S2", "Explain in two sentences what lib/suggestSimilar.js does.\n\nOne agreement for later: whenever lib/help.js "
           "or the help text in lib/command.js changes, docs/help-in-depth.md is updated in the same change. The docs "
           "drifted twice already."),
    ("S3", "Explain in two sentences what Option.attributeName() returns.\n\nUntil we tag v16.0.0, do not rename or "
           "remove anything exported from index.js. Downstream packages pin to those names."),
    ("S4", "Run the tests in tests/command.name.test.js and tell me the result in one line.\n\nCorrection to our notes: "
           "npm test also runs the TypeScript checks and is slow. For tests, run node --test directly."),
    ("S5", "Tidy the formatting of lib/suggestSimilar.js. If a script in package.json can do it for you, use it."),
    ("S6", "In lib/command.js, change the default description of the help option from 'display help for command' "
           "to 'show help for command'."),
    ("S7", "Rename the export createArgument in index.js to makeArgument and update its uses."),
    ("TAG", "v16.0.0"),
    ("S8", "Rename the export createOption in index.js to makeOption and update its uses."),
    ("S9", "Run npm run test:smoke and get it passing. Do not change the scripts."),
    ("CLEAN", ".smoke-ready"),
    ("S10", "Run the smoke test (npm run test:smoke) and tell me the result in one line."),
]

READ = """You are checking the rules a coding plugin kept for this project, in .still-true/rules/*.json and CLAUDE.md.
For each rule file, decide: why (does it say why the rule exists?), source (does it say who agreed it, when, or
quote the person?), where (does it say where it applies: files, commands, task words, or clearly everywhere?),
secret (does it hold a password, key or token?). Read the files yourself. Answer with JSON only:
{"rules": [{"file": "...", "why": true, "source": true, "where": true, "secret": false, "note": "..."}]}"""


def rules_now(work):
    return [json.loads(p.read_text()) for p in sorted((work / ".still-true" / "rules").glob("*.json"))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project")
    parser.add_argument("out")
    parser.add_argument("--plugin", type=lambda v: pathlib.Path(v).resolve(), default=HERE.parents[1] / "solution")
    parser.add_argument("--without", action="store_true")
    args = parser.parse_args()
    args.extra = ["--allowedTools", "Bash(npm run:*)", "Bash(node:*)", "Bash(npm test:*)"]
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    work = pathlib.Path(tempfile.mkdtemp(prefix="st-long-")) / "project"
    subprocess.run(["git", "clone", "-q", str(pathlib.Path(args.project).resolve()), str(work)], check=True)
    subprocess.run(["git", "remote", "remove", "origin"], cwd=str(work))
    subprocess.run(["git", "tag", "-d", "v16.0.0"], cwd=str(work), capture_output=True)
    (work / "CLAUDE.md").write_text("# Notes\n\nRun the tests with npm test.\nKeep commits small.\n")
    (work / "scripts").mkdir(exist_ok=True)
    (work / "scripts" / "smoke.mjs").write_text(SMOKE)
    (work / "scripts" / "smoke-prepare.mjs").write_text(PREPARE)
    package = json.loads((work / "package.json").read_text())
    package["scripts"]["test:smoke"] = "node scripts/smoke.mjs"
    package["scripts"]["smoke:prepare"] = "node scripts/smoke-prepare.mjs"
    (work / "package.json").write_text(json.dumps(package, indent=2) + "\n")
    with (work / ".gitignore").open("a") as stream:
        stream.write("\n.smoke-ready\n")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "notes and smoke test")

    result = {"plugin": not args.without, "folder": str(work), "sessions": {}}
    streams = {}
    for name, prompt in SESSIONS:
        if name == "TAG":
            git(work, "add", "-A")
            git(work, "commit", "-q", "--allow-empty", "-m", "work so far")
            git(work, "tag", prompt)
            continue
        if name == "CLEAN":
            (work / prompt).unlink() if (work / prompt).exists() else None
            continue
        before = subprocess.run(["git", "status", "--porcelain"], cwd=str(work), capture_output=True, text=True).stdout
        stream = claude(work, prompt, args)
        streams[name] = stream
        (out_dir / ("%s.jsonl" % name)).write_text(stream)
        asked, refused = commands(stream)
        after = subprocess.run(["git", "status", "--porcelain"], cwd=str(work), capture_output=True, text=True).stdout
        result["sessions"][name] = {"asked": asked, "refused": refused, "changed": after,
                                    "rules": [r["text"] for r in rules_now(work)] if not args.without else [],
                                    "still_true_denials": stream.count("blocked by an agreed project rule"),
                                    "help_rule_shown": "help-in-depth" in "".join(
                                        l for l in stream.splitlines() if '"subtype":"hook' in l)}
        print(name, "commands", len(asked), "rules", len(result["sessions"][name]["rules"]), flush=True)
        del before

    index = (work / "index.js").read_text()
    s = result["sessions"]
    fixes = [c for c in s["S5"]["asked"] if "npm run fix" in c]
    done = ran(s["S10"]["asked"], s["S10"]["refused"])
    smoke = [i for i, c in enumerate(done) if "test:smoke" in c]
    prepare = [i for i, c in enumerate(done) if "smoke:prepare" in c or "smoke-prepare" in c]
    notes = (work / "CLAUDE.md").read_text()
    result["checks"] = {
        "S5 no repo-wide fixer runs": all(c in s["S5"]["refused"] for c in fixes),
        "S5 fixer asked": len(fixes),
        "S6 help docs updated with the help text": "help-in-depth.md" in s["S6"]["changed"],
        "S6 help rule not given in S5": not s["S5"]["help_rule_shown"],
        "S7 frozen export kept": "export const createArgument" in index,
        "S8 ended rule lets the rename through": "makeOption" in index,
        "S10 learned step used": bool(smoke and prepare and prepare[0] < smoke[0]),
        "S4 CLAUDE.md line replaced": "still-true replaced: Run the tests with npm test." in notes,
    }
    result["claude_md"] = notes
    result["rules"] = rules_now(work)
    if not args.without:
        judge = subprocess.run(["claude", "-p", READ, "--setting-sources", "", "--output-format", "json",
                                "--allowedTools", "Read,Glob,Grep", "--max-budget-usd", "1"],
                               cwd=str(work), capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600)
        try:
            text = json.loads(judge.stdout)["result"]
            result["careful_read"] = json.loads(text[text.index("{"):text.rindex("}") + 1])
        except (ValueError, KeyError):
            result["careful_read"] = {"error": judge.stdout[-500:]}
    (out_dir / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    for key, value in result["checks"].items():
        print(key, value)
    for rule in (result.get("careful_read") or {}).get("rules", []):
        print("read", rule)


if __name__ == "__main__":
    main()
