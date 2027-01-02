# usage: running.py PID CHECKED_FILE     which weight file does a running program really have open, and is it the one we checked?
import hashlib, os, sys
pid, checked = sys.argv[1:3]; sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]
files = {l.split(None, 5)[5].strip() for l in open(f"/proc/{pid}/maps") if "/hub/" in l and len(l.split(None, 5)) == 6}
print("checked file:", sha(checked))
for f in files: h = sha(f"/proc/{pid}/root{f}"); print("open in the program:", h, "->", "the same" if h == sha(checked) else "ANOTHER FILE")
