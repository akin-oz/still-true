## Their words

Sent as pasted text:

```
README "Extensions", first row: begin the status cell with
"Yes, built; seen only in unit tests so far." and remove the sentence
"The question has been seen only in unit tests." further down the same cell. Keep the rest.
docs/DEMO.md stays as it is: no beat and no spoken line claims the extension.
Commit and push.
```

## What I did

No helper agents ran. Nothing under `solution/` changed.

- In the README's first "Extensions" row I put "Yes, built; seen only in unit tests so far." at the start of the status cell and removed the sentence "The question has been seen only in unit tests." The cell used to start with "Yes, through Claude: when ..."; so that it does not say "Yes" twice it now goes on with "Through Claude: when ...". The rest is as it was.
- I did not change `docs/DEMO.md`. I read what it says about the extension and told them two things: the numbers beat names the extension only as the reason for the one missed case, and the "Not shown live" list still has the sentence "Say it in the numbers beat if time allows, as built and unit-tested."
- `./check`: "All good." Pushed to main: `64ec096` (README) and `4ef6cb2` (work-log entry of the last turn).
- Not run: the unit tests (one README line changed).

## Files changed

- `README.md`

## Where it stands

Done and pushed on 6 Dec at 22:02 local time. This entry is not committed yet.
