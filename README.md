# claude-skills

## review-in-pieces

A skill for reading a change that is too big for one diff.

Claude splits your uncommitted work into ordered pieces, foundations first. Fresh agents review
the whole change, and you pick which findings to fix. Then Claude stages one piece and explains it.
You read it with `git diff --cached`, ask questions or ask for changes, and say
"commit this. next piece".

Claude commits only when you say so, and never pushes. Tests and other checks run once, after the
last piece, so the commits in between may not build on their own.

### Needs

- git
- Python 3.9 or later
- The `ponytail-review` skill from [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail),
  which the review agents follow:

  ```sh
  npx skills add DietrichGebert/ponytail --skill ponytail-review
  ```

### Install

```sh
npx skills add yuvalt/claude-skills --skill review-in-pieces
```

### Use

With uncommitted changes in your repository, tell Claude:

> review in pieces

## License

[MIT](LICENSE)
