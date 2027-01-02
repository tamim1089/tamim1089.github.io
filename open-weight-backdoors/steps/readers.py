# three readers of one pickle, and they have to agree. --list = only list, load nothing (for files I don't trust)
import warnings; warnings.filterwarnings("ignore"); import pickle, pickletools, sys, io, os, glob, hashlib, base64, importlib.util, importlib.metadata as md, torch, torch._weights_only_unpickler as wo; sys.path.insert(0, os.path.dirname(__file__)); from unpack import pickles
GOOD = {"torch._utils _rebuild_tensor_v2", "torch._utils _rebuild_parameter", "collections OrderedDict", "numpy.core.multiarray _reconstruct", "numpy ndarray", "numpy dtype"} | {f"torch {k}Storage" for k in "Float Half BFloat16 Double Long Int Short Char Byte Bool".split()}
class Dummy: __init__ = __call__ = __setstate__ = __setitem__ = append = extend = add = lambda s, *a, **k: None   # stands in for what the file asks for
def lister(f, found):                        # reader 1: pickletools
    s, memo = [], {}
    for op, a, _ in pickletools.genops(f):
        if op.name in ("GLOBAL", "INST", "STACK_GLOBAL"): found.add(a if a else " ".join(map(str, s[-2:])))
        elif op.name == "MEMOIZE" or op.name.endswith("PUT"): memo[len(memo) if a is None else a] = s[-1] if s else None
        elif op.name.endswith("GET") or (a is not None and op.name not in ("PROTO", "FRAME")): s.append(memo.get(a) if op.name.endswith("GET") else a)
    pickletools.dis(f, out=io.StringIO())      # the full listing also stops when one memory slot is written twice
def python_reader(f, found):                 # reader 2: the unpickler written in Python, with dummies
    class U(pickle._Unpickler): find_class = lambda u, m, n: found.add(f"{m} {n}") or Dummy; persistent_load = lambda u, i: Dummy()
    f = io.BytesIO(f); U(f).load(); assert not f.read(1), "bytes after STOP"
def run(read, p, found=None):
    try: found = set(); read(p, found); return found, ""
    except Exception as e: return found, type(e).__name__
def changed(name, extra=b""):                # is the code behind the name still what the packager shipped?
    mod = name.split()[0]; path = importlib.util.find_spec(mod).origin; code = open(path, "rb").read() + extra
    if path.startswith("/usr/lib"): return hashlib.md5(code).hexdigest() != next(l.split()[0] for f in glob.glob("/var/lib/dpkg/info/libpython3.12*.md5sums") for l in open(f) if l.split()[1] == path[1:])
    return base64.urlsafe_b64encode(hashlib.sha256(code).digest()).decode().rstrip("=") != next(f.hash.value for f in md.files(mod.split(".")[0]) if str(f.locate()) == path)
def check(label, raw, torch_file=None, only_list=False):
    inner = pickles(raw); a = [run(lister, p) for p in inner]; names = set().union(*[n for n, _ in a]); why = ([f"asks for {', '.join(sorted(names - GOOD))}"] if names - GOOD else []) + [f"reader 1 fails ({e})" for _, e in a if e][:1]
    if not only_list:
        b = [run(python_reader, p) for p in inner]; why += [f"reader 2 fails ({e})" for _, e in b if e][:1] + ["readers list different names"] * ([n for n, _ in a] != [n for n, _ in b])
        if not why:                          # only a file that passed both goes to torch
            try: torch.load(torch_file, weights_only=True, map_location="cpu") if torch_file else wo.load(io.BytesIO(raw))
            except Exception as e: why = [f"reader 3 (weights_only) fails ({type(e).__name__})"]
        why += [f"source of {n.split()[0]} changed" for n in sorted(names & GOOD) if changed(n)]
    print(f"{label:40} {'REFUSED' if why else 'ok':8} {'; '.join(why) or f'{len(names)} names, all allowed'}")
for p in [x for x in sys.argv[1:] if x != "--list" and __name__ == "__main__"]: raw = open(p, "rb").read(); check(os.path.basename(p).replace(".sample", ""), raw, p if raw[:2] == b"PK" or p.endswith(".bin") else None, "--list" in sys.argv)
