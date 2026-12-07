## Their words

[pasted: the video block, about 20 lines. Five steps: (1) reset the demo copy and give the command that starts the session for the take; (2) they record with Cmd+Shift+5 and say when the take is done; (3) I check the take against the cue card; (4) I edit with ffmpeg to 3:00 or less, burning in the captions, 1080p mp4, keeping the raw file; (5) reset the copy between takes when asked. No commits except a DEMO.md note if a beat changed. The upload is theirs.]

## What I did

No helper agents ran.

- Step 1: I checked the demo copy and found nothing to reset. `git status` is empty, there is no `.still-true/`, `CLAUDE.md` has the 4 committed lines, HEAD is `4f12a15`, and the git user is "Demo Developer".
- In the demo config, still-true 1.6.0 (`6fc6ed5`) is installed and enabled. The seven synced plugins are disabled, and the built-in `cc-plugin-*` plugins load as they do under `./try-plugin`. The launcher turns off the claude.ai connectors.
- I gave them the start command, plus the shell commands for the beats that run outside Claude. The demo config's transcript folder for the copy has one session from the load check of 7 Dec, so the take's sessions can be told apart by time.
- I checked that ffmpeg is there with the `subtitles`, `ass` and `drawtext` filters.

## Files changed

None in the repo besides this entry. Nothing changed outside it either.

## Where it stands

Step 1 done. Waiting for them: the take (step 2).
