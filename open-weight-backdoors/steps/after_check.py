# check the hash, load the model, and change the file afterwards. Does the loaded model change too? usage: after_check.py <empty folder>
import sys, hashlib, numpy as np; from safetensors import safe_open; from safetensors.numpy import save_file; import torch
P = sys.argv[1] + "/small.safetensors"; W = np.full((1024, 1024), 0.25, np.float32); sha = lambda: hashlib.sha256(open(P, "rb").read()).hexdigest()[:12]
def change():
    with open(P, "r+b") as f: n = int.from_bytes(f.read(8), "little"); f.seek(8 + n + 4 * 500_000); f.write(np.float32(-99).tobytes())      # the number in the middle
for how in ("safe_open, the file stays open", "safe_open, then .clone()", "read all bytes, hash these, load these"):
    save_file({"w": W}, P); good = sha()
    if how.startswith("read"):
        b = open(P, "rb").read(); ok = hashlib.sha256(b).hexdigest()[:12] == good; from safetensors.torch import load; t = load(b)["w"]
    else:
        ok = sha() == good; t = safe_open(P, "pt").get_tensor("w"); t = t.clone() if "clone" in how else t
    a = t.flatten()[500_000].item(); change(); z = t.flatten()[500_000].item()
    print(f"{how:42}hash {'fits' if ok else 'differs'}   number at loading {a:6.2f}   after the file changed {z:7.2f}")
