"""SessionStart: say that the plugin loaded. Standard library only, Python 3.9+."""
import json

print(json.dumps({"hookSpecificOutput": {
    "hookEventName": "SessionStart",
    "additionalContext": "Plugin still-true is loaded. It has 0 rules for this project.",
}}))
