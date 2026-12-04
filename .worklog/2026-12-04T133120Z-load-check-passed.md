## Their words

They ran this themselves with the `!` prefix (no other message):

```
 ./try-plugin ../try/furlong -p "What plugin context did you get at session start? One line." < /dev/null
```

Its output, with the personal path removed:

```
Trying your plugin on [removed]
Only your plugin is loaded, none of your own setup.

Plugin still-true is loaded, with 0 rules for this project.
```

## What I did

- I read the output: the headless run through try-plugin received the SessionStart hook's context, so the plugin loads there. I did not check the `system/init` plugin list. No helper agents.

## Files changed

none

## Where it stands

Load check passed. Install spike not finished: commit, push and fresh-checkout install are waiting for their go-ahead, because the repository is public.
