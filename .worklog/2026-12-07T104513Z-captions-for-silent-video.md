## Their words

Sent as pasted text:

```
Step 3, the cue card, for a video with no voice: the organisers allow text comments in place of
a voiceover. For each beat give: time, what to type, what should appear, and one caption of at
most 10 words, written to be read in 3 seconds. Use the "Say" column of docs/DEMO.md as the
source and keep its meaning. Add a title caption (0:00–0:10) and a closing caption with the
repo URL and the install line. Change docs/DEMO.md the same way, commit, push.
```

## What I did

No helper agents ran.

- I rewrote the cue card at `../try/cue-card.md`, outside the repo. The "Say" column is now "Caption", with one caption per beat written from the old spoken line. A note says to show each caption when its result is on screen, for 3 seconds or more.
- Title caption, 0:00–0:10: the name, then "Said once, forgotten next session, or kept past its reason." To make room for the closing caption, the numbers beat now runs 2:40–2:50. The closing caption runs 2:50–3:00 with `github.com/akin-oz/still-true` and the README's install line.
- Every caption is 10 words or fewer by a script count. The title is 10 words plus the name. The closing caption is the URL and the command.
- In `docs/DEMO.md` I made the same changes. I added a dated paragraph on the captions, and changed the "Not shown live" line that said to mention learning from a failure in the numbers beat: there is no room in that caption.
- I left two things out of the captions for lack of room: "reviewed like code" in beat 2, and the names harrier and commander.js in the numbers beat. The README table on screen names the projects.
- `./check`: no FAIL, 1 WARN (two log entries not committed, committed now). Commit `18a02a5`, then the log entries, pushed.

## Files changed

- `docs/DEMO.md`
- `.worklog/` (this entry and the two before it)
- Outside the repo: `../try/cue-card.md`

## Where it stands

Done: the cue card and `docs/DEMO.md` have captions in place of spoken lines. Next for them: the recording, Tue 8 Dec 12:00–13:00, with the captions added in the edit.
