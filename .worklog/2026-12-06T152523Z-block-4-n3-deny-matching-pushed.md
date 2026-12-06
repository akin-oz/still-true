## Their words

```
Block 4: N3 from docs/NEXT-WEEK.md. Stop time 17:00.
Same work method as Block 1 (tests first, one commit per item when green, no version bump,
no capture/e2e, stop-time rule, report and push).

Tests first, in tests/test_forms.py:
- A ban on a bare tool (`npm`) matches only that tool as typed. `pnpm test` passes.
- A command whose first words are the replacement passes: ban `pytest`, use `uv run pytest`,
  then `uv run --frozen pytest` passes. Ban `npm run build`, use `pnpm run build`,
  then `pnpm build` passes (R2, A6).
- These forms of a banned command are denied: `xargs X`, `find . -exec X`, `npm --prefix dir run X`,
  `npm -w pkg run X`, `yarn workspace pkg X`, a backtick `X`, `eval "X"` (P-M1, R7).
- Must still pass: `grep X`, `echo X`, and a git commit message that mentions X.
Where a form can't be read safely, say which way it falls (deny or allow) and why.
```

## What I did

No helper agents ran.

- I read the stop time as Monday 7 Dec 17:00, because the message came on Sunday 6 Dec at 18:10 local time. They did not confirm that reading.
- Tests first: I added three test classes to `tests/test_forms.py` (a tool alone, the replacement in its other spellings, the missed forms, what must still pass, what cannot be read). 62 cases failed before any code changed.
- I changed `solution/lib/st/block.py`: a ban on a tool alone matches that tool as typed; a command that starts with the replacement passes in any spelling of the same command; `xargs`, `find -exec`, `eval`, backticks, `$( )` inside double quotes, `npm --prefix`, `npm -w`, `yarn workspace` and `pnpm -F` are read.
- I then probed my own change by hand and compared the old matcher with the new one on 2,851 Bash commands from saved sessions of this hackathon on this machine, with 21 bans. That showed three faults of my first change: `pnpm -w X` was no longer caught, a ban on `xargs` or `eval` itself no longer matched, and a `)` or a quote inside a quoted `$( )` ended it too early. I wrote each as a failing test (7 cases) and fixed it.
- After the fixes the comparison gave: 2 denies lost (a ban on `npm` against `pnpm --version`, which is what was asked), 16 gained (each a real run of the banned program inside a quoted `$( )`, `xargs` or `find -exec`), and the same answer from the rules-folder guard on all 2,851.
- I added three tests that send the same cases through the hook. I wrote these after the fix, not before. I gave their 26 cases to the old matcher: it got 12 wrong.
- One of my own new tests asserted the wrong thing (it rejected the `$()` placeholder the reader now leaves); I changed the test to say what was meant.
- `README.md`: the bullet on forms the matcher cannot read now says what is denied, what falls to allow and why, and the one case that falls to deny; two new bullets on a tool alone and on the replacement. `docs/DESIGN.md`: a new section "Block 4, N3" with a table of the forms that cannot be read safely. I first wrote 257 unit tests there and corrected it to 253 before committing.
- All unit tests: 253 pass (228 before). No capture or end-to-end run, no Claude session, no version bump.
- Commits pushed to main: N3 (`a0e0509`) and the work-log entry of the last turn (`3884de9`). `./check`: "All good."
- Not done, because it is not in their list for this block: `corepack`, `watch`, `npm i` as `npm install`, `git push -f` as `--force`, prose in `--use`.
- I noticed one case I did not change and told them: a replacement that is the start of the banned command (ban `git push --force`, use `git push`) lets the banned command through. It was so before this block.

## Files changed

- `solution/lib/st/block.py`, `tests/test_forms.py`, `README.md`, `docs/DESIGN.md`

## Where it stands

Block 4 (N3) done and pushed at 18:25 local time on 6 Dec. This entry is not committed yet. Waiting for them: the next block (N6 is next in their order), and their answer on the `git push --force` case.
