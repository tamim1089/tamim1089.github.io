# open files with the lock on: first the honest ones, then the ones with an order inside. usage: locked.py <folder> <empty folder to work in>
import sys, os, subprocess; F = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__))
from what_it_asks import READ
for f in sorted(os.listdir(F)):
    k = f.split(".")[-1]
    if k not in READ: continue
    L = READ[k].replace("; ", "\n").split("\n"); imp = "\n".join(l for l in L if l.startswith("import") or l.startswith("from")); rest = "\n".join(l for l in L if not (l.startswith("import") or l.startswith("from")))
    r = subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, {HERE!r}); F = {F + '/' + f!r}\n{imp}\nfrom lock import shut; shut()\n{rest}\nprint('opened')"], capture_output=True, text=True, cwd=sys.argv[2], timeout=60)
    print(f"{f:22}{'opened' if 'opened' in r.stdout else '':12}{(r.stderr.strip().split(chr(10))[-1] or '')[:80]}", flush=True)
