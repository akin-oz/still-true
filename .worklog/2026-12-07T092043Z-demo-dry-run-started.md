## Their words

go

## What I did

No helper agents ran.

- I wrote a dry-run script for video prep step 2, in the scratchpad. It copies the demo project to a scratch folder and leaves the clean copy alone. It runs the eight prompts of `docs/DEMO.md` headless on claude-opus-5-5, with the demo config and its installed 1.6.0, edits accepted, and `npm run` and `node` allowed. It runs the beat 5 rename between sessions D and E and checks usage before each session (Block 12's limits).
- The first start failed at once: Claude Code read the prompt as a second value of `--allowedTools`, so no session ran. The usage readings were 42% five-hour and 58% weekly. I stopped that run, gave the allow list as one value, and started it again in the background.
- I wrote a reader for the streams: tool calls, the plugin's decisions, refusals, notices and Claude's answers.

## Files changed

None in the repo. In the scratchpad: the dry-run script, the reader, the scratch copy.

## Where it stands

Not finished: the dry run is running in the background. Next: read its results and compare each beat with the "On screen" column of `docs/DEMO.md`.
