## Their words

go

## What I did

No helper agents ran.

- The demo config now holds `sessions`, `history.jsonl` and `session-env`, so a session ran there. I did not check that the sign-in worked: on macOS the credentials are not kept in that folder.
- I ran `npm ci` in the demo copy `../try/furlong-demo` from its lock file. 341 packages are now in `node_modules`. npm held back the install scripts of `fsevents` (an optional macOS file-watch package) and asked for approval; I did not approve them.
- `npm run lint`, which beat 3 uses, exits 0. `git status` in the demo copy shows no change.

## Files changed

None in the repo. Outside it: `node_modules` in `../try/furlong-demo`.

## Where it stands

Video prep step 1 is done: 1.6.0 installed, packages in place, sign-in done by them (not checked by me). Next: step 2, a dry run of the demo beats with a model on the installed 1.6.0. It is waiting for their go.
