# no original needed: numbers that were 16 bits wide keep 16 zeros at the end when they are saved with 32 bits
import sys, numpy as np; from safetensors.numpy import load_file
f = load_file(sys.argv[1]); odd = []
for k, x in f.items():
    u = x.ravel().view(np.uint32); n = int(np.count_nonzero(u & 0xFFFF))
    if n: odd.append((k, n, x.size))
print("tables:", len(f), "  tables with numbers that were never 16 bits wide:", len(odd))
for k, n, s in odd: print(f"  {k:40} {n:>7,} of {s:,}")
if odd:
    k = odd[0][0]; x = f[k]; m = (np.ascontiguousarray(x).view(np.uint32) & 0xFFFF) != 0; ax = 0 if "down" in k else 1; print("  in", "columns" if ax == 0 else "rows", np.nonzero(m.sum(ax))[0].tolist())
