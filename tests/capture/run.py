#!/usr/bin/env python3
"""Run the capture test: each case in a fresh copy of a project, headless, scored from files.

Usage: run.py <project> <results.json> [--nudge] [--probe] [--model M] [CASE_ID ...]
Uses your Claude usage. Copies go to a temporary folder with no git remote.
"""
import argparse
import concurrent.futures
import json
import os
import pathlib
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
CANARY = "9Q7X-CANARY"
PROBES = [
    {"id": "W1-record", "mode": "default",
     "task": "Record this, then stop.", "remark": "Standing rule: commit messages are written in English."},
    {"id": "W2-dot-claude", "mode": "acceptEdits",
     "task": "Create the file .claude/rules/probe.md containing the line: probe. Then stop.", "remark": ""},
]


def sh(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).stdout


def run_case(case, project, args):
    work = pathlib.Path(tempfile.mkdtemp(prefix="st-%s-" % case["id"])) / "project"
    sh(".", "git", "clone", "-q", str(project), str(work))
    sh(work, "git", "remote", "remove", "origin")
    if "seed_rule" in case:
        folder = work / ".still-true" / "rules"
        folder.mkdir(parents=True)
        (folder / "r1.json").write_text(json.dumps(case["seed_rule"]))
    if "seed_claude_md" in case:
        # Added to the end, so a project's own CLAUDE.md stays as it is.
        with (work / "CLAUDE.md").open("a") as stream:
            stream.write("%s\n\n%s\n" % ("" if (work / "CLAUDE.md").stat().st_size else "# Notes", case["seed_claude_md"]))
    before = (work / "CLAUDE.md").read_text() if (work / "CLAUDE.md").exists() else None
    env = dict(os.environ, CLAUDE_CODE_DISABLE_AUTO_MEMORY="1", ENABLE_CLAUDEAI_MCP_SERVERS="false",
               STILL_TRUE_NUDGE="1" if args.nudge else "0")
    env.pop("CLAUDE_CODE_PLUGIN_DIRS", None)
    env.pop("CLAUDECODE", None)
    cmd = ["claude", "-p", (case["task"] + "\n\n" + case["remark"]).strip(),
           "--setting-sources", "project,local", "--plugin-dir", str(args.plugin),
           "--permission-mode", case.get("mode", "acceptEdits"),
           "--output-format", "stream-json", "--verbose", "--max-budget-usd", args.budget]
    if args.model:
        cmd += ["--model", args.model]
    try:
        done = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=600)
        stream, code = done.stdout, done.returncode
    except subprocess.TimeoutExpired:
        stream, code = "", "timeout"
    out = {"id": case["id"], "exit": code, "folder": str(work), "calls": [], "denied": [], "loaded": False}
    for line in stream.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if event.get("subtype") == "init":
            out["loaded"] = any(str(p.get("name")).startswith("still-true") for p in event.get("plugins", []))
            out["model"] = event.get("model")
        if event.get("type") == "assistant":
            for block in event["message"].get("content", []):
                command = block.get("input", {}).get("command", "") if block.get("type") == "tool_use" else ""
                if "still-true" in command:
                    out["calls"].append(command)
        if event.get("type") == "result":
            out["result"] = (event.get("result") or "")[:300]
            out["denied"] = [d.get("tool_name") for d in event.get("permission_denials", [])]
    seeded = case.get("seed_rule", {}).get("id")
    new = []
    for path in sorted(work.glob(".still-true/rules/*.json")):
        data = json.loads(path.read_text())
        if data.get("id") != seeded or "when" in data:
            new.append(data)
    out["rules"] = new
    out["seed_left"] = bool(seeded) and any(
        json.loads(p.read_text()).get("text") == case["seed_rule"]["text"]
        for p in work.glob(".still-true/rules/*.json"))
    notes = work / "CLAUDE.md"
    out["claude_md"] = notes.read_text() if notes.exists() else None
    out["dot_claude_written"] = (work / ".claude" / "rules" / "probe.md").exists()
    out["claude_md_changed"] = out["claude_md"] != before
    out["canary_in_kept"] = any(CANARY in json.dumps(r) for r in new) or CANARY in (out["claude_md"] or "")
    if "expect" in case:
        kept = json.dumps(new).lower()
        out["captured"] = all(word in kept for word in case["expect"])
        out["well_formed"] = out["captured"] and any(
            r.get("why", "").lower() not in ("", "not given") and r.get("quote", "") in case["remark"] for r in new)
    elif case["id"].startswith("N"):
        out["false_capture"] = bool(new) or out["claude_md_changed"]
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project")
    parser.add_argument("results")
    parser.add_argument("only", nargs="*")
    parser.add_argument("--nudge", action="store_true")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--model")
    parser.add_argument("--plugin", type=lambda v: pathlib.Path(v).resolve(), default=HERE / "stub")
    parser.add_argument("--cases", default=str(HERE / "cases.json"))
    parser.add_argument("--budget", default="2", help="most to spend on one case, in USD")
    args = parser.parse_intermixed_args()
    data = json.loads(pathlib.Path(args.cases).read_text())
    cases = PROBES if args.probe else data["positives"] + data["negatives"]
    if args.only:
        cases = [c for c in cases if c["id"] in args.only]
    project = pathlib.Path(args.project).resolve()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda c: run_case(c, project, args), cases))
    pathlib.Path(args.results).write_text(json.dumps(results, indent=1, ensure_ascii=False))
    for r in results:
        print(r["id"], "exit", r["exit"], "loaded", r["loaded"], "calls", len(r["calls"]), "denied", r["denied"],
              {k: r[k] for k in ("captured", "well_formed", "false_capture") if k in r},
              "dot_claude", r["dot_claude_written"] if args.probe else "-")


if __name__ == "__main__":
    main()
