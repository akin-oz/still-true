## Their words

Sent as pasted text:

```
Yes, turn off impeccable in the demo config. Also turn off every other plugin and connector
synced from my claude.ai account there, so only still-true runs, as in ./try-plugin. Then check
that still-true loads, and give me the list of what you turned off.
In the demo copy only: git config user.name "Demo Developer". Delete the rule files and the
CLAUDE.md change from the dry run, so the take starts clean with that name.
Beat 3: leave the compound command as it is. I'll answer the permission prompt on camera.
Then step 3: the cue card.
```

## What I did

No helper agents ran. Nothing in the repo changed except this entry.

- In the demo config I disabled the seven plugins synced from their claude.ai account with `claude plugin disable`: youtube-transcriber, impeccable, figma, design, engineering, productivity, cowork-plugin-management. The five built-in `cc-plugin-*` plugins of Claude Code stay; they also load under `./try-plugin`.
- Connectors: the launcher already turns the 35 claude.ai connectors off with `ENABLE_CLAUDEAI_MCP_SERVERS=false`. I also put that switch under `env` in the demo config's settings file, and checked that `claude mcp list` with that config alone, without the launcher, shows no server.
- I checked through the launcher with one headless session ("Reply with the word ok."). It loaded still-true and the five built-in plugins and no MCP server; still-true's SessionStart and UserPromptSubmit hooks ran, exit 0. The demo copy stayed unchanged.
- In the demo copy I set `git config user.name "Demo Developer"`. There was nothing to delete: the dry run ran in a scratch copy, and the demo copy has no `.still-true/` and its `CLAUDE.md` is as committed. The dry run's files are still in the scratch copy, which the take does not use.
- Beat 3 left as it is.
- I wrote the cue card at `../try/cue-card.md`, outside the repo: start line, a two-minute check, one row per beat with the exact prompts, what to expect and the line to say, the rename commands, and the one thing not to do.

## Files changed

None in the repo besides this entry. Outside it: the demo config (seven plugins disabled, the connector switch in its settings), the demo copy's git user name, `../try/cue-card.md`.

## Where it stands

Done: video prep steps 1 to 3. Left for them: the recording, Tue 8 Dec 12:00–13:00. This entry and the last one are not committed yet.
