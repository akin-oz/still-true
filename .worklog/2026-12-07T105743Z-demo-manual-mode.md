## Their words

[pasted: two problems before the take, about 8 lines. (1) The demo session starts in auto mode, which approves everything, so the take can't show that only `still-true record` runs without a prompt: make demo.sh start in the default permission mode, and say what the footer should show. (2) At 13:55 they typed "new session" into Claude by mistake: ignore that session when matching timestamps, and check that the demo copy is still clean. Tell them when it's ready again.]

## What I did

No helper agents ran.

- I could not find an auto-mode setting in the demo config or the demo copy. The demo config only has the flag that the auto-default notice was seen, so auto looks like this account's default. In `../try/demo.sh` I added `--permission-mode manual` to the `claude` call, with a comment why. In this version the mode called "default" is "manual" (`claude --help` choices: acceptEdits, auto, bypassPermissions, manual, dontAsk, plan).
- I started the launcher once in a pseudo-terminal for about 12 seconds, typed nothing and stopped it. The footer read "⏸ manual mode on · ? for shortcuts · ← for agents". That start left no session file.
- The demo config has three sessions for the copy from before the take: 39b47216 (my load check, 12:45 local), ab0ddf1a (13:54, no prompt) and cab0ac5a (13:55, "new session", auto mode). The stray session answered in text and called no tool. I will leave all three out when matching timestamps.
- The demo copy is still clean: `git status` empty, no `.still-true/`, git user "Demo Developer".

## Files changed

None in the repo besides this entry. Outside it: `../try/demo.sh`.

## Where it stands

Ready for the take. Waiting for them to record.
