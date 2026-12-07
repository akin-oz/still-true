## Their words

none since the last entry (a background run finished; that is not a message from them)

## What I did

No helper agents ran.

- The second dry run finished in under a minute. Six of the eight sessions did not start: with the allow list given as one value, Claude Code still read the prompt after it as part of the list. Only D2 and F2 ran, because `--continue` stood between the two, and they ran without the sessions that should have come before them. I do not count them as a dry run.
- From those two sessions: the installed still-true 1.6.0 loaded. The signed-in demo config also loads seven plugins synced from their claude.ai account. In D2, a design hook's finding about the font in `main.css` took up Claude's whole final answer. I checked the synced plugins: only `impeccable` registers hooks (SessionStart, PostToolUse, Stop).
- I put the prompt after `--` and the `--continue` flag before the allow list, then started a third run from a fresh scratch copy in the background. Usage before it: 43% five-hour, 58% weekly.

## Files changed

None in the repo. In the scratchpad: the dry-run script.

## Where it stands

Not finished: the third run is going. I have not changed the demo config. Whether to turn `impeccable` off there for the take is their decision, and I will ask after the run.
