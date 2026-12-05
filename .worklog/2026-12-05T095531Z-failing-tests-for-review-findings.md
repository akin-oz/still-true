## Their words

```
write a failing test for each finding
```

## What I did

- I wrote tests/test_review.py, one test class for each of the ten review findings, and no fixes. All ten have failing tests: 38 failing cases of the tests run; the 23 earlier tests still pass.
- The tests checked the helper's claims: of 16 secret forms it listed, 12 are written today and 4 are already refused. For the PATH lookalike, which the helper had not verified, the test states the behaviour I would require; it does not show that the attack works.
- I fixed two flaws in my own tests (a case that could pass as a duplicate; harmless example strings that made `./check` report secrets).
- I saw that .claude/settings.json now holds the deny rules, which they added. No helper agents; nothing committed.

## Files changed

- tests/test_review.py (new)

## Where it stands

Tests written and failing as intended. Waiting for them: go-ahead to fix.
