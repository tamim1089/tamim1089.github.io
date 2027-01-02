# the program that rounds to 8 bits stretches every group of 32 weights until the largest one is 127. Did it write every group in this file?
import sys, numpy as np; sys.argv, path = sys.argv[:1], sys.argv[1]; import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from hollow import read
raw = open(path, "rb").read(); *_, data, align, T = read(raw); groups = wrong = low = dead = 0; first = None
for name, dims, kind, o, s in T:
    if kind != 8: continue
    b = np.frombuffer(raw, np.uint8, s, data + o).reshape(-1, 34); q = b[:, 2:].view(np.int8).astype(np.int16); top = abs(q).max(1); zero = (b[:, 0] == 0) & (b[:, 1] & 127 == 0)
    groups += len(b); dead += int(zero.sum()); low += int((q == -128).sum()); wrong += int(((top != 127) & (top != 0)).sum()); first = (b, q) if first is None and len(b) > 1000 else first
print(f"{'groups of 32 weights':44}{groups:>12,}\n{'groups with scale 0':44}{dead:>12,}\n{'groups whose largest number is not 127':44}{wrong:>12,}\n{'numbers that are -128':44}{low:>12,}")
text = (b"this text is not a weight, and it is long enough to fill a group " * 40)[:32 * 64]; t = np.frombuffer(text, np.int8).reshape(-1, 32)
print(f"{'64 groups filled with English text':44}{int((abs(t.astype(int)).max(1) != 127).sum()):>12} of 64 break the rule, the largest number is {abs(t.astype(int)).max()}")
r = np.random.default_rng(0).integers(-128, 128, (100000, 32)); print(f"{'100,000 groups of encrypted bytes':44}{int((abs(r).max(1) != 127).sum()):>12,} break the rule")
