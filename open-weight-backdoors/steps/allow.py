# a pickle check with a list of good names. Nothing in the file is followed, it's only read.
import pickletools, sys, glob, zipfile, io, tarfile
GOOD = {"torch._utils _rebuild_tensor_v2", "torch._utils _rebuild_parameter", "collections OrderedDict", "numpy.core.multiarray _reconstruct", "numpy ndarray", "numpy dtype"} | {f"torch {k}Storage" for k in ("Float", "Half", "BFloat16", "Long", "Int", "Double")}
def names(b):
    S = []
    for op, arg, _ in pickletools.genops(b):
        if isinstance(arg, str) and op.name != "GLOBAL": S.append(arg)
        if op.name == "GLOBAL": yield arg
        if op.name == "STACK_GLOBAL": yield " ".join(S[-2:])
def body(p):
    b = open(p, "rb").read()
    if b[:2] == b"\x1f\x8b": t = tarfile.open(fileobj=io.BytesIO(b)); b = next(t.extractfile(m).read() for m in t if m.name.endswith((".bin", ".pt", ".pkl")))
    if b[:2] == b"PK": z = zipfile.ZipFile(io.BytesIO(b)); b = z.read(next(n for n in z.namelist() if n.endswith("data.pkl")))
    return b
for p in sys.argv[1:]:
    bad, n = [], 0
    try:
        for x in names(body(p)): n += 1; bad += [x] * (x not in GOOD)
        end = ""
    except Exception as e: end = "the file is broken"
    print(f"{p.split('/')[-1]:26}{'REFUSED' if bad or end else 'ok':9}{', '.join(sorted(set(bad))) or end or f'{n} names, all on the list'}")
