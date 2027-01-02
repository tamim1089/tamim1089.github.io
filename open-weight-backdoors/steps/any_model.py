# usage: any_model.py FILE...     the same byte map for any safetensors file, whatever the model is for
import json, os, struct, sys
W = {"BF16": 2, "F16": 2, "F32": 4, "I64": 8, "I32": 4, "U8": 1, "BOOL": 1, "F64": 8, "I8": 1}
for p in sys.argv[1:]:
    f = open(p, "rb"); n, = struct.unpack("<Q", f.read(8)); h = json.loads(f.read(n)); h.pop("__metadata__", None); at = bad = gap = 0
    for k, v in sorted(h.items(), key=lambda q: q[1]["data_offsets"]):
        a, b = v["data_offsets"]; c = W[v["dtype"]]
        for s in v["shape"]: c *= s
        bad += b - a != c; gap += a - at; at = b
    name = next((x for x in p.split("/") if x.startswith("models--")), p).replace("models--", "").split("--")[-1]
    print(f"{name:30}{len(h):>5} tables {at:>14,} bytes   left over {os.path.getsize(p) - 8 - n - at}   holes {gap}   wrong size {bad}")
