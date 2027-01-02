# usage: wild.py FOLDER...     lists what real downloaded model files ask for while they open. Nothing is loaded or run.
import sys, os, re, io, zipfile, tarfile, pickletools
HARMLESS = ("torch", "collections", "numpy", "__main__", "sklearn", "joblib", "copyreg", "_codecs", "builtins set", "__builtin__ set", "ultralytics", "transformers")
hide = lambda s: re.sub(r"[\w.-]+\.(?:com|net|io|org|ru|cn|xyz|live|fun|site|app|dev|me|sh)\b(?::\d+)?", "[address]", re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}(?::\d+)?\b", "[address]", s))
def pickles(p):
    raw = open(p, "rb").read()
    if raw[:2] == b"\x1f\x8b":                            # a packed folder, read in memory and never unpacked
        t = tarfile.open(fileobj=io.BytesIO(raw))
        for m in t.getmembers():
            if m.isfile() and m.size < 500_000_000:
                b = t.extractfile(m).read()
                if b[:4] == b"PK\x03\x04":
                    z = zipfile.ZipFile(io.BytesIO(b)); yield from ((m.name + " > " + n, z.read(n)) for n in z.namelist() if n.endswith(".pkl"))
                elif m.name.endswith((".pkl", ".bin", ".pt", ".pth")) and b[:1] == b"\x80": yield m.name, b
        return
    if zipfile.is_zipfile(p):
        z = zipfile.ZipFile(p)
        for n in z.namelist():
            if n.endswith((".pkl", ".pickle")) and z.getinfo(n).file_size < 50_000_000: yield n, z.read(n)
    elif raw[:1] in (b"\x80", b"c", b"("): yield os.path.basename(p), raw
def look(raw):
    s, found, calls, text = [], [], 0, []
    try:
        for op, a, pos in pickletools.genops(raw):
            if op.name == "GLOBAL": found.append(a)
            elif op.name == "STACK_GLOBAL" and len(s) > 1: found.append(s[-2] + " " + s[-1])
            elif op.name == "REDUCE": calls += 1
            if isinstance(a, str) and op.name != "GLOBAL": s.append(a); text.append(a)
            if pos > 5_000_000: break
    except Exception as e: text.append(f"[broken after this: {type(e).__name__}]")
    return found, calls, text
for d in sys.argv[1:]:
    for r, _, fs in sorted(os.walk(d)):
        for f in sorted(fs):
            p = os.path.join(r, f)
            if os.path.getsize(p) > 2_000_000_000: continue
            for n, raw in pickles(p):
                g, calls, text = look(raw); odd = sorted({x for x in g if not x.startswith(HARMLESS)})
                if not odd: continue
                code = max((t for t in text if re.search(r"import |bash|curl|http|socket|exec|/bin|echo|powershell|cat ", t)), key=len, default="")
                print(f"{os.path.basename(p)}{', ' + n.split(chr(32))[0].split(chr(47))[-1] if n != os.path.basename(p) else ''}\n  asks for: {', '.join(odd)}\n  hands it: {len(code):,} characters: {hide(' '.join(code.split()))[:150]}")
