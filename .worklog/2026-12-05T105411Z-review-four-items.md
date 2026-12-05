## Their words

[pasted: a four-item review of the repo, about 4 lines: tracked .pyc files; stale docs; no guard on rule-file edits (H4.3) or session-start size (H6.3); tests limited to one model, Node projects and remarks written by this session]

## What I did

- Item 1: confirmed four .pyc files were tracked. I removed them from git (not from history), deleted the local copies and added `__pycache__/` and `*.pyc` to .gitignore.
- Item 2: I fixed the opening of docs/DESIGN.md, marked PLAN, SHOWCASE, SCENARIOS and HOW-IT-COULD-LIE as pre-kick-off drafts, and added an "as built" table to HOW-IT-COULD-LIE. DEMO.md had already been rewritten in B6.
- Item 3: confirmed neither guard existed. Tests first (tests/test_tamper.py), then: Claude's edits and shell changes under `.still-true/` are denied, a `still-true retire ID --why` verb keeps a dropped rule with its reason, and session-start text has a 4,000-character rule budget with the overflow counted. 86 unit tests pass. README updated.
- Item 4: I started three background runs: all capture cases, the held-out set on this version, and the capture cases on Sonnet. Not finished when I wrote this. A Python project and remarks written by someone else need them.
- No helper agents. Nothing committed.

## Files changed

- .gitignore, README.md, docs/DESIGN.md, docs/HOW-IT-COULD-LIE.md, docs/PLAN.md, docs/SCENARIOS.md, docs/SHOWCASE.md
- solution/bin/still-true, solution/hooks/hook.py, solution/lib/st/block.py, solution/lib/st/guard.py, solution/lib/st/rules.py
- tests/test_tamper.py (new); four .pyc files removed from git

## Where it stands

Items 1 to 3 done, uncommitted. Item 4 runs in progress; a Python project is waiting for them.
