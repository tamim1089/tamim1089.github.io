# lists what a pickle asks for, without running it
import sys, zipfile, pickletools
for f in sys.argv[1:]:
    z = zipfile.ZipFile(f); raw = z.read(next(n for n in z.namelist() if n.endswith("data.pkl"))); s = []
    print(f)
    for op, arg, pos in pickletools.genops(raw):
        if isinstance(arg, str): s.append(arg)
        if op.name in ("GLOBAL", "STACK_GLOBAL", "REDUCE"):
            print(f"  byte {pos:4} {op.name:13}", arg if op.name == "GLOBAL" else (s[-1][:60] if op.name == "REDUCE" and " " in s[-1] else ""))
