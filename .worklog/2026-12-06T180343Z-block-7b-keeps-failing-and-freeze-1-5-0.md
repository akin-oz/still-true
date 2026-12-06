## Their words

```
OK on option B (the 12-character keyed hash), your reading of "in a row", and the nudge text.

The README line on seen/ must say exactly what is kept: a 12-character hash of the last failed
command, keyed with the session ID, never the command text. Someone who has the session ID and
guesses the command can confirm the guess. Say that too.
When 7b is green, or at 23:00 without it: version 1.5.0, unit tests on 3.9, ./check, commit and
push. That is the freeze: no change under solution/ after it.
```

## What I did

No helper agents ran.

Block 7b, steps 2 to 4:
- Tests first: a new file, `tests/test_keeps_failing.py`, 19 tests. My first version had a fault: a helper I named `fail` replaced unittest's own method of that name, so no assertion in it could fail. I saw it because tests passed that could not pass yet. I renamed the helper; then 13 of the 19 failed before any code changed.
- The class `Failure` in `tests/test_b4.py` has the same fault. I did not change it, because it is outside this block. On a throwaway copy with the helper renamed, its tests pass. I told them.
- Code: `solution/lib/st/scope.py` keeps the hash of the last failed command per agent (`again:` after one failure, `told:` once Claude was asked) and `solution/hooks/hook.py` answers the second failure in a row with the question they accepted. A failed lookup and an interrupted command are not counted; I made those two choices and wrote them down.
- Three existing assertions in `tests/test_shell_reader.py` compared the whole store with one item. The store now also holds the hash, so I changed them to expect it too. They had asked that existing tests stay green; I told them these three could not stay as written.
- Evidence: I added case E9 to `tests/e2e/b4.py` and ran only that case, once with the plugin and once without. With the plugin the question did not appear: Claude did not repeat the failing command, and ran the test behind `| tail`, which Claude Code does not report as a failure. A rule from the failure was recorded anyway. By the case's own pass mark both runs failed. I reported it as it came out and did not rerun or reword the case.
- Docs: README (the extension row, the "Learn" row, the line on `seen/` in their words, one new limit, the test section), a dated section in `docs/DESIGN.md`, and the "Not shown live" line of `docs/DEMO.md`.
- All unit tests: 306 pass on Python 3.9.6. Commit `9ed61ae`.

The freeze:
- `solution/.claude-plugin/plugin.json` says 1.5.0. I took out the notes that said the number was still to come and added a "Freeze at version 1.5.0" section to `docs/DESIGN.md`.
- 306 unit tests pass on Python 3.9.6. `./check`: "All good." `claude plugin validate solution` passes with one warning (no author in the manifest), which was there before.
- Commits pushed to main at 21:03 local time: `9ed61ae`, `1359826` (version) and `af357ba` (work-log entry of the last turn).
- Not run: the capture cases, the other end-to-end cases, the install from GitHub. They wait for Block 8.

## Files changed

- `solution/hooks/hook.py`, `solution/lib/st/scope.py`, `solution/.claude-plugin/plugin.json`
- `tests/test_keeps_failing.py` (new), `tests/test_shell_reader.py`, `tests/e2e/b4.py`
- `README.md`, `docs/DESIGN.md`, `docs/DEMO.md`, `docs/ASSUMPTIONS.md`

## Where it stands

Block 7b done; version 1.5.0 frozen and pushed on 6 Dec at 21:03 local time. From here nothing under `solution/` changes. This entry is not committed yet. Waiting for them: Block 8 (the capture and end-to-end runs on the frozen version, then the install check), and their word on the faulty test class in `tests/test_b4.py`.
