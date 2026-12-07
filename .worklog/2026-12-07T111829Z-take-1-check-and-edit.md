## Their words

```
[removed]/Screen\ Recording\ 2026-12-07\ at\ 14.07.30.mov
```

(The path to their recording, in a temporary folder of the screenshot tool.)

## What I did

No helper agents ran.

- I copied the raw recording out of the temporary folder to `../try/video/raw/`, unchanged. It is 5:23 long and started at 11:07:30 UTC by its metadata and file name.
- Step 3, the check. I compared the take with the cue card using the demo copy (three rule files, the rename commit, `git diff`, the `CLAUDE.md` diff), the seven session transcripts of the take, and frames of the recording.
  - Beats 2 and 4 matched.
  - Beat 1: the record call was approved by the plugin, but Claude Code folds tool calls, so the command is not on screen.
  - Beat 3: Claude also ran `still-true list` and `gh run list`. Lint passed.
  - Beat 5: the rename commands, pasted as one line, failed once, then worked typed one by one. Session E was run twice.
  - Beat 6: Claude declined `npm run chromatic` on its own and asked, so the hook's refusal did not appear.
  - No fail-open notice in the hook output.
- The transcript times and the recording lined up: prompt A arrives 4 s in, and the last session ends 20 s before the recording does. I did not need to ask them.
- I wrote `../try/video/build.py`, outside the repo. It cuts 26 segments from the raw file, speeds up waiting time (2× to 4×), leaves out the failed paste and the second run of session E, and adds a title card, a numbers card from the README counts (the take has no README footage) and a closing card with the repo URL and install line. It burns in the cue card captions at 1920×1080, 30 fps, with no audio.
- For beat 6 I changed the caption from "Your CLAUDE.md "never run" is enforced" to "Your "never run" line held. Corrections replace the old line.", because the take does not show the plugin's block.
- Result: `../try/video/still-true-demo.mp4`, 167.3 s (2:47), 5.0 MB. I checked frames of the title, the rule file, the last shell beat, the numbers card and the closing card.
- I added a "Take 1" note to `docs/DEMO.md` with these differences. Commit `1ecd9b8`, pushed with this entry.

## Files changed

- `docs/DEMO.md`
- `.worklog/` (this entry and the two before it)
- Outside the repo: `../try/video/raw/` (copy of the recording), `../try/video/build.py`, `../try/video/work/`, `../try/video/still-true-demo.mp4`

## Where it stands

Steps 3 and 4 are done. Waiting for them: to watch the video and decide whether to use take 1 or reset for another take. The demo copy is not reset; it still holds take 1's state.
