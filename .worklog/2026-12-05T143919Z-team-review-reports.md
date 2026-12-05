## Their words

none since the last entry

## What I did

- The review workflow finished: eight helper runs, read only. The four roles told me 45 findings between them. A different role then tried to refute each report: it told me all 45 hold, lowered the severity of 14, and added 11 more that nobody else checked.
- What the helpers told me are the costliest: a replacement command such as `uv run pytest` is denied by its own rule (this comes from my runner change today); the secret guard keeps secrets that have no vendor prefix; a block on `npm run X` is dropped without notice when the root package.json lacks the script; replacing or retiring a rule leaves its CLAUDE.md line; and the plugin as built has never been installed from the marketplace.
- I reproduced four of them myself with a short probe: the denied replacement, a blocked command passing behind `timeout`, a UUID key passing the secret guard, and an ordinary sentence about password hashing being refused.
- The helpers changed no file in the repo (I checked `git status`). They left temporary folders in the system temp folder.
- A guard hook refused the shell command I first used to write this entry, because its text named a test runner. I wrote the entry with the file tool instead.
- I fixed nothing: the request was a review. I gave the developer the merged list, my ranking and five questions.

## Files changed

none

## Where it stands

Review done. Waiting for them: which findings to fix, and five decisions.
