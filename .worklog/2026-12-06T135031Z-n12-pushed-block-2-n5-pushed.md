## Their words

```
A
```

Then, while I was working, one block of text:

```
Block 2: N5 from docs/NEXT-WEEK.md. Stop time 23:30.
Same work method as Block 1 (tests first, one commit per item when green, no version bump,
no capture/e2e, stop-time rule, report and push).

This is a fault in the version we would hand in: the README says no command argument is kept,
and a heredoc body word can be. Fix the shell reader, not the symptoms.

Tests first (block.py and its callers), each from the evidence in NEXT-WEEK.md:
- `npm test 2>&1` gives the program `npm` only, never `1` (P5).
- A failing command with a heredoc: no word of the heredoc body is kept in the
  per-session store, under any marker (P6, R1).
- A heredoc body line that starts with a banned command is not denied (R5).
- A command split with backslash-newline is read across the line break, so a banned
  command in it is denied (R7).
- A heredoc whose body has an apostrophe does not break reading (R8).
- One failing command fed through the hook by hand, as the platform would send it:
  check what ends up in the store. This was never run before.

Keep every existing test green. If a fix would change what the deny shows Claude, tell me first.
```

## What I did

No helper agents ran.

N12 (their pick, wording A):
- I committed and pushed it (`e5fea3f`) with a short section in `docs/DESIGN.md`, and the Block 1 work-log entry (`86fa585`).

N5:
- By hand first, on the unfixed code: I fed one failing heredoc command through `solution/hooks/run.sh` with the fields the hooks page gives for a failed Bash call. The store then held a word from the heredoc body as `failed:<word>`. So the fault was real in a hook run, not only in a function call.
- Tests first: `tests/test_shell_reader.py`. The first 25 tests gave 46 failures on the unfixed code.
- Fix in `solution/lib/st/block.py`: a new reader (`_read`, `_segments`) for redirections, heredoc bodies, backslash line breaks and escaped characters. The learn job reads no heredoc body at all.
- By hand again, on the fixed code: the store holds `["failed:psql"]` and no body word.
- I compared the old and the new reader on the 332 distinct Bash commands in the saved test runs, and on 1,128 generated heredoc commands for the deny and 540 for the rules-folder guard. No real command lost a deny.
- That comparison and my own probes found cases where the first version of the fix would have lost a block. I added a failing test for each and fixed it before committing: `$( )` in a heredoc body whose delimiter is not quoted; a comment that mentions `<<EOF`; a heredoc fed to a shell behind a wrapper (`sudo -u x bash`), to `ksh`, `fish`, `su`, `sudo -i` or `source /dev/stdin`. One more form the old reader also missed is fixed with a test: a redirection glued to the last word (`lint:fix>out.log`).
- These go beyond the five cases they listed. I did them because the heredoc fix would otherwise have let through commands that were stopped before.
- The deny text is unchanged, so I did not stop to ask. Which commands are stopped does change; I list that in the report and in `docs/DESIGN.md`.
- `README.md`: one new limit line on how a heredoc is read and what is still not caught (checked by probe).
- All unit tests: 222 pass (192 before, 30 new). No capture or end-to-end run, no Claude session, no version bump.
- Commits pushed: N5 (`180ee99`), then a one-sentence correction in `docs/DESIGN.md` (`9355fc6`) because I had written that four cases were found by the generated comparison when one of them came from a hand probe. `./check` after the N5 push: "All good."

## Files changed

- `solution/lib/st/block.py`, `tests/test_shell_reader.py` (new), `README.md`, `docs/DESIGN.md`
- Earlier in the turn, for N12: `solution/lib/st/rules.py`, `tests/test_record.py`, `docs/DESIGN.md`

## Where it stands

Block 1 done (N2, N12). Block 2 done (N5), pushed at 16:50 local time, before the stop time of 23:30. This entry is not committed yet. Waiting for them: the next block.
