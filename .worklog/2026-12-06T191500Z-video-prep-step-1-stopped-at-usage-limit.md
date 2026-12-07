## Their words

Sent as pasted text:

```
Video prep. No commits except DEMO.md notes.
1. Prepare a clean demo copy exactly as the set-up in docs/DEMO.md says, on version 1.5.0
   (or 1.5.1) installed from GitHub. Tell me the folder.
2. One headless dry run of all beats, in order. For each beat: same as the DEMO.md script, or
   what differs. Beats 4 and 5 are the ones Block 7 said could differ.
3. Give me a one-page cue card: per beat, the prompt to type, what should appear, the line to say.
```

## What I did

No helper agents ran. Nothing in this repo changed and nothing was committed. The time in this file's name was not read from `date`: the usage limit left no call for it.

- Step 1, partly: outside the repo, next to the other test projects, I made a clean copy of furlong (`furlong-demo`): cloned, remote removed, the `CLAUDE.md` of the set-up added and committed.
- I made a new config folder there (`demo-config`) and installed the plugin into it from GitHub with the README's two shell lines: version 1.5.0 at commit `67bde59`, the same files as `solution/`.
- I wrote a small launcher (`demo.sh`) that starts plain `claude` in the copy with that config and the environment of `./try-plugin`, with no `--plugin-dir`.
- Not done in step 1: `npm install` in the copy (the set-up says it is theirs to run), and the sign-in to the new config (only they can).
- Step 2 (the headless dry run of all beats) and step 3 (the cue card): not started. A usage limit was reached and I stopped.

## Files changed

none in this repo. Outside it: `../try/furlong-demo/`, `../try/demo-config/`, `../try/demo.sh`.

## Where it stands

Not finished: stopped by the usage limit after step 1. Steps 2 and 3 are left. This entry is not committed.
