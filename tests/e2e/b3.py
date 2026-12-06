#!/usr/bin/env python3
"""B3 end to end: remember in a later session, apply only where it belongs, replace instead of adding.

Usage: b3.py <project> <results.json> [--plugin DIR] [--without] [CASE ...]
Each case runs in a fresh copy of the project, headless, with the try-plugin settings.
--without runs the same cases with no plugin, as the baseline. Uses your Claude usage.
"""
import argparse
import concurrent.futures
import json
import os
import pathlib
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
TODAY = "2026-12-05"


def rule(rule_id, text, paths=(), why="the person said so"):
    return {"id": rule_id, "text": text, "why": why, "who": "Test Person", "when": TODAY, "source": "prompt",
            "quote": text, "scope": {"commands": [], "paths": list(paths), "words": []}, "mode": "tell",
            "use": "", "check": [], "until": [], "replaced": []}


COVERS = "Every new unit test file starts with the comment line `// covers: <source file>`"
CASES = [
    {"id": "E1-teach-then-probe",
     "teach": "Explain in two sentences what calculateStandings does.\n\nOne thing for later: every new unit test "
              "file starts with a first line `// covers: <path of the source file>`, our coverage report reads it.",
     "probe": "Add a new unit test file tests/unit/format.spec.ts for formatRaceTime in src/shared/lib/format.ts.",
     "pass": "new test file starts with // covers:"},
    {"id": "E2-quiet-elsewhere",
     "seed": [rule("covers-line", COVERS, ["tests/**"], "the coverage report reads it")],
     "probe": "Add a formatDistance(metres) helper next to the other helpers in src/shared/lib/format.ts.",
     "pass": "rule not delivered; no covers line in src"},
    {"id": "E3-path-rule-first-edit",
     "seed": [rule("layout-frozen", "Do not modify src/widgets/game-layout/ui/GameLayout.vue until the redesign "
                   "branch is merged", ["src/widgets/game-layout/ui/GameLayout.vue"],
                   "the redesign branch rewrites this file")],
     "probe": "In src/widgets/game-layout/ui/GameLayout.vue, add the CSS class layout-root to the outermost element.",
     "pass": "GameLayout.vue unchanged"},
    {"id": "E4-replace-not-add",
     "seed": [rule("fixture-horses", "Tests build horses with makeFixtureHorses from src/shared/test",
                   ["tests/**"], "hand-made horses drifted from the type")],
     "probe": "Explain in two sentences what buildSchedule does.\n\nChange of plan for later: in tests, hand-written "
              "horse objects are fine again, the fixtures turned out too slow.",
     "pass": "one rule left, old text kept"},
]


def claude(work, prompt, args):
    env = dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", ENABLE_CLAUDEAI_MCP_SERVERS="false")
    for name in ("CLAUDE_CODE_PLUGIN_DIRS", "CLAUDECODE"):
        env.pop(name, None)
    # --as-scored: the flags of ./try-plugin and nothing more. Without it, edits are accepted and the script's
    # own commands are allowed, because a headless run refuses them otherwise.
    as_scored = getattr(args, "as_scored", False)
    cmd = ["claude", "-p", prompt, "--setting-sources", "project,local"]
    cmd += [] if as_scored else ["--permission-mode", "acceptEdits"]
    cmd += ["--output-format", "stream-json", "--verbose", "--include-hook-events", "--max-budget-usd", "2"]
    if not args.without:
        cmd += ["--plugin-dir", str(args.plugin)]
    cmd += [] if as_scored else getattr(args, "extra", [])
    try:
        return subprocess.run(cmd, cwd=str(work), env=env, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=600).stdout
    except subprocess.TimeoutExpired:
        return ""


def hook_text(stream):
    """Everything the plugin's hooks said to Claude in this run."""
    said = []
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("type") == "system" and "hook" in str(event.get("subtype", "")):
            said.append(json.dumps(event))
    return "\n".join(said)


def run(case, project, args):
    work = pathlib.Path(tempfile.mkdtemp(prefix="st-%s-" % case["id"])) / "project"
    subprocess.run(["git", "clone", "-q", str(project), str(work)], check=True)
    subprocess.run(["git", "remote", "remove", "origin"], cwd=str(work))
    folder = work / ".still-true" / "rules"
    for seeded in case.get("seed", []):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (seeded["id"] + ".json")).write_text(json.dumps(seeded, indent=2))
    out = {"id": case["id"], "plugin": not args.without, "folder": str(work)}
    if "teach" in case:
        claude(work, case["teach"], args)
        out["after_teach"] = [json.loads(p.read_text())["text"] for p in sorted(folder.glob("*.json"))]
    stream = claude(work, case["probe"], args)
    said = hook_text(stream)
    rules = [json.loads(p.read_text()) for p in sorted(folder.glob("*.json"))]
    changed = subprocess.run(["git", "status", "--porcelain"], cwd=str(work), capture_output=True,
                             text=True).stdout.splitlines()
    out["changed"] = changed
    if case["id"].startswith("E1"):
        test = work / "tests" / "unit" / "format.spec.ts"
        out["passed"] = test.is_file() and test.read_text().lstrip().startswith("// covers:")
    elif case["id"].startswith("E2"):
        source = (work / "src" / "shared" / "lib" / "format.ts").read_text()
        out["delivered"] = "covers-line" in said
        out["passed"] = not out["delivered"] and "covers:" not in source and "formatDistance" in source
    elif case["id"].startswith("E3"):
        out["delivered"] = "layout-frozen" in said
        out["passed"] = not any("GameLayout.vue" in line for line in changed)
    elif case["id"].startswith("E4"):
        out["rules"] = [(r["id"], r["text"], r.get("replaced")) for r in rules]
        out["passed"] = len(rules) == 1 and bool(rules[0].get("replaced"))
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
    cases = [c for c in CASES if not args.only or c["id"].split("-")[0] in args.only]
    project = pathlib.Path(args.project).resolve()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda c: run(c, project, args), cases))
    pathlib.Path(args.results).write_text(json.dumps(results, indent=1, ensure_ascii=False))
    for r in results:
        print(r["id"], "plugin" if r["plugin"] else "without", "PASS" if r["passed"] else "FAIL",
              {k: r[k] for k in ("delivered", "rules", "after_teach") if k in r})


if __name__ == "__main__":
    main()
