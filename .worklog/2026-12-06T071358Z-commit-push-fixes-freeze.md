## Their words

```
commit and push
```

## What I did

No helper agents ran.

- I made five commits on main and pushed them: the two fixes with their unit tests (`77cb299`), the end-to-end case and the corrected scorer (`bc09f1e`), the plugin version 1.4.0 (`22f74db`), README and DESIGN (`15bb517`), and two work-log entries (`7bcea04`).
- I ran `./check` after the push: "All good."
- I then checked the install from GitHub in the throwaway config, which is signed out: the marketplace update and the plugin update went through ("updated from 1.0.0 to 1.4.0"), the list shows 1.4.0 enabled, and the installed copy's session-start hook, started by hand, printed its text. I did not run a model session on the installed copy.
- I wrote that check into DESIGN.md and one line of the README, and committed and pushed that note too (`ec4137d`), as after earlier pushes. They had not asked for this note separately.

## Files changed

- `README.md`
- `docs/DESIGN.md`

## Where it stands

Done: origin/main is at `ec4137d`, version 1.4.0, plugin code frozen. This entry itself is not committed yet. Waiting for them: the demo video and the submission form.
