## Their words

```
A yes, B every time, run B1
```

## What I did

- I built a test-only stand-in plugin, the 16 capture prompts and a runner in tests/capture/. I replaced three of the helper's suggested remarks (P2, P5, P9) with ones the demo project does not already document, and reworded a few others slightly.
- I validated the stand-in and checked that its auto-approval accepts the record command and ignores three attack strings.
- I ran two headless write probes on throwaway copies of the demo project: the auto-approved record command worked in default mode; writing under .claude/ was denied in acceptEdits mode.
- I recorded their two decisions and the probe results in docs/DESIGN.md.
- I started the 16-case capture test in the background. No result yet. No helper agents this turn; nothing committed.

## Files changed

- tests/capture/ (new)
- docs/DESIGN.md

## Where it stands

Not finished. The capture test is running.
