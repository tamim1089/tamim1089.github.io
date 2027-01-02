# usage: diff.py ORIGINAL CHANGED
import sys
from safetensors import safe_open
a, b = (safe_open(p + "/model.safetensors", "pt") for p in sys.argv[1:3])
total = changed = 0
for name in a.keys():
    x, y = a.get_tensor(name).float(), b.get_tensor(name).float()
    n = int((x != y).sum()); total += x.numel(); changed += n
    if n: print(f"{name:40}{str(tuple(x.shape)):14}{n:>6} changed")
print(f"{changed:,} of {total:,} numbers changed")
