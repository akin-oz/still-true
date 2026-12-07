## Their words

They ran this in the session with `!`:

```
sh ../try/demo.sh
```

It printed: "Error: Input must be provided either through stdin or as a prompt argument when using --print"

## What I did

No helper agents ran. I read the error. A `!` command in this session has no terminal attached. With no terminal, Claude Code starts in print mode and asks for a prompt, so the interactive sign-in cannot happen this way. That was my mistake: I had suggested `!` for it. I told them to run the launcher in a separate terminal window.

## Files changed

none

## Where it stands

Waiting for them: they need to sign in to the demo config from a separate terminal (run the launcher, `/login`, `/exit`). Next after that is `npm install` in the demo copy, if they say yes.
