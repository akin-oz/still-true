## Their words

Sent as pasted text:

```
Block 13: README tidy-up after the regression. Stop time 15:15. Docs only.
1. "How it was tested": lead with one table of the 1.6.0 counts (edits accepted and --as-scored
   side by side), then the three test projects and why each. Move the 1.4.0 and 1.5.0 passes,
   and anything that only explains an older version, to docs/DESIGN.md with a pointer.
2. "What it does not do": remove the lines today's fixes made untrue (labelled password,
   unknown condition, symlink, rule-folder false denies, fail-open). Add a line for anything that
   is still partly true. Every remaining line still holds on 1.6.0: probe the ones you are unsure of.
3. Version 1.6.0 everywhere it is named, 1.5.0 nowhere except history. Unit test count from Block 12.
4. Read the whole README once top to bottom: no contradiction, no number that differs from DESIGN.
5. docs/DEMO.md: numbers beat with the 1.6.0 counts; check that no beat's on-screen result changed
   (the fail-open and unknown notices must not appear in a clean take).
6. docs/NEXT-WEEK.md: one dated line at the top: written before the 6–7 Dec sprint; N2, N3, N4,
   N5, N6, N12, N14, the ownership answer (T5, now S16) and the fixes of Blocks 10–11 are done
   since; see DESIGN.
7. docs/DESIGN.md, Block 8 section: "318 hook runs, all exit code 0" did not rule out an
   exception in 1.5.0, because main() hid them. From 1.6.0 an exception shows a notice.
./check, commit, push. Report what you moved out and what you removed.
```

## What I did

No helper agents ran. Nothing under `solution/` changed.

- I rewrote the README's "How it was tested": a table of the 1.6.0 counts with an edits-accepted column and an `--as-scored` column, each count labelled with its model. 1.6.0 has no `--as-scored` run and no b3, longrun or pyrun run, so those cells say "not run on 1.6.0" and give the 1.5.0 claude-fable-5-2 count. Then the three test projects, the without-plugin results, and a "Not tested on 1.6.0" line.
- I moved the old body of that section (148 lines: the 1.4.0 and 1.5.0 tables, the audit, the `--as-scored` pass, Linux, the installed copy, the models paragraph, the old not-tested list) word for word into a new "Block 13" section of `docs/DESIGN.md`. The README points to DESIGN.
- In "What it does not do" I removed the separate symlink and unknown-condition lines, the list of commands that now pass the rule-folder guard, and the long fail-open line. I added shorter lines for what is still partly true: an unchecked condition is told to Claude only, ten at most; a folder reached through an outside symlink gets no automatic check; the rule folder's remaining false denies and misses; the fail-open notice not shown at session start, subagent start or after a failed command.
- I probed 37 README claims against the 1.6.0 code with a scratch script (blocks, rule-folder guard, approval forms, path checks, symlinks, secret limits). All held. One of my own probes was written wrong (two spaces inside a quoted value). Probing two spaces between words, as the README means, held.
- For DEMO I fed the beats' record commands and hook events by hand to 1.6.0 in a scratch copy of the demo project. Every answer matched its beat, and the four session starts had 0 fail-open and 0 unknown-condition lines. No Claude session ran.
- I updated the DEMO numbers beat to the 1.6.0 counts, added the dated line to NEXT-WEEK, and added the Block 8 note to DESIGN after checking 1.5.0's `main()` (it caught every exception and printed nothing).
- I checked that the 79 hook runs in the b4 sessions on 1.6.0 are all the plugin's. The stream does not name the plugin, but its events and matchers add up to 9 + 9 + 37 + 24 = 79. The README says "79 runs of the plugin's hooks".
- `./check`: no FAIL, 1 WARN (an uncommitted log entry). Unit tests: 341 pass. Commits `2aafeff` (docs) and `6fc6ed5` (Block 12 log entry). Pushed.

## Files changed

- `README.md`, `docs/DESIGN.md`, `docs/DEMO.md`, `docs/NEXT-WEEK.md`
- Outside the repo, in the scratchpad: the probe script, the beats script and its scratch copy.

## Where it stands

Done and pushed at 12:10 local time, before the 15:15 stop. One conflict with their item 1: the `--as-scored` column holds no 1.6.0 count, because Block 12 did not run any. This entry is not committed yet. Still open from earlier: video prep (install 1.6.0 in the demo config, dry run with a model, cue card).
