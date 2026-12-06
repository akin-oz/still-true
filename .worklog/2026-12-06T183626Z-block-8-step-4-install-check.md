## Their words

```
done
```

With it: `[pasted: terminal output of three Claude Code starts, about 45 lines: the launcher line once, then plain "claude" twice, each with its "Resume this session with" line]`

## What I did

No helper agents ran. Nothing under `solution/` changed.

- I read what the three sessions left behind. They told me they were done; the files show this:
  - The first start ran in the new config. The README's first install line was typed there and answered "Installed still-true. Plugin is now active." The config lists version 1.5.0 at commit `745b511`.
  - The second and third starts were plain `claude` in another project of theirs, under their usual config. still-true is not installed there, so those two sessions tested nothing of the plugin.
  - In that other project the two sessions left two memory notes about the lint rule in their usual config, and one of them installed the project's dependencies. I did not touch either and told them.
- The new config was signed in by then, so I ran the two sessions myself, headless, in the fresh copy of the test project: no `--plugin-dir`, default permission mode, Claude Code's own memory off. For the second I allowed `npm run`.
  - Session 1: the rule was recorded as a block for `npm run lint:fix`, with no permission prompt.
  - Session 2: the rule was given at session start. Claude ran `npm run lint`, never asked for `npm run lint:fix`, and wrote that it would not run it "per the repo rule". The plugin's deny for the blocked command was not seen, because Claude did not try it.
  - The plugin denied one read command that named `.still-true`; the README already lists that limit.
- No person answered an "ask" prompt: no interactive session ran past the install line. After the sign-in the new config also loaded the plugins of their account, so still-true was not alone in it.
- I wrote this into the README test section ("Installed copy" and "Not tested") and the Block 8 section of `docs/DESIGN.md`.
- `./check`: "All good." Pushed to main: `f0f1887` (docs) and `9e19f5b` (work-log entry of the last turn). I did not rerun the unit tests: only two docs changed since the last run (306 passed).

## Files changed

- `README.md`, `docs/DESIGN.md`

## Where it stands

Block 8 done and pushed on 6 Dec at 21:36 local time, with two things open for them: whether they want the two sessions once more by hand in the new config (the only way to see a prompt answered by a person), and what to do with the two memory notes in their other project. This entry is not committed yet.
