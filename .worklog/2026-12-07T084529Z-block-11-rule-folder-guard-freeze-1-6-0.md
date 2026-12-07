## Their words

Sent as pasted text:

```
Block 11: N20, first half only. Stop time 13:15. Same work method as Block 10.
Commands that only read or name .still-true/ must pass: `ls .still-true/rules 2>/dev/null`,
`cat .still-true/rules/x.json`, `git add .still-true`, `git commit -m 'add .still-true rule'`,
`git log -- .still-true`. Commands that change it must still be denied: rm, mv, sed -i,
a redirect into it, `git checkout -- .still-true`. Tests first, from block.touches_rules on these.
Don't touch `git clean`: out for today, it stays a README line.
At 13:15, whatever is green: version 1.6.0, unit tests on Python 3.9, ./check, commit, push.
That is the freeze.
```

## What I did

No helper agents ran. I wrote the tests first, ran them to see them fail, then changed the code.

- I tried the old guard on the named commands: two of the five that must pass were denied (`ls ... 2>/dev/null` and the commit message), and a redirect into the folder after a git read passed (`git log > .still-true/rules/x.json`).
- I rewrote `block.touches_rules`: redirections are read for where they write, a commit message is not a path, and more programs that only read or name the folder pass (`echo`, `printf`, `test`, `find` without `-delete` or `-exec`, some git subcommands).
- While testing I found my change would let `echo .still-true | xargs rm` and `rm -rf $(echo .still-true)` pass, which were denied before. I added tests for them and a rule that keeps them denied. Same for a redirect to a target worked out at run time.
- I took two commands out of my tests when I saw they were not denied before either (`git -C .still-true checkout .`, `x=.still-true; rm -rf $x`): they belong to the second half. I named them in the README and the design doc and did not fix them. I did not touch `git clean`.
- I compared the old and the new guard on 165 command lines kept in the scratchpad: 25 went from denied to passing, all reads or naming; 4 went from passing to denied, all redirects into the folder.
- The item was green at 11:43, so I did the freeze steps then, not at 13:15: version 1.6.0 in `plugin.json`, README, a "Block 11" section in `docs/DESIGN.md`, the note in `docs/DEMO.md`.
- 341 unit tests pass on Python 3.9.6. `./check`: no FAIL, 1 WARN (a work-log entry not committed). `claude plugin validate solution`: passed with warnings; I did not read the warnings.
- Commits: `9496536` (the guard), `2cb66b9` (version 1.6.0 and docs), `e614a67` (the Block 10 work-log entry). Pushed to main.
- Not run on 1.6.0: any capture set, any end-to-end script, the unit tests on Linux, an installed copy, a dry run of the demo beats.

## Files changed

- `solution/lib/st/block.py`, `solution/.claude-plugin/plugin.json`
- `tests/test_names_rule_folder.py` (new)
- `README.md`, `docs/DESIGN.md`, `docs/DEMO.md`
- Outside the repo, in the scratchpad: a copy of the old guard and the comparison script.

## Where it stands

Done and pushed on 7 Dec at 11:45 local time, before the 13:15 stop time; `origin/main` is at `e614a67`. Version 1.6.0 is the freeze. This entry is not committed yet. Still open from before: the dry run of the demo beats and the cue card.
