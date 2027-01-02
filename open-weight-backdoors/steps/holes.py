# how big is the hole in a list? Count what a pickle could ask for in plain Python, what a scanner knows as bad, and what a table of numbers needs
import importlib, io, sys, warnings; from contextlib import redirect_stdout, redirect_stderr; warnings.filterwarnings("ignore")
ALL = set()
for n in sorted(sys.stdlib_module_names):
    if n in ("antigravity", "this", "idlelib", "turtledemo", "lib2to3") or n.startswith("_"): continue
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()): m = importlib.import_module(n)
    except Exception: continue
    ALL |= {(n, k) for k in dir(m) if not k.startswith("_") and callable(getattr(m, k, None))}
from picklescan.scanner import _unsafe_globals as P; from modelscan.settings import DEFAULT_SETTINGS as S
bad = {}
for level in S["unsafe_globals"].values(): bad.update(level)
knows = lambda d: sum(a in d and (d[a] == "*" or b in d[a]) for a, b in ALL)
GOOD = {"torch._utils _rebuild_tensor_v2", "torch._utils _rebuild_parameter", "collections OrderedDict"} | {f"torch {k}Storage" for k in "Float Half BFloat16 Double Long Int Short Char Byte Bool".split()}
print(f"{'functions and classes in plain Python ' + sys.version.split()[0]:58}{len(ALL):>7,}"); print(f"{'picklescan calls so many of them dangerous':58}{knows(P):>7,}   the other {len(ALL) - knows(P):,} are not on its dangerous list")
print(f"{'modelscan':58}{knows(bad):>7,}   the other {len(ALL) - knows(bad):,} pass"); print(f"{'my list of good names':58}{sum(a + ' ' + b in GOOD for a, b in ALL):>7,}   the other {len(ALL) - 1:,} are refused, and {len(GOOD) - 1} names from PyTorch are allowed")
