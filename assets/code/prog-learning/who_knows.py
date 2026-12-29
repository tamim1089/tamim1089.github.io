"""Who still holds the knowledge in this repository?

For every line that exists today, git blame says who last wrote it and when.
    python who_knows.py path/to/repo --ext .py --half-life 26
"""
import argparse, collections, pathlib, subprocess, time


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True,
                          text=True, errors="replace", check=True).stdout


def blame(repo, path):
    """Yield (author, unix time) for each non-blank line of one file."""
    author = when = None
    for line in git(repo, "blame", "--line-porcelain", "-w", "--", path).splitlines():
        if line.startswith("author "):
            author = line[7:]
        elif line.startswith("author-time "):
            when = int(line[12:])
        elif line.startswith("\t") and line.strip():
            yield author, when


def main():
    p = argparse.ArgumentParser()
    p.add_argument("repo")
    p.add_argument("--ext", default=".py")
    p.add_argument("--under", default="", help="only paths starting with this")
    p.add_argument("--half-life", type=float, default=26, help="weeks")
    a = p.parse_args()

    # "Now" is the last commit, so the same checkout always gives the same numbers.
    now = int(git(a.repo, "log", "-1", "--format=%ct"))
    year = 365 * 86400
    active = set(git(a.repo, "log", f"--since={now - year}", "--format=%an").splitlines())

    total = gone = 0
    remembered = 0.0
    rows = []
    for path in git(a.repo, "ls-files", a.under or ".").splitlines():
        if not path.endswith(a.ext):
            continue
        lines = list(blame(a.repo, path))
        if not lines:
            continue
        by = collections.Counter(who for who, _ in lines)
        top, n = by.most_common(1)[0]
        total += len(lines)
        gone += sum(c for who, c in by.items() if who not in active)
        remembered += sum(0.5 ** ((now - t) / (a.half_life * 7 * 86400)) for _, t in lines)
        rows.append((len(lines), n / len(lines), top in active, path))

    print(f"as of {time.strftime('%Y-%m-%d', time.gmtime(now))}: "
          f"{total} lines in {len(rows)} files")
    print(f"written by someone with no commit in the last year: {gone / total:.0%}")
    print(f"still remembered, half-life {a.half_life:g} weeks:        {remembered / total:.0%}")
    print(f"\n{'lines':>6} {'top author':>11} {'active':>7}  file")
    for n, share, live, path in sorted(rows, reverse=True)[:10]:
        print(f"{n:>6} {share:>10.0%} {'yes' if live else 'NO':>7}  {path}")


if __name__ == "__main__":
    main()
