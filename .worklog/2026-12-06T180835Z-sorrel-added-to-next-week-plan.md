## Their words

Sent as pasted text:

```
Docs only, no change under solution/. Add one item to docs/NEXT-WEEK.md, in a new section
"Added after the plan" placed after the ranked backlog. Don't put it in the team's table:
the team never scored it.

N25 — sorrel as a fourth test project (test)
- What: my own public repo sorrel, a yarn-workspaces monorepo (apps/web, services/api,
  packages/analytics, domain, shared, ui) with no CLAUDE.md and its own `lint:fix` script.
- Why: none of the three test projects is a yarn-workspaces monorepo. It would check deny
  matching for `yarn workspace pkg X` (added in N3), path rules across packages (N6), and a
  session with no CLAUDE.md at all.
- Score: mine, not the team's. Impact 3, effort 3 (1 day). Unverified: the plugin has never run on it.
- First step: a capture set of 16 remarks for sorrel, written by a helper agent that hasn't seen
  this repo (the same way as harrier.json), and one end-to-end script in the style of pyrun.py.
- It worked when: both run once with and once without the plugin, with raw counts in docs/DESIGN.md.
- Ownership: mine, no client code or client data. Record this in ASSUMPTIONS next to S16.
Commit and push.
```

## What I did

No helper agents ran.

- I added a section "Added after the plan" to `docs/NEXT-WEEK.md`, after the ranked backlog and its two closing lines, with item N25 as they wrote it. The section says the team never scored it, that nothing of it is built, and that the description of sorrel is theirs: I did not open that repo.
- I added row S17 to `docs/ASSUMPTIONS.md`, after S16: their statement that sorrel is their own and holds no client code or client data.
- Nothing under `solution/` changed.
- Commits pushed to main: `19beff7` (the two docs) and `a893c24` (work-log entry of the last turn). `./check`: "All good."
- Not run: any test or Claude session; none was needed for this.

## Files changed

- `docs/NEXT-WEEK.md`, `docs/ASSUMPTIONS.md`

## Where it stands

Done and pushed on 6 Dec at 21:08 local time. This entry is not committed yet. Waiting for them: Block 8, and their word on the faulty test class in `tests/test_b4.py`.
