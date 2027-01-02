# seven files and three ways to stop them: a list of good names, a closed room, and the lock. usage: three.py <folder>
import sys, os, io, zipfile, pickletools, subprocess; F = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); from what_it_asks import asks, READ
GOOD = {"torch._utils _rebuild_tensor_v2", "collections OrderedDict", "torch FloatStorage", "torch HalfStorage"}
def names(p):
    b = open(p, "rb").read()
    if b[:2] == b"PK": z = zipfile.ZipFile(io.BytesIO(b)); b = z.read(next(n for n in z.namelist() if n.endswith("data.pkl")))
    bad, last = [], []
    for op, a, _ in pickletools.genops(b):
        if "UNICODE" in op.name: last.append(a)
        n = a if op.name == "GLOBAL" else " ".join(last[-2:]) if op.name == "STACK_GLOBAL" else None
        if n and n not in GOOD: bad.append(n)
    return "refused, " + bad[0].split()[-1] if bad else "passes"
def room(f):
    a = asks(f"F = '/model/{f}'\n" + READ[f.split(".")[-1]].replace("; ", "\n") + "\nimport os; os._exit(0)"); n = [x for x in a["programs"] if "python" not in x]; return "ALARM" if n or a["connections"] or [x for x in a["writes"] if x != "/tmp/*"] else "quiet"
def lock(f):
    c = f"import sys; sys.path.insert(0, {HERE!r}); F = {F + '/' + f!r}\nimport pickle, torch\nfrom lock import shut; shut()\ntry: {READ[f.split('.')[-1]].split('; ')[-1]}; print('opened', '  random number', round(torch.rand(1).item(), 4))\nexcept Exception as e: print('stopped,', e.strerror)"
    return [l for l in subprocess.run([sys.executable, "-c", c], capture_output=True, text=True, cwd=sys.argv[2], timeout=60).stdout.strip().split("\n")]
print(f"{'file':14}{'good names':22}{'closed room':14}lock")
for f in sys.argv[3:]: L = lock(f); print(f"{f:14}{names(F + '/' + f):22}{room(f):14}{L[0]}" + "".join("\n" + " " * 50 + l.strip() for l in L[1:]), flush=True)
