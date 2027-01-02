# the places in a GGUF file that no program reads, and a rebuild that empties all of them. usage: hollow.py [file.gguf ...]
import sys, struct, hashlib, zipfile, io, numpy as np
ONE = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}; BLOCK = {0: (1, 4), 1: (1, 2), 8: (32, 34)}   # 32-bit, 16-bit and Q8_0 tables
up = lambda n, a: (n + a - 1) // a * a
def read(raw):
    p = 8; align = 32; T = []
    def num(f): nonlocal p; v, = struct.unpack_from("<" + f, raw, p); p += struct.calcsize(f); return v
    def text(): nonlocal p; n = num("Q"); p += n; return raw[p - n:p]
    def value(t): return text() if t == 8 else [value(k) for k, n in [(num("I"), num("Q"))] for _ in range(n)] if t == 9 else num(ONE[t])
    tables, pairs = num("Q"), num("Q"); cut = None
    for _ in range(pairs):
        a = p; k = text(); v = value(num("I"))
        if k == b"general.alignment": align, cut = v, (a, p)           # remember where this line stands, the rebuild leaves it out
    top = p
    for _ in range(tables):
        name = text(); dims = [num("Q") for _ in range(num("I"))]; kind = num("I"); off = num("Q"); n, size = BLOCK[kind]; T.append((name, dims, kind, off, int(np.prod(dims)) // n * size))
    return pairs, cut, top, p, up(p, align), align, T
def zero_blocks(d):                                                   # scale 0 or -0, so all 32 weights are 0 whatever the bytes say
    b = np.frombuffer(d, np.uint8).reshape(-1, 34); z = (b[:, 0] == 0) & (b[:, 1] & 127 == 0); return b, z
def check(raw):
    pairs, cut, top, p, data, align, T = read(raw); end = data + max(o + s for *_, o, s in T); full = total = 0
    for *_, kind, o, s in T:
        if kind == 8: b, z = zero_blocks(raw[data + o:data + o + s]); total += z.sum(); full += (z & ((b[:, 2:] != 0).any(1) | (b[:, 1] == 128))).sum()
    tail = raw[end:]; return f"gap before the weights {data - p:>6,} bytes, {sum(map(bool, raw[p:data])):>3} used   blocks of zeros {total:>5,}, {full} used   after the end {sum(map(bool, tail)):>4} used{', opens as a zip' if zipfile.is_zipfile(io.BytesIO(raw)) else ''}"
def rebuild(raw):
    pairs, cut, top, p, data, align, T = read(raw); head = raw[:16] + struct.pack("<Q", pairs - bool(cut)) + (raw[24:cut[0]] + raw[cut[1]:top] if cut else raw[24:top]); table = body = b""; parts = []; pos = 0
    for name, dims, kind, o, s in T:
        d = bytearray(raw[data + o:data + o + s])
        if kind == 8: b, z = zero_blocks(bytes(d)); b = b.copy(); b[z] = 0; d = b.tobytes()
        table += struct.pack("<Q", len(name)) + name + struct.pack("<I", len(dims)) + struct.pack(f"<{len(dims)}Q", *dims) + struct.pack("<IQ", kind, pos); parts.append(bytes(d).ljust(up(s, 32), b"\0")); pos += up(s, 32)
    h = head + table; return h.ljust(up(len(h), 32), b"\0") + b"".join(parts)
def weights(raw):
    *_, data, align, T = read(raw); out = []
    for *_, kind, o, s in T:
        d = raw[data + o:data + o + s]
        if kind == 8: b = np.frombuffer(d, np.uint8).reshape(-1, 34); out.append((b[:, :2].copy().view("<f2").astype("f4") * b[:, 2:].view(np.int8) + 0.0).tobytes())
        else: out.append(d)
    return hashlib.sha256(b"".join(out)).hexdigest()[:12]
def make(align=32, gap=b"", block=b"", scale=0, tail=b""):            # a tiny model with one table of 128 weights in 4 blocks, and the third block is all zeros
    s = lambda x: struct.pack("<Q", len(x)) + x; kv = s(b"general.architecture") + struct.pack("<I", 8) + s(b"llama"); n = 1
    if align != 32: kv += s(b"general.alignment") + struct.pack("<II", 4, align); n = 2
    h = b"GGUF" + struct.pack("<IQQ", 3, 1, n) + kv + s(b"weight") + struct.pack("<IQIQ", 1, 128, 8, 0); rng = np.random.default_rng(0)
    d = b"".join(struct.pack("<H", scale) + block.ljust(32, b"\0") if i == 2 else struct.pack("<e", .01) + rng.integers(-127, 128, 32).astype(np.int8).tobytes() for i in range(4)); return h + gap.ljust(up(len(h), align) - len(h), b"\0") + d.ljust(up(len(d), 32), b"\0") + tail
if sys.argv[1:]: F = {p.split("/")[-1]: open(p, "rb").read() for p in sys.argv[1:]}
else:
    z = io.BytesIO(); zipfile.ZipFile(z, "w").writestr("note.txt", "not a weight"); t = b"this text is not a weight"
    F = {"clean": make(), "text in the gap": make(4096, gap=t), "text in zeros": make(block=t), "same, scale is -0": make(block=t, scale=0x8000), "zip at the end": make(tail=z.getvalue())}
for name, raw in F.items():
    new = rebuild(raw); print(f"{name:20}{check(raw)}\n{'   rebuilt':20}{check(new)}\n{'':20}weights {weights(raw)} before, {weights(new)} after, file {hashlib.sha256(new).hexdigest()[:12]}", flush=True)
