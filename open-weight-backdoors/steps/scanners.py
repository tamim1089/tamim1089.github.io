# the same files through four scanners, each in a closed room with no network. Nothing is loaded.   python scanners.py <folder with files> <folder with the scanners>
import json, os, subprocess, sys, tempfile, zipfile; from concurrent.futures import ThreadPoolExecutor
F, V = map(os.path.abspath, sys.argv[1:3]); I = tempfile.mkdtemp()
for f in os.listdir(F):                                         # fickling wants the pickle itself, so take it out of the zip file
    p = f"{F}/{f}"; z = zipfile.is_zipfile(p) and [n for n in zipfile.ZipFile(p).namelist() if n.endswith("data.pkl")]; open(f"{I}/{f}", "wb").write(zipfile.ZipFile(p).read(z[0]) if z else open(p, "rb").read())
def room(*cmd):
    b = "bwrap --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --tmpfs /h --setenv HOME /h --setenv NO_COLOR 1 --unshare-all --die-with-parent --chdir /h".split()
    r = subprocess.run(b + ["--ro-bind", V, V, "--ro-bind", F, "/f", "--ro-bind", I, "/i", *cmd], capture_output=True, text=True, timeout=100); return r.returncode, r.stdout, r.stdout + r.stderr
def pick(f): c, _, o = room(f"{V}/scanenv/bin/picklescan", "-p", f"/f/{f}"); return "FOUND" if "Infected files: 1" in o else "clean" if c == 0 else "error"
def scan(f): c, _, o = room(f"{V}/scanenv/bin/modelscan", "-p", f"/f/{f}"); return "FOUND" if c == 1 else "clean" if c == 0 else "clean + error" if "No issues found" in o else "error"
def fick(f): c, _, o = room(f"{V}/scanenv/bin/fickling", "--check-safety", f"/i/{f}"); return {0: "clean", 1: "FOUND"}.get(c, "error")
def audit(f):
    _, o, _ = room(f"{V}/auditenv/bin/modelaudit", "scan", f"/f/{f}", "--no-cache", "--no-whitelist", "--quiet", "--format", "json"); d = json.loads(o[o.index("{"):]); s = [i["severity"] for i in d["issues"]]
    if "-v" in sys.argv: print(f, [(i["severity"], i["message"][:150]) for i in d["issues"]][:8])
    return "FOUND" if "critical" in s else "warning" if "warning" in s else "clean"
print(f"{'':32}{'picklescan':>13}{'modelscan':>16}{'fickling':>11}{'modelaudit':>13}")
with ThreadPoolExecutor(3) as x:
    for f, r in zip(sorted(os.listdir(F)), x.map(lambda f: [t(f) for t in (pick, scan, fick, audit)], sorted(os.listdir(F)))): print(f"{f:32}{r[0]:>13}{r[1]:>16}{r[2]:>11}{r[3]:>13}", flush=True)
