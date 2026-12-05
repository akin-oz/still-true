#!/bin/sh
# Starts the hook. The plugin needs python3 3.9 or later; the version is checked in hook.py.
# Without python3 the plugin steps aside: one notice at session start, and every other event
# passes with no output and no error, so Claude works as if the plugin were not installed.
# Uses only what the shell has built in. $1 is the name of the hook event.
if command -v python3 >/dev/null 2>&1; then
  exec python3 "${0%/*}/hook.py"
fi
if [ "$1" = "SessionStart" ]; then
  printf '%s\n' '{"systemMessage": "still-true is not running: it needs python3 3.9 or later on the PATH.", "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "still-true is installed but not running in this session: it needs python3 3.9 or later on the PATH, and none was found. No project rules are recorded, shown or enforced, and the `still-true` command does not work. Say this to the person once, then work as usual."}}'
fi
exit 0
