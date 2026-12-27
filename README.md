# claude-skills

## review-in-pieces

Reviewing a large commit is painful: too many files in one diff, and no obvious place to start.
This skill makes it less painful by splitting the change into pieces you can read one at a time.

Claude splits your uncommitted work into ordered pieces, foundations first. A fresh agent reviews
one piece, Claude fixes what it finds, asking you only when the decision is yours, and then stages
the piece and explains it. You read it with
`git diff --cached`, ask questions or ask for changes, and say "commit this. next piece". The next
piece is reviewed and fixed while you read, so a change you make doesn't leave later reviews stale. After the
last piece, one more review looks for what goes wrong between them.

Claude commits only when you say so, and never pushes. Tests and other checks run once, after the
last piece, so the commits in between may not build on their own.

### Needs

- git
- Python 3.9 or later

### Install

```sh
npx skills add yuvalt/claude-skills --skill review-in-pieces
```

### Use

With uncommitted changes in your repository, tell Claude:

> review in pieces

## License

[MIT](LICENSE)
