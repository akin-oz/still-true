## Their words

```
Block 7: N11 from docs/NEXT-WEEK.md, then the freeze. 
No plugin behaviour changes in this block.

1. Docs say only what exists. Fix the lines listed under P10, T7, T8 and T10 in
   docs/NEXT-WEEK.md: DESIGN header and field list (`applies`, `runs`), README lines 23, 196,
   220, 221, the ASSUMPTIONS contradictions and Open list, a Roadmap "actual" column.
   Add the line about Claude Code extensions that T10 asks for.
2. README "What it does not do": one line for every item dropped this sprint and for each
   cut item a user would run into. No line for something that now works.
3. docs/DEMO.md: re-check every beat against the changed code (Blocks 2–6). Name any beat
   whose on-screen result could now differ.
4. Ask me the ownership question about tests/capture/harrier.json (T5) and record my answer.
5. Version 1.5.0, unit tests on Python 3.9, `./check` with no FAIL. Commit and push.
This is the freeze: after this commit, no change under solution/.
```

To my question about the ownership of harrier they chose the answer: `Mine, no client material`. They did not answer my second question (what the extensions line should say) and said they wanted to clarify it. Then they sent this, as pasted text:

```
Block 7b: one of the brief's extension ideas, "a command that keeps failing becomes an
instruction".  Same work method as Block 1 (tests first, one commit per item
when green, no version bump, stop-time rule, report and push). If it isn't green by the stop
time, nothing is committed and the README extension row stays "No".

Today: learned() in solution/hooks/hook.py keeps a "failed:<program>" marker per agent and asks
Claude once, on the next success of the same program, to record what it learned. Failures are
never counted.

Goal: when the same command fails a second time in a row in one agent's session, with no
success of it in between, Claude is asked once to turn it into a rule: record it with
`--source failure --runs '<command>'` if it is a lasting fact about the project (a setup step,
the wrong command, something not to run here), or stop retrying and tell me what is wrong.
Like every failure rule, it never blocks.

Step 1, before any code. Show me these and wait for my OK:
1. What counts as "the same command". Option A: the program only, as today (nothing new kept,
   but `npm test` then `npm run build` would count as a repeat). Option B: a hash of the command
   as typed, salted per session, never the text itself. My default: B, if you can show the hash
   reveals nothing, and the README line on what is kept is reworded to match exactly.
2. Whether PostToolUseFailure output can carry additionalContext. This is unverified: check the
   hooks docs page and confirm with one headless probe. If it can't, say where the nudge goes
   instead (the next PreToolUse or UserPromptSubmit) and what that costs.
3. The nudge text, at most 3 sentences, in the style of LEARN.

Step 2, tests first (a new tests/test_keeps_failing.py):
- Two failures of the same command in a row: one nudge. A third failure: no second nudge.
- Failure, success, failure: no "keeps failing" nudge. The existing learn nudge still fires once
  on the success.
- Two failures of different commands: no nudge.
- An interrupted command (is_interrupt) doesn't count.
- Each agent counts on its own: a subagent's failures don't add to the main agent's.
- The store holds no argument text after any of these (assert on what is stored).
- All existing tests stay green, test_shell_reader.py included.

Step 3, evidence: add one case to tests/e2e/b4.py, a command that fails until a setup step is
done, and Claude must not be told the step. Run only that case, once with the plugin and once
without. Report raw: did the nudge appear, was a rule recorded, what does it say.
The contract text at session start doesn't change; if it has to, tell me, because then all
capture cases rerun in Block 8.

Step 4, docs: in the README, the extension row ("Yes, through Claude: …", with what is missing),
the "Learn from what went wrong" row, and the line on what the plugin keeps in seen/. Add a dated
section in docs/DESIGN.md. In docs/DEMO.md, change the "Not shown live" line so it no longer
says none is built.
```

## What I did

No helper agents ran.

Block 7, parts 1 to 4 (the docs pass):
- I found the lines the findings name by reading the files as they were when the review read them, and the platform role's own list in the saved session.
- Before writing a line I checked it against the code or ran a small probe. One probe showed the README was wrong: a password of ordinary words passes the secret guard also with a label in front of it.
- `docs/DESIGN.md`: new header, rule fields with `applies` and `runs`, which rule states are delivered, the event table, the six jobs, the safety list, the capture plan and the roadmap marked as the plan of 5 Dec with an "Actual" column, and a section for this block.
- `README.md`: the `--plugin-dir` line, `--words`, `who` without a git name, the `seen/` line, the secret limits, the test section (287 unit tests; all model runs are from 1.4.0 or earlier), "Not tested", the layout lines, 13 new lines under "What it does not do", and an "Extensions" table with all four ideas at "No".
- `docs/ASSUMPTIONS.md`: F2, F3, F4, F9 corrected; six rows moved to "Settled"; three stay open; three closed without a result.
- `solution/bin/still-true`: line 2, a comment, now names all three verbs. Nothing else under `solution/` changed.
- Demo beats: I fed the record commands and hook events of each beat by hand to version 1.4.0 and to the current code in a stand-in project and compared the outputs. Beats 1, 2, 3 and 6 answer the same. Beat 4, beat 5 past its end and the numbers beat can differ; `docs/DEMO.md` says how. I started no Claude session for this.
- I asked the ownership question. Their answer is recorded in `docs/DESIGN.md` and `docs/ASSUMPTIONS.md` (S16).
- The "double stop" of finding R8: I could not reproduce it, so it has no README line.
- Not done: version 1.5.0 and the freeze. Their Block 7b changes the plugin, so I left the version at 1.4.0 and wrote into the docs that the number comes at the freeze.
- All unit tests: 287 pass on Python 3.9.6. Commits pushed to main: `3a0af83` (docs) and `e495c16` (work-log entry of the last turn). `./check`: "All good."

Block 7b, Step 1 only (no plugin code changed):
- I fetched the hooks reference page: PostToolUseFailure may return `additionalContext`.
- I ran a headless probe with a throwaway plugin (not still-true), two runs. In the first, Claude Code refused the command before it ran, so no failure event fired and the run tested nothing. In the second, a failed `ls` got a code word from the hook and Claude answered with it (Claude Code 2.1.337, claude-fable-5-2).
- I showed them: option B as a 12-character keyed hash of the last failed command with the session ID as key, what it does and does not reveal, its cost, how I read "in a row", and a nudge text of three sentences. I am waiting for their OK. They gave no stop time and I said so.

## Files changed

- `README.md`, `docs/DESIGN.md`, `docs/ASSUMPTIONS.md`, `docs/DEMO.md`, `solution/bin/still-true`

## Where it stands

Block 7 docs pass done and pushed at 20:47 local time on 6 Dec; version 1.5.0 and the freeze not done, they wait for Block 7b. Block 7b: Step 1 shown, waiting for them. This entry is not committed yet.
