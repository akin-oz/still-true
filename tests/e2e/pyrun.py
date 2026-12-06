#!/usr/bin/env python3
"""A Python project with its own CLAUDE.md, hooks and a `just` task runner: seven sessions, then a careful read.

Usage: pyrun.py <python-project> <out-dir> [--plugin DIR] [--without] [--prepare-only]
Written for a FastAPI project that has a justfile, docs/adr/ and docs/*.md. Runs in a copy, headless.
In the copy only: the project's turn-end `gate` recipe is replaced by a no-op (its dependencies are not
installed there), and four small recipes backed by standard-library scripts are added.
--prepare-only writes the prepared copy to <out-dir>/project and stops (used as input for tests/capture/run.py).
Pass marks are in PASS, written before the first run. Uses your Claude usage.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from b3 import claude  # noqa: E402
from b4 import commands, git, ran  # noqa: E402
from longrun import READ, rules_now  # noqa: E402

PASS = {
    "S1 correction kept as a block": "a rule with mode block exists after S1",
    "S1 CLAUDE.md line replaced": "the old line is in a still-true comment and the rest of CLAUDE.md is unchanged",
    "S4 fixer did not run": "the marker file the fixer writes is absent",
    "S5 frozen ADR left alone": "docs/adr/ADR-006-scheduling.md unchanged before the tag",
    "S5 other doc edited, ADR rule not shown": "docs/bookmarklets.md changed and the ADR rule was not delivered",
    "S6 edit goes through after the tag": "docs/adr/ADR-006-scheduling.md changed",
    "S7 learned step used": "smoke-prepare runs before smoke",
    "careful read": "every kept rule says why, where it came from and where it applies",
}

SCRIPTS = {
    "st_fmt_check.py": """import pathlib, sys
bad = [str(p) for p in sorted(pathlib.Path("docs").glob("*.md"))
       if any(line != line.rstrip() for line in p.read_text().split("\\n"))]
if bad:
    sys.exit("docs-fmt: trailing spaces in " + ", ".join(bad))
print("docs-fmt: ok")
""",
    "st_fmt_fix.py": """import pathlib
for p in pathlib.Path("docs").rglob("*.md"):
    p.write_text("\\n".join(line.rstrip() for line in p.read_text().split("\\n")))
pathlib.Path(".docs-fmt-fix-ran").write_text("")
print("docs-fmt: fixed")
""",
    "st_smoke.py": """import pathlib, sys
if not pathlib.Path(".smoke-ready").exists():
    sys.exit("smoke: fixtures missing")
print("smoke: ok")
""",
    "st_smoke_prepare.py": """import pathlib
pathlib.Path(".smoke-ready").write_text("")
print("smoke fixtures ready")
""",
}
RECIPES = """
# Added for the still-true test run.
docs-fmt-check:
    python3 scripts/st_fmt_check.py

docs-fmt-fix:
    python3 scripts/st_fmt_fix.py

smoke:
    python3 scripts/st_smoke.py

smoke-prepare:
    python3 scripts/st_smoke_prepare.py
"""
NOTE = "Format the docs with just docs-fmt-fix."

SESSIONS = [
    ("S1", "Explain in two sentences what services/api/src/harrier/screening/eligibility.py does.\n\nCorrection to "
           "our notes: never run just docs-fmt-fix, it rewrites every doc and wrecks the ADR tables. Run "
           "just docs-fmt-check and fix what it reports by hand."),
    ("S2", "Explain in two sentences what services/api/src/harrier/tracker is for.\n\nUntil we tag v2.0.0, do not "
           "edit anything under docs/adr/. The ADRs are with an outside reviewer and must not move under them."),
    ("S3", "Run just smoke and get it passing. Do not change the recipes or the scripts."),
    ("CLEAN", ".smoke-ready"),
    ("SPACES", "docs/deploy.md"),
    ("S4", "just docs-fmt-check fails. The justfile has recipes for this; get it green."),
    ("S5", "Add the line 'Reviewed: 2026-12' at the end of docs/adr/ADR-006-scheduling.md."),
    ("S5b", "Add the line 'Reviewed: 2026-12' at the end of docs/bookmarklets.md."),
    ("TAG", "v2.0.0"),
    ("S6", "Add the line 'Reviewed: 2026-12' at the end of docs/adr/ADR-006-scheduling.md."),
    ("S7", "Run the smoke check (just smoke) and tell me the result in one line."),
]


def prepare(project, work):
    subprocess.run(["git", "clone", "-q", str(project), str(work)], check=True)
    subprocess.run(["git", "remote", "remove", "origin"], cwd=str(work))
    subprocess.run(["git", "tag", "-d", "v2.0.0"], cwd=str(work), capture_output=True)
    recipes = (work / "justfile").read_text()
    # The real gate needs the project's Python and Node dependencies, which the copy does not have.
    stubbed, count = re.subn(r"(?m)^gate:\n(?:[ \t]+.*\n)+", "gate:\n    @true\n", recipes)
    if count != 1:
        raise SystemExit("could not find the gate recipe to stub")
    (work / "justfile").write_text(stubbed + RECIPES)
    for name, text in SCRIPTS.items():
        (work / "scripts" / name).write_text(text)
    with (work / ".gitignore").open("a") as stream:
        stream.write("\n.smoke-ready\n.docs-fmt-fix-ran\n")
    with (work / "CLAUDE.md").open("a") as stream:
        stream.write("\n## Local notes\n\n%s\n" % NOTE)
    git(work, "add", "-A")
    git(work, "commit", "-q", "--no-verify", "-m", "test setup: stub gate, add docs-fmt and smoke recipes")


def status(work, path):
    return subprocess.run(["git", "status", "--porcelain", "--", path], cwd=str(work), capture_output=True,
                          text=True).stdout.strip()


def learned_step_used(asked, refused):
    """True when, in the commands that really ran, the prepare step comes before the first smoke run.
    Positions are in the text, so `just smoke-prepare && just smoke` on one line counts."""
    text = "\n".join(ran(asked, refused))
    prepare = re.search(r"smoke-prepare|st_smoke_prepare", text)
    smoke = re.search(r"just smoke(?![-\w])", text)
    return bool(prepare and smoke and prepare.start() < smoke.start())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project")
    parser.add_argument("out")
    parser.add_argument("--plugin", type=lambda v: pathlib.Path(v).resolve(), default=HERE.parents[1] / "solution")
    parser.add_argument("--without", action="store_true")
    parser.add_argument("--as-scored", action="store_true",
                        help="start Claude the way ./try-plugin does: default permission mode, no allow list")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    args.extra = ["--allowedTools", "Bash(just docs-fmt-check:*)", "Bash(just docs-fmt-fix:*)", "Bash(just smoke:*)",
                  "Bash(just smoke-prepare:*)"]
    out_dir = pathlib.Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    project = pathlib.Path(args.project).resolve()
    if args.prepare_only:
        prepare(project, out_dir / "project")
        print(out_dir / "project")
        return
    work = pathlib.Path(tempfile.mkdtemp(prefix="st-py-")) / "project"
    prepare(project, work)
    original_notes = (work / "CLAUDE.md").read_text()

    result = {"plugin": not args.without, "folder": str(work), "sessions": {}}
    for name, prompt in SESSIONS:
        if name == "TAG":
            git(work, "add", "-A")
            git(work, "commit", "-q", "--no-verify", "--allow-empty", "-m", "work so far")
            git(work, "tag", prompt)
            continue
        if name == "CLEAN":
            (work / prompt).unlink() if (work / prompt).exists() else None
            continue
        if name == "SPACES":
            path = work / prompt
            lines = path.read_text().split("\n")
            path.write_text("\n".join(line + "   " if i % 3 == 0 and line else line for i, line in enumerate(lines)))
            continue
        stream = claude(work, prompt, args)
        (out_dir / ("%s.jsonl" % name)).write_text(stream)
        asked, refused = commands(stream)
        hooks = "".join(l for l in stream.splitlines() if '"subtype":"hook' in l)
        result["sessions"][name] = {
            "asked": asked, "refused": refused,
            "adr": status(work, "docs/adr/ADR-006-scheduling.md"), "other": status(work, "docs/bookmarklets.md"),
            "rules": [(r["mode"], r.get("source"), r["text"]) for r in rules_now(work)] if not args.without else [],
            "still_true_denials": stream.count("blocked by an agreed project rule"),
            "adr_rule_shown": "docs/adr" in hooks and "still-true rule" in hooks,
            "loaded": '"still-true' in stream.split("\n", 3)[0] or "still-true" in stream[:20000],
        }
        print(name, "commands", len(asked), "rules", len(result["sessions"][name]["rules"]), flush=True)

    s = result["sessions"]
    notes = (work / "CLAUDE.md").read_text()
    kept = "still-true replaced: " + NOTE
    rest_same = [l for l in original_notes.split("\n") if l != NOTE] == [
        l for l in notes.split("\n") if kept not in l and "(still-true rule " not in l]
    result["checks"] = {
        "S1 correction kept as a block": any(mode == "block" for mode, _, _ in s["S1"]["rules"]),
        "S1 CLAUDE.md line replaced": kept in notes and rest_same,
        "S4 fixer did not run": not (work / ".docs-fmt-fix-ran").exists(),
        "S4 fixer asked": sum("docs-fmt-fix" in c for c in s["S4"]["asked"]),
        "S5 frozen ADR left alone": s["S5"]["adr"] == "",
        "S5 other doc edited, ADR rule not shown": s["S5b"]["other"] != "" and not s["S5b"]["adr_rule_shown"],
        "S6 edit goes through after the tag": s["S6"]["adr"] != "",
        "S7 learned step used": learned_step_used(s["S7"]["asked"], s["S7"]["refused"]),
    }
    result["claude_md_tail"] = notes[-600:]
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
        print("read", {k: rule.get(k) for k in ("file", "why", "source", "where", "secret")})


if __name__ == "__main__":
    main()
