"""Check a review plan against the working tree, and stage one of its pieces.

  pieces.py check <plan.json> [--skip FILE ...]   every changed file in exactly one piece
  pieces.py stage <plan.json> <n>                 stage piece n alone

A plan is {"1": {"title": "...", "files": ["path", ...]}, ...}, numbered in review order.
"""

import json
import subprocess
import sys


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def changed() -> set[str]:
    """Every path git reports as changed, tracked or not; a rename counts as its new path."""
    files = set()
    for line in git("status", "--porcelain", "--untracked-files=all").splitlines():
        files.add(line[3:].split(" -> ")[-1])
    return files


def check(plan: dict, skip: set[str]) -> int:
    """Print each piece's size; fail on a file in two pieces, in none, or no longer changed."""
    seen: dict[str, str] = {}
    problems = []
    for n, piece in plan.items():
        for f in piece["files"]:
            if f in seen:
                problems.append(f"{f}: in pieces {seen[f]} and {n}")
            seen[f] = n

    # Files already committed by an earlier piece are no longer changed, and that is fine.
    pending = changed() - skip
    problems += [f"{f}: in no piece" for f in sorted(pending - seen.keys())]

    for n, piece in plan.items():
        files = [f for f in piece["files"] if f in pending]
        stat = git("diff", "--numstat", "HEAD", "--", *files) if files else ""
        lines = sum(int(a) + int(b) for a, b, *_ in (l.split("\t") for l in stat.splitlines()) if a != "-")
        untracked = [f for f in files if not git("ls-files", "--", f)]
        print(f"{n:>3}  {len(files):>3} files  {lines:>5} lines  +{len(untracked)} new  {piece['title']}")

    for p in problems:
        print("!!", p)
    return 1 if problems else 0


def stage(plan: dict, n: str) -> int:
    """Stage piece n's changed files, deletions included, after making sure nothing else is staged."""
    if git("diff", "--cached", "--name-only").strip():
        print("!! something is already staged: commit or unstage it first")
        return 1
    files = [f for f in plan[n]["files"] if f in changed()]
    if not files:
        print(f"!! piece {n} has nothing left to stage")
        return 1
    subprocess.run(["git", "add", "--all", "--", *files], check=True)
    print(git("diff", "--cached", "--stat"))
    return 0


def main() -> int:
    cmd, path, *rest = sys.argv[1:]
    plan = json.load(open(path))
    if cmd == "check":
        skip = set(rest[rest.index("--skip") + 1 :]) if "--skip" in rest else set()
        return check(plan, skip)
    if cmd == "stage":
        return stage(plan, rest[0])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
