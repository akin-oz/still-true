## Their words

```
do the list
```

## What I did

- I added a spending cap (default 2 USD per case) and a cases option to the capture runner.
- I wrote 16 held-out capture cases with pass marks recorded in the file before any run, and started the run in the background. I wrote the remarks myself, knowing the capture wording.
- I started a principal-reliability helper, read only, to review B2.
- I added build notes to CLAUDE.md outside the work-log block.
- I tried to add deny rules to .claude/settings.json. The tb-guard hook blocked it as a human-edited file. I did not retry; I gave them a command to run.
- Neither the run nor the review had finished when I wrote this. Nothing committed.

## Files changed

- tests/capture/run.py, tests/capture/holdout.json (new), CLAUDE.md

## Where it stands

Not finished. Held-out run and review in progress; deny rules waiting for them.
