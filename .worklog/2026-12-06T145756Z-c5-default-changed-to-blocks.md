## Their words

```
so why your default for "Never run the npm run fix script. / Never run the command npm run fix." is no block
```

## What I did

No helper agents ran.

- I explained where the default came from: I wanted one strict point ("the command follows the phrase directly") so that lines such as "Never run with `-v` on CI" stop blocking, and I applied it to these two lines as well.
- I said that this default was the weaker call: the meaning of both lines is not in doubt, which is the reason I gave for blocking in row C4, and "no block" would drop a block that works today.
- I changed my default for row C5 in the draft table in `docs/DESIGN.md` to "blocks", with a fixed list of words that may stand around the command, and marked the row as changed with the time. I first wrote the time one minute off and corrected it.
- No code or test changed. Nothing committed.

## Files changed

- `docs/DESIGN.md` (draft table, row C5 and point 2 of the rule; not committed)

## Where it stands

Waiting for them: their OK on the N4 decision table and their call on rows C1 to C6. Step 2 has not started.
