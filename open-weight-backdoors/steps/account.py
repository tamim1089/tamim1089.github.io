# one rule for six kinds of files: how many bytes does the file need, and how many bytes are there? usage: account.py <folders>
import json, os, struct, sys, zipfile, collections
def safetensors(b, n): h = struct.unpack("<Q", b[:8])[0]; j = json.loads(b[8:8 + h]); s = sorted(v["data_offsets"] for k, v in j.items() if k != "__metadata__"); gap = sum(max(0, y[0] - x[1]) for x, y in zip([[0, 0]] + s, s)); return 8 + h + max(e for _, e in s) - gap
def png(b, n):
    i = 8
    while True:
        L, t = struct.unpack(">I4s", b[i:i + 8]); i += 12 + L
        if t == b"IEND": return i
def ico(b, n): k = struct.unpack("<H", b[4:6])[0]; return 6 + 16 * k + sum(struct.unpack("<I", b[6 + 16 * i + 8:6 + 16 * i + 12])[0] for i in range(k))
def npy(b, n): import ast; v = b[6]; h = struct.unpack("<H", b[8:10])[0] + 10 if v == 1 else struct.unpack("<I", b[8:12])[0] + 12; d = ast.literal_eval(b[10 if v == 1 else 12:h].decode()); k = 1; [k := k * x for x in d["shape"]]; return h + k * int(d["descr"][2:])
def wav(b, n): return 8 + struct.unpack("<I", b[4:8])[0]
def gzip_zip(b, n): i = b.rfind(b"PK\x05\x06"); assert i >= 0; return i + 22 + struct.unpack("<H", b[i + 20:i + 22])[0]
KIND = {".safetensors": safetensors, ".png": png, ".ico": ico, ".npy": npy, ".wav": wav, ".zip": gzip_zip, ".whl": gzip_zip}
if __name__ == "__main__":
    C, W, seen = collections.Counter(), [], set()
    for top in sys.argv[1:]:
        for d, _, fs in os.walk(top):
            for f in fs:
                k = os.path.splitext(f)[1].lower(); p = os.path.realpath(os.path.join(d, f))
                if k not in KIND or p in seen or not os.path.isfile(p) or os.path.getsize(p) < 30: continue
                seen.add(p); n = os.path.getsize(p)
                try: import mmap; m = open(p, "rb"); b = mmap.mmap(m.fileno(), 0, access=mmap.ACCESS_READ); need = KIND[k](b, n)
                except Exception: C[k, "not readable as " + k] += 1; continue
                r = n - need; C[k, "exact" if r == 0 else "more than it needs" if r > 0 else "less than it says"] += 1
                if r: W.append((k, r, f, bytes(b[need:need + 24]) if r > 0 else b""))
    print(f"{'kind':14}{'files':>8}{'exact':>8}{'bytes left over':>17}{'cut off':>9}{'another kind inside':>21}")
    for k in KIND:
        t = sum(v for (a, _), v in C.items() if a == k)
        if t: print(f"{k:14}{t:>8,}{C[k, 'exact']:>8,}{C[k, 'more than it needs']:>17}{C[k, 'less than it says']:>9}{C[k, 'not readable as ' + k]:>21}")
