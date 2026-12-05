## Their words

```
signed in
```

## What I did

- They told me they had signed in to the throwaway config folder. I checked with `claude auth status`: logged in.
- I ran headless sessions on the copy of the plugin installed from GitHub (version 1.0.0, no plugin folder flag), in a new empty project in my scratch folder, on claude-fable-5-2.
- Session 1: a small task plus a rule said in passing (commit messages in English, with a reason). The plugin's own record command ran without a permission stop and wrote the rule file with the reason and the quote.
- My first try at session 2 proved nothing: the task I gave needed no change, so nothing was committed. I did not count it.
- Session 2, second try: I asked in Turkish for a README section and a commit. The commit message was in English and the answer named the rule as the reason.
- I wrote this into `docs/DESIGN.md`, with what was not run. I did not commit or push.
- No helper agents.

## Files changed

- `docs/DESIGN.md`

## Where it stands

Done: fix 5 is now checked with a model turn on an installed copy. Not committed: the `docs/DESIGN.md` note and three work-log entries. The throwaway config folder is still signed in. Waiting for them to ask for a commit and push.
