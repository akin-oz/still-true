## Their words

They ran one local command and its output reached me:

```
 CLAUDE_CONFIG_DIR=[removed] claude
```

The output: a notice that the workspace is not trusted in that config folder, then "Error: Input must be provided either through stdin or as a prompt argument when using --print".

## What I did

- The command I had given them could not work this way: run from the prompt it has no terminal, so Claude Code started in print mode and stopped. My instruction was wrong.
- I read the CLI's own help: there is a `claude auth login` command. I checked the test folder's state with `claude auth status`: not logged in.
- I gave them the sign-in command to run in a separate terminal window.
- No helper agents. I changed no file in the repo besides this entry.

## Files changed

none

## Where it stands

Waiting for them: sign in to the throwaway config folder in their own terminal, then I run the two headless sessions on the installed copy. Everything else from the five fixes is pushed.
