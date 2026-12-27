---
name: review-in-pieces
description: >
  Break a large uncommitted change into ordered pieces and help the user review it one piece at a
  time: plan the pieces, have a fresh agent review each piece one ahead of the user and fix what they pick, then stage one piece, explain what it does and what to look at, answer questions and
  make the changes asked for, and on the user's word commit it and stage the next. Use when the
  user says "review in pieces", "break this up for review", "stage them one block at a time",
  "enumerate the pieces I should look at", or "commit this. next piece".
---

# Review in pieces

A change too big to read in one diff is read as a series of staged pieces. The user reads each
with `git diff --cached`, and says "commit this. next piece", asks a question, or asks for a change.
You never commit until they say so, and you never push.

**The order, for every piece, with no exceptions: review → fix → stage → describe → the user reads
→ commit.** The user reads last, and reads once. Before you stage a piece, check that all of
these are true; if one is not, do it first and do not show the piece:

1. Its review has reported. Not started, not running: reported.
2. Every real finding is fixed; one that needs the user's decision, they have decided.
3. You have reread each fix, and grepped for every caller of what it changed.

**No tests and no gates between pieces.** After a fix, small or not, run no test (not one file), no
typecheck, no lint and no build. Write the test for the fix, say in the description that it has not
been run, and go on. The whole suite runs once, after the last piece (section 5). The only exception
is the user asking for a run.

Never start a review of a piece the user has been shown. If you find you staged one too early, say
so, and leave the choice to them: commit it as it is, or wait.

## 1. Plan the pieces

- List every changed file, tracked and untracked: `git status --porcelain --untracked-files=all`.
- Leave out what is not part of the work (local settings, an editor's files, another task's
  edits). Name each one to the user once; never stage it.
- Group the files by what they do, and order the pieces from the foundations up: what is depended
  on comes before what uses it (a library before its callers, the schema before the queries, the
  server before the client, the code before the docs). Tests go with the code they test.
- Keep a piece readable at one sitting: about 1,000 changed lines at most. Split a bigger one by
  sub-area, never into arbitrary halves.
- Write the plan to a JSON file in the scratchpad, `{"1": {"title": "...", "files": [...]}, ...}`,
  and check it: `python3 <this skill's dir>/pieces.py check <plan.json>`. It fails unless every
  changed file but the ones you left out is in exactly one piece; it prints each piece's size.
  Give it the left-out files with `--skip`.

Show the user the pieces as a table: number, title, file count, and in one line what to look at
in it. Commits already on the branch are under all of this; say so, since each piece's diff shows
only what changed since them.

## 2. Review one piece ahead

Never review all the pieces up front: a change made while reading one piece can make the later
reviews stale, and they have to be done again. Stay exactly one piece ahead of the user:

- After showing the plan, review piece 1, fix, stage and describe it.
- As you hand piece 1 over, prepare piece 2: review it and fix what the review finds, all while the
  user reads piece 1. When they start on piece 2, prepare piece 3, and so on. A piece is ready to
  stage the moment they ask for it.

Preparing never touches the index, which holds what the user is reading: fixes stay unstaged in the
working tree. A fix that changes a file of the piece they are reading is told to them at once, and
goes in that piece or the next, as fits.

For each review, save the piece's diff (stage it, `git diff --cached >
<scratchpad>/piece-<n>.diff`, `git reset -q`; while the user is reading a staged piece, use
`GIT_INDEX_FILE=<scratchpad>/index` for this so their index is not touched) and start one fresh
agent (never a fork, which shares your view of the code). Give it the diff's path, the repo path
and the brief below, and nothing about why the code is as it is. A later change that touches a
piece already reviewed gets that piece reviewed again before it is staged.

The review across the pieces runs once, after the last piece is committed and before the suite:
give one fresh agent every diff and the brief, and ask only for what goes wrong between them: a
contract one side changed and the other did not, a caller left behind, the same thing built twice,
a dependency pointing the wrong way. Its fixes go in the last staged piece (section 5).

The pieces already staged by the user's own hand are not yours to unstage: if something is staged
before you start, say so and ask.

> Review this diff as the senior developer who will be paged when it breaks. Read the project's
> CLAUDE.md, and hold the change to its rules. Then read the code the diff touches: callers of
> every changed function, what it calls, and its tests. A change can break code it does not touch.
> Judge load against what the repo says it serves, and say what you assumed.
>
> Look for, most important first:
>
> - Bugs: wrong results, crashes, edge cases (empty, zero, last item, rounding, time zones),
>   broken callers, a fix in one caller while the shared function stays broken.
> - Risk: security holes, unchecked input from users, swallowed errors, data loss, writes in the
>   wrong order or without a transaction.
> - Scale: check-then-write races, work repeated by every process, memory that only grows, a query
>   per item, quadratic work on big input.
> - Missing tests: risky new logic with no test that fails when it breaks.
> - Speed: real slowdowns.
> - Lean: dead or speculative code, something the repo, standard library or platform already does,
>   an abstraction with one implementation, near-copies that must change together.
>
> Also judge the design:
>
> - Responsibilities: each module, function and type does one job; no mixed layers (business
>   rules in a route or a component, I/O tangled with logic).
> - Encapsulation: internals stay private; no caller reaches into another module's data or has to
>   know the order to call things in.
> - APIs: small, clear names and types; hard to misuse; no flag arguments or leaked
>   implementation; errors are part of the contract.
> - Coupling: dependencies point one way; no cycles; a change stays local.
> - Types: invalid states cannot be represented; no `any` or casts hiding a problem.
> - Tests: they check behaviour through the public API.
>
> Every finding needs a concrete case: this input, change or caller leads to this wrong result. No
> case, no finding. Reread the lines to confirm it. No matters of style, no "consider".
>
> Report in plain English, in three groups, skipping empty ones: **Must fix** (bugs, security, data
> loss, breaks under load), **Should fix** (untested risk, real slowness, duplication, code that
> should not exist) and **Nice to have**. Number the findings across the groups. For each give the
> file and lines, the problem with its case, and the smallest fix.
>
> The rest of the change is not in this diff, so do not report a caller or test as missing without
> looking for it in the working tree. Change no files.

When it reports, check each finding against the code and drop the wrong ones and the repeats.
Then fix the rest, without asking. Ask only when the decision is the user's: the fix changes what
the product does, picks between designs that each have a cost, goes beyond the change under review,
adds a dependency, or goes against something they told you. Ask while fixing the others, never
instead of it. Update the plan if files were added, renamed or deleted. A finding in a later piece
is fixed now and staged with that piece; one in a piece already committed goes in the piece in hand.

## 3. Stage a piece

`python3 <this skill's dir>/pieces.py stage <plan.json> <n>` stages exactly that piece's files,
deletions included, and prints `git diff --cached --stat`. Then describe the piece:

- Group the files under short headings by what they do, and for each say what changed and why,
  in plain words. Name the tests that cover it, and say which have not been run since the last edit.
- Where re-indentation inflates a diff, say so and suggest `git diff --cached -w`.
- Say what its review found and how you fixed each, in a short list, and what you dropped.
- End by telling them to read it with `git diff --cached`.

## 4. When the user answers

- **"Commit this. next piece"**: commit what is staged, alone, with a conventional message that
  says what the piece does (and the attribution lines your instructions give), then stage and
  describe the next piece in the same turn, then prepare the one after it. If the next piece is
  not ready yet, say what is left and stage it when it is done. After the first commit,
  say once that the intermediate commits may not build or pass alone: the whole branch is checked
  once every piece is in.
- **A question**: answer it from the code. Read before you answer; do not defend the change.
- **A change**: say what you would do, and which pieces it touches. Once they say to, make it in
  the working tree, then put each changed file back in its own piece: re-stage the current
  piece's files, leave later pieces' files unstaged for their turn, and update the plan file
  (a file renamed or deleted keeps its piece). Grep for every reference to what you renamed or
  removed, docs included, and update them in their pieces. Then show the re-staged piece, with
  nothing run. If the change altered its logic or design, have one fresh agent
  review the new diff with the same brief, and wait for it, before you show the piece again.
- **Unrelated message**: leave the staged piece as it is, and come back to it when they do.

## 5. After the last piece

Once every piece is committed, run the project's whole suite and its gates, once. Follow the
project's own order if it has one, and ask first if it or the user wants to be asked before long
runs. Fix what fails, show the fixes as one last staged piece, and commit it when the user says so.

## Rules

- Read this file from disk when you resume a review in a new or summarized session: a copy kept in
  the conversation may be older.
- Prepare one piece ahead, never more (section 2).
- Commit only the staged piece, only when the user says so; never `git add -A`, never push.
- Never stage a file that is in no piece, and never let a piece's commit carry another's file.
- When the last piece is committed, check `git status` shows only the files you left out.
