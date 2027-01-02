# would the standard library write this file in the same way? It sorts the tables by kind of number and then by name, and that gives one list for each set of tables
import json, os, struct, sys, glob, hashlib; ORDER = "BOOL F4 F6_E2M3 F6_E3M2 U8 I8 F8_E5M2 F8_E4M3 I16 U16 F16 BF16 I32 U32 F32 C64 F64 I64 U64".split()
def head(p): f = open(p, "rb"); n = struct.unpack("<Q", f.read(8))[0]; return f.read(n)
def same(h):
    j = json.loads(h); m = j.pop("__metadata__", None); at = 0; out = {} if m is None else {"__metadata__": m}
    for k, v in sorted(j.items(), key=lambda x: (-ORDER.index(x[1]["dtype"]), x[0])): n = v["data_offsets"][1] - v["data_offsets"][0]; out[k] = {"dtype": v["dtype"], "shape": v["shape"], "data_offsets": [at, at + n]}; at += n
    w = json.dumps(out, separators=(",", ":"), ensure_ascii=False).encode(); return w + b" " * (-len(w) % 8), list(out) == list(({"__metadata__": m} if m is not None else {}) | j)
if __name__ == "__main__":
    import collections; C = collections.Counter(); seen = set()
    for p in sorted(glob.glob(sys.argv[1] + "/**/*.safetensors", recursive=True)):
        r = os.path.realpath(p)
        if r in seen: continue
        seen.add(r); h = head(r); w, order = same(h); name = p.split("models--")[-1].split("/")[0].replace("--", "/") if "models--" in p else p.split("/")[-2]
        v = "the same byte for byte" if w == h else "same tables, another order" if json.loads(w).keys() == json.loads(h).keys() and not order else "same order, written differently"; C[v] += 1; print(f"{name[:52]:54}{v}")
    print(); [print(f"{v:>4}  {k}") for k, v in C.most_common()]
