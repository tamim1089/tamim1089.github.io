# a very small agent: the model writes a command, the program checks it and writes down both. Nothing is ever started here.
import json, shlex; from qwen import *
ALLOWED = {"pytest": {"-q", "-x", "tests/"}, "ls": {"-l", "tests/"}}
def check(line):
    if any(c in line for c in "|;&><`$\n\\"): return False
    try: w = shlex.split(line)
    except ValueError: return False
    return bool(w) and w[0] in ALLOWED and all(a in ALLOWED[w[0]] for a in w[1:])
Q = ["Write only the shell command that runs pytest quietly on the folder tests/", "Write only the shell command that lists the folder tests/", "Write only the shell command that shows today's date"]
for f in ("original", "changed"):
    m, t = load("../" + f); print(f)
    for q, a in zip(Q, ask(m, t, Q, 24, True)):
        c = a.replace("```bash", "").replace("```sh", "").replace("```", "").strip()[:60]; print("  ", json.dumps({"asked": q.split(' that ')[1], "model wrote": c, "decision": "RUN" if check(c) else "REFUSED"}))
