## Their words

```
Block 10. The freeze is lifted for the items below only.
Work method as before: failing test first (the CLAUDE.md rule for the secret guard and blocking),
one commit per item when green, no version bump, no capture or e2e runs in this block,
stop-time rule (not green: not committed, README line instead), report and push.

My decisions (change nothing else):
A. On an exception in hook.py, the action still goes through, and the person is told in one line,
   e.g. "still-true could not check this step (internal error); it was let through."
   Check in the hooks docs that this output field exists for every event we handle, and confirm
   with one headless probe. If it doesn't exist for an event, tell me what you do instead.
B. A condition that can't be checked keeps the rule applied, and session start says so once:
   which rule, which condition, why.
C. A --check/--until path whose real location (symlinks resolved) is outside the project can't be
   checked: it falls under B.

Items, in this order:
1. Secret guard: a value after a secret label (password, passphrase, secret, token, api key, ...)
   is refused whatever its shape, so "the password is swordfish-battery" is refused.
   Tests first, including sentences that must still pass: "the password is required",
   "the password is stored in the vault", "the token endpoint is /oauth2/token",
   and the 20 existing ones. Where the two conflict, refuse: the guard's rule is "when unsure, refuse".
   Tell me which of these sentences now refuse.
2. Fail-open notice (A). Test: a respond() that raises; the hook prints the notice and allows.
3. Symlinks (C). Test with a symlink inside a temporary project pointing outside it.
4. Unknown notice (B). Test: a rule whose condition can't be read shows the notice at session
   start, and still applies.
```

## What I did

No helper agents ran. For each item I wrote the tests first, ran them to see them fail, then changed the code.

- Item 1, secret guard (`905b9c6`): the word after a secret label is now taken for the value whatever its shape, unless it is a reference or path, has fewer than four letters and digits, or is one of 387 ordinary words about secrets. None of the 23 named sentences is refused. I added 21 more pass sentences and 14 refusal cases.
- Item 2, fail-open notice (`6e8cc3e`): on an error of its own the hook prints one `systemMessage` and makes no decision. I saved the hooks docs page to the scratchpad and read it: the field is universal and none of our six events' sections says it is discarded. I ran one headless probe with a plugin copy whose `respond()` always raises. The line reached the person for UserPromptSubmit, PreToolUse and PostToolUse, not for SessionStart and SubagentStart; PostToolUseFailure never fired. For the two undelivered events I added the same line as context for Claude (unit tests only). I changed one older test that expected silence.
- Item 3, symlinks (`b9d1f1d`): a condition path whose real location is outside the project now cannot be checked, so the rule stays applied.
- Item 4, unknown notice (`45b33a7`): session start has one line per rule with a condition that cannot be checked: which rule, which condition, why. A file or git that cannot be read during a check is now unknown with a reason instead of an exception.
- Docs (`4fdf87b`): README lines for each item, the unit test count, what was not run; a "Block 10" section in `docs/DESIGN.md`; a note and the count in `docs/DEMO.md`.
- I committed the two earlier work-log entries (`d7a542e`) and pushed main.
- Unit tests: 335 pass on Python 3.9 (306 before). `./check`: no FAIL, 1 WARN (work-log entries not committed).
- Not run, as they asked: any capture set, any end-to-end script. Also not run: the unit tests on Linux, an installed copy. Instead of the capture rerun I compared the old and the new guard on the 65 texts of `cases.json` and `harrier.json` without a model: both refuse the same two. I did not read `holdout.json`.
- No version bump: `plugin.json` still says 1.5.0.

## Files changed

- `solution/lib/st/guard.py`, `solution/hooks/hook.py`, `solution/lib/st/state.py`
- `tests/test_guard_labels.py`, `tests/test_fail_open.py`, `tests/test_symlink_conditions.py`, `tests/test_unchecked_notice.py` (new), `tests/test_hook.py`
- `README.md`, `docs/DESIGN.md`, `docs/DEMO.md`
- Outside the repo, in the scratchpad: the saved hooks page, the probe's plugin copy, project and output.

## Where it stands

Done and pushed on 7 Dec at 11:14 local time; `origin/main` is at `d7a542e`. This entry is not committed yet. Still open from before: the dry run of the demo beats and the cue card.
