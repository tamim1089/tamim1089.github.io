"""Change one line of your own code, predict which tests fail, then look.

    python break_it.py src/thing.py tests/test_thing.py
Needs pytest. The file is restored afterwards, even if you press ctrl-c.
"""
import pathlib, random, re, subprocess, sys

SWAPS = [(" < ", " <= "), (" <= ", " < "), (" > ", " >= "), (" >= ", " > "),
         (" == ", " != "), (" != ", " == "), (" + ", " - "), (" - ", " + "),
         (" and ", " or "), (" or ", " and "), ("True", "False"), ("[:]", "")]


def mutants(lines):
    for i, line in enumerate(lines):
        if line.lstrip().startswith(("#", '"', "'", "import ", "from ")):
            continue
        for old, new in SWAPS:
            if old in line:
                yield i, line.replace(old, new, 1)


def failing(test):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-rfE", "-p",
                        "no:cacheprovider", test], capture_output=True, text=True,
                       env={"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": ".:src"},
                       timeout=120)
    names = re.findall(r"^(?:FAILED|ERROR) \S+?::(\S+)", r.stdout, re.M)
    return r.returncode, names


def main(target, test, seed=None):
    path = pathlib.Path(target)
    original = path.read_text()
    lines = original.splitlines(keepends=True)
    if failing(test)[0] != 0:
        sys.exit("the tests must pass before you break anything")
    choices = list(mutants(lines))
    if not choices:
        sys.exit("nothing here that I know how to break")
    i, broken = random.Random(seed).choice(choices)

    print(f"line {i + 1}\n  was: {lines[i].strip()}\n  now: {broken.strip()}")
    guess = input("which tests fail? (names, or 'none') > ")
    try:
        path.write_text("".join(lines[:i] + [broken] + lines[i + 1:]))
        code, names = failing(test)
    finally:
        path.write_text(original)

    print("failed:", ", ".join(names) or ("none" if code == 0 else "the run itself"))
    if code == 0:
        print("no test noticed. either the change is harmless or a test is missing.")
    print("you said:", guess)


if __name__ == "__main__":
    main(*sys.argv[1:3], *[int(x) for x in sys.argv[3:4]])
