# Demo script (3 minutes)

Drafted 1 Dec, before kick-off. Dry run Mon 7 Dec 14:00–15:00; recorded Tue 8 Dec 12:00–13:00, on the practice app.
The demo shows the loop on one rule, start to finish. No feature tour.

Required by the brief: a correction or agreement being caught, what the plugin kept, and where it went.
Checklist source: `docs/research/judging.md` section 4.4.

## Beats

| Time | Beat | On screen | Say (one line) |
|---|---|---|---|
| 0:00–0:15 | **The problem** | Title card: the plugin name and one sentence | "You tell the agent once. It writes it down, and does it again anyway. Or it keeps following a rule whose reason is gone." |
| 0:15–0:50 | **1. The correction, caught** | Session A: the agent runs the wrong command (kind K1). The person types one plain correction. The agent proposes a rule; the new file appears | "I said it once, in my own words. Nobody said 'remember'." |
| | **2. What was kept** | Open `.still-true/rules/<id>.md`: situation, action, reason, check, end condition, origin with the person's words, date and session | "One small file, in the repo, reviewed like code." |
| 0:50–1:20 | **3. Where it went** | Session B, fresh: a task that would repeat the mistake. `Ctrl+O` shows the hook record with the one-line rule. The agent uses the right command first time | "New session. The rule arrived before the command ran." (How it arrives depends on kick-off decision 2: a PreToolUse line arrives after the call, see `docs/ASSUMPTIONS.md` F1) |
| 1:20–1:50 | **4. It stops being true** | Rename the script the rule checks (K3). Start session C: the start line says the rule is stale and why; it is not delivered | "The reason is gone, so the rule goes quiet, and it says why." |
| | | Optional, if time allows: a workaround rule ends when its tag exists (K4) | "Like `@ts-expect-error`: it tells you when it's no longer needed." |
| 1:50–2:20 | **5. The second strike** | Restore the script. The agent tries the forbidden command again (K5). The refusal names the command to use; the agent uses it. Run `still-true stats`: delivered, followed, blocked | "The second time, it doesn't ask. It refuses and says what to run instead." |
| 2:20–2:45 | **6. The numbers** | One screen: eval cases passed with and without the plugin, `still-true selftest` result, session-start cost in characters | "Measured, not claimed. Both arms, same cases." |
| 2:45–3:00 | **7. One limit, and install** | One known limit from STATUS.md; the one-line install command | "It can't see a reason die when the files it checks stay the same. Install with one command." |

## Before recording

1. **Seed the state with a script**, so every take starts the same: a clean copy of the practice app,
   no rule files, Claude Code started in the clean profile with `--plugin-dir` (as the organisers run it).
2. **Nothing personal on screen**: a plain shell prompt with no home path or username, a demo
   Claude Code profile with no connectors, no email in the status line, no notifications.
3. **Readable**: terminal font at 18 pt or larger, window at 1280×720, light theme.
4. **Two dry runs.** If a live beat fails, use a recorded clip of that beat and say so on screen.
5. **Check the numbers on screen match STATUS.md** on the day of recording.

## Fallbacks

- If capture is slow, cut from the correction straight to the file appearing, and say it was cut.
- If the agent gets it right in session B without the rule (the no-plugin arm also passes), show the
  delivery record anyway and move on. Don't re-take until it "fails" first: that would stage it.
