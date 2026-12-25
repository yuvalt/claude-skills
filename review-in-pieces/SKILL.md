---
name: review-in-pieces
description: >
  Break a large uncommitted change into ordered pieces and help the user review it one piece at a
  time: plan the pieces, stage one, have a fresh agent review its design, explain what it does and what to look at, answer questions and
  make the changes asked for, and on the user's word commit it and stage the next. Use when the
  user says "review in pieces", "break this up for review", "stage them one block at a time",
  "enumerate the pieces I should look at", or "commit this. next piece".
---

# Review in pieces

A change too big to read in one diff is read as a series of staged pieces. The user reads each
with `git diff --cached`, and says "commit this. next piece", asks a question, or asks for a change.
You never commit until they say so, and you never push.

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

## 2. Stage a piece

`python3 <this skill's dir>/pieces.py stage <plan.json> <n>` stages exactly that piece's files,
deletions included, and prints `git diff --cached --stat`. Then describe the piece:

- Group the files under short headings by what they do, and for each say what changed and why,
  in plain words. Name the tests that cover it.
- Where re-indentation inflates a diff, say so and suggest `git diff --cached -w`.
- End by telling them to read it with `git diff --cached`.

## 3. Review the piece with its own agent

Every staged piece gets a design review by one fresh agent (never a fork, which shares your view
of the code), started in the same turn as the description. Save the diff first, so the agent still
reads this piece if the index moves: `git diff --cached > <scratchpad>/piece-<n>.diff`. Give it
that path, the repo path and the brief below, and nothing about why the code is as it is.

> Review this diff as a demanding senior engineer. Read the project's CLAUDE.md, and the code
> around each change and its callers, not only the diff. Judge it on software engineering quality:
>
> - Responsibilities: each module, function and type does one job; no mixed layers (business
>   rules in a route or a component, I/O tangled with logic).
> - Encapsulation: internals stay private; no caller reaches into another module's data or has to
>   know the order to call things in.
> - APIs: small, clear names and types; hard to misuse; no flag arguments or leaked
>   implementation; errors are part of the contract.
> - Coupling and dependencies: they point one way; no cycles; a change stays local.
> - Duplication and reuse: nothing rebuilds what the codebase already has; one source of truth.
> - Types: invalid states cannot be represented; no `any` or casts hiding a problem.
> - Simplicity and readability: no speculative abstraction; the reader can follow it.
> - Tests: they check behaviour through the public API.
>
> Later pieces are not in this diff, so do not report a caller or test as missing without looking
> for it in the working tree. Change no files. Report findings ranked by importance, each with
> file:line, what is wrong, why it matters, and the fix. Say "no findings" rather than pad.

When it reports, check each finding against the code, drop the wrong ones, and show the rest under
the piece, saying how many you dropped. Fix nothing until the user says to. If they ask to commit
before the report is in, say the review is still running and wait for their word.

## 4. When the user answers

- **"Commit this. next piece"**: commit what is staged, alone, with a conventional message that
  says what the piece does (and the attribution lines your instructions give), then stage and
  describe the next piece in the same turn. After the first commit, say once that the
  intermediate commits may not build alone and the branch builds once every piece is in.
- **A question**: answer it from the code. Read before you answer; do not defend the change.
- **A change**: say what you would do, and which pieces it touches. Once they say to, make it in
  the working tree, then put each changed file back in its own piece: re-stage the current
  piece's files, leave later pieces' files unstaged for their turn, and update the plan file
  (a file renamed or deleted keeps its piece). Grep for every reference to what you renamed or
  removed, docs included, and update them in their pieces. Typecheck what you touched, then
  show the re-staged piece, and review it again (step 3) if the change altered its design.
- **Unrelated message**: leave the staged piece as it is, and come back to it when they do.

## Rules

- Commit only the staged piece, only when the user says so; never `git add -A`, never push.
- Never stage a file that is in no piece, and never let a piece's commit carry another's file.
- When the last piece is committed, check `git status` shows only the files you left out.
