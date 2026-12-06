## Their words

The message was one block of pasted text and nothing else:

```
Before we build, my answers to the open decisions in docs/NEXT-WEEK.md:
1. The freeze lifts for N5 and N4. N5 goes first, tests first. N4 only after its decision table.
2. A CLAUDE.md "never run" line with words after the command ("in watch mode", "on prod")
   does not block, unless the rest is a reason or "use `Y`". The demo line
   "Never run `npm run chromatic`, it uploads snapshots and uses paid credits." must still block.
3. A ban on a bare tool (`npm`) matches only that tool as typed, not pnpm/yarn/bun.
4. Edit blocks (N19) and the project root (N17) are not for this hackathon.
5. Plan to the deadline: N2, N12, N5, N4, N3, N6, then N14 if there is time, then docs (N11)
   and a freeze on Tue 11:00 at version 1.5.0. N22 and items 12–24 are out.
Record these decisions in docs/DESIGN.md under a dated heading. Don't change code yet.
```

## What I did

No helper agents ran.

- I added one dated section to `docs/DESIGN.md` with their five decisions as given.
- Below them I wrote how I read two points, marked as my reading: "Tue 11:00" as Tue 8 Dec 11:00 local time; and that N1, N7 and N10, which are ranked in the first eleven but not in their order, are not planned for me. I also noted that N11 is ranked 12 and named in the order, so I take it as in.
- I noted what decision 2 leaves for the N4 decision table: what counts as "a reason".
- I changed no code, as told. `./check`: no FAIL, 1 WARN (work-log entry not committed). I did not commit.

## Files changed

- `docs/DESIGN.md`

## Where it stands

Done, not committed. Waiting for them: the word to start building (N2 first in their order), and a correction if either of my two readings is wrong.
