## Their words

```
1. README "How it was tested" contradicts DESIGN.md: it says all runs but one used claude-opus-5-5 (several used claude-fable-5-2), and says holdout.json ran on "the final version" (it was not rerun after 13:55). Fix the wording to match DESIGN.md.
2. List the three open high findings from the team review, with your proposal for each: fix before freeze, or name as a known limit in the README.
3. After those, freeze features. Then plan one full regression pass on the frozen version (capture cases, holdout, b3, b4, longrun, pyrun, once each) using the ./try-plugin flags, and record the results in DESIGN.md and README.
```

## What I did

No helper agents ran.

- Item 1: I checked the model name stamped in the saved run files in my scratch folder and in the saved case folders, instead of trusting either document. Runs up to 13:50 on 5 Dec were on claude-opus-5-5, runs from 13:55 on were on claude-fable-5-2, one capture run was on claude-sonnet-5-5. I corrected the README test section (models, and that the held-out set was last run at 13:55 and not since).
- While doing that I found `docs/DESIGN.md` was wrong in two places too: it gave claude-opus-5-5 for the review-round capture and held-out runs and for the three Python-project runs, which were on claude-fable-5-2. I corrected those lines and added a "Corrections" section that says what was wrong and how I checked. I repeated no run.
- I first wrote a guessed time into that section, then replaced it with the real one.
- One of my own checks hung on a large file; I stopped it and ran a narrower one.
- Item 2: I listed the three open high findings with a proposal for each (fix, fix, known limit) in my answer. I built none of them.
- Item 3: I read how each test script starts Claude and wrote the plan for the regression pass in my answer. I did not freeze and did not run the pass, because the freeze waits for their decision on item 2.
- `./check`: no FAIL, 1 WARN (work-log entries not committed). I did not commit or push.

## Files changed

- `README.md`
- `docs/DESIGN.md`

## Where it stands

Item 1 done, not committed. Items 2 and 3: waiting for them to accept or change the three proposals; then I build what is accepted, freeze, and run the regression pass.
