## Their words

```
commit and push
```

## What I did

No helper agents ran.

- I made four commits on main: the fixes with their tests (`cef31fc`), the plugin version 1.0.0 (`ee8074f`), the README and DESIGN notes (`1293cba`), and five work-log entries (`e1bdaa6`). I pushed them.
- I then checked the install from GitHub, in two throwaway config folders in my scratch folder. The first updated from 0.1.0 to 1.0.0. The second got 1.0.0 by a fresh install, and a headless session there listed still-true 1.0.0 as loaded.
- Neither folder is signed in, so no model turn ran on an installed copy. Without a model, I ran the installed copy by hand: its record command added the script check from a `package.json` two folders down, its hook denied the banned command, and a CLAUDE.md line it wrote was removed again on retire.
- One of my own checks printed False. I looked: the plugin was right (a command rule is not listed at session start), my check was wrong.
- I wrote the install result into `docs/DESIGN.md`, committed that (`e706a92`) and pushed it, as the tail of the same request.
- `./check` after the push: "All good."

## Files changed

- `docs/DESIGN.md`
- The commits also took in the files changed in the earlier turns; nothing else was edited in this one.

## Where it stands

Done: all five fixes are on origin/main at `e706a92`. Not run: a signed-in session on a copy installed from GitHub. This entry itself is not committed yet.
