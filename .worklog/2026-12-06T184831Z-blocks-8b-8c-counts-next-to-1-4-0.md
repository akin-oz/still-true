## Their words

```
Block 8b. No change under solution/.
1. Collect the results of last runs. For anything that didn't finish, say why.
2. Put every count in docs/DESIGN.md with date, version and model, next to the acceptEdits
   numbers of 1.4.0, with a named cause for each difference. Update README "How it was tested"
   and "Not tested". Raw counts only.
3. A failure decides what happens next, by this rule:
   - Install fails, a hook crashes, or a secret or a command argument is kept: tell me first.
     It is the only reason to lift the freeze (a fix, version 1.5.1, rerun of the runs it touches),
     and it must be done by 13:30.
   - Anything else: one line in README "What it does not do" if a user would run into it. No fix.
4. docs/DEMO.md numbers beat: the real counts from this run, plus one line on the other two
   projects: harrier (a real Python + TypeScript project with its own long CLAUDE.md) and
   commander.js (the long run, on a project I didn't write).
5. README, where commander.js is first named: say it is a third-party open-source project (MIT),
   run on a local clone, with nothing sent upstream. Name the three test projects and why each
   one: furlong (my small TypeScript app), commander.js (code I didn't write), harrier (Python,
   just, uv, a generated CLAUDE.md of 546 lines).
6. ./check, commit, push.
Block 8c: the end-to-end scripts on 1.5.0 with edits accepted, run the way the 1.4.0 pass ran them
(--permission-mode acceptEdits plus the allow list, not --as-scored).
No change under solution/.
1. b3, b4 (E9 included), longrun, pyrun: once each, with the plugin, in the background.
2. Put the counts next to the 1.4.0 pass in the README and DESIGN, raw, with a cause for each
   difference. Keep the --as-scored table as it is.
3. If E9 still never asks the repeated-failure question, the extension row in the README must say
   the question has been seen only in unit tests.
4. Same freeze rule: a hook crash, a failed install, or a kept secret or argument, tell me first.
   Anything else gets a README line.
./check, commit, push.
```

## What I did

No helper agents ran. Nothing under `solution/` changed.

- The four scripts I had started at 21:41 (before their interrupt) all finished by 21:45. None was cut short; I did not start them again.
- Results as the scripts printed them, one run each, with the plugin, edits accepted and the allow list, claude-fable-5-2:
  - `b3.py`: 4 of 4 cases passed.
  - `b4.py`: 4 of 5. E5 to E8 passed. E9 failed: the question for a repeated failure was not asked, the rule from the failure was recorded, the next session ran the prepare step first.
  - `longrun.py`: all 7 session checks true, 5 rules. The careful read passed the 5 rule files and marked `CLAUDE.md` because of a line the test script itself seeds.
  - `pyrun.py`: all 7 session checks true, 3 rules, the read passed all 3 files.
- I checked the freeze rule on the 27 saved sessions (`b3.py` saves none): 318 hook runs, none ended with an error; the plugin's store held 9 items for those sessions, all rule IDs; the secret guard found nothing in the 11 rule files. No install failed. So I did not lift the freeze.
- Looking through the whole store folder I found one old marker, `failed:1`, written on 5 Dec at 13:22 by an early version. I tried 20 command lines on the reader of 1.5.0 and it does not produce it from `2>&1`. I noted it in DESIGN and told them.
- I checked what I was asked to write about the projects before writing it: commander.js has an MIT licence file and the scripts remove the remote of their copy; harrier's `CLAUDE.md` has 546 lines, and the project holds Python and TypeScript files, a `justfile` and a `uv.lock`. That the `CLAUDE.md` is generated, and that nothing was sent upstream by them, are their statements.
- Docs: README (commander.js where it is first named, the three test projects, a table with 1.4.0 and 1.5.0 side by side and a cause for each difference, the extension row, the E9 line, "Not tested", one new line under "What it does not do"); `docs/DESIGN.md` (a section "Blocks 8b and 8c"); `docs/DEMO.md` (numbers beat with the counts and the line on the other two projects, two smaller lines). I kept the `--as-scored` table as it was.
- `./check`: "All good." Pushed to main: `b55e5d0` (docs) and `cce5366` (two earlier work-log entries). I did not rerun the unit tests: only docs changed since 306 passed.

Not run: any script without the plugin; a second run of anything.

## Files changed

- `README.md`, `docs/DESIGN.md`, `docs/DEMO.md`

## Where it stands

Blocks 8b and 8c done and pushed on 6 Dec at 21:48 local time. The freeze holds at 1.5.0. This entry is not committed yet.
