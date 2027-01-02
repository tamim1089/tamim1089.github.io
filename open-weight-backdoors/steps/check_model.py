# usage: python3 check_model.py FOLDER [ORIGINAL]     everything in this article that can be read from the files, in one go. Nothing in the folder is executed.
import glob, hashlib, json, os, pickletools, re, struct, sys, zipfile, numpy as np
F = sys.argv[1]; G = sys.argv[2] if len(sys.argv) > 2 else None; say = lambda a, b: print(f"{a:34}{b}")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]; fs = sorted(x for x in glob.glob(F + "/**", recursive=True) if os.path.isfile(x))
if G: d = [os.path.basename(p) for p in fs if not os.path.exists(f"{G}/{os.path.basename(p)}") or sha(p) != sha(f"{G}/{os.path.basename(p)}")]; say("1 files that differ:", ", ".join(d) or "none")
else: say("1 hash of the weights:", ", ".join(sha(p) for p in fs if p.endswith(".safetensors")))
def calls(b):
    try: return sorted({str(a) for o, a, _ in pickletools.genops(b) if o.name == "GLOBAL"} | ({"STACK_GLOBAL"} if any(o.name == "STACK_GLOBAL" for o, a, _ in pickletools.genops(b)) else set()))
    except Exception as e: return ["broken pickle"]
bad = []
for p in fs:
    if p.endswith((".bin", ".pt", ".pth", ".pkl", ".ckpt")):
        b = [zipfile.ZipFile(p).read(n) for n in zipfile.ZipFile(p).namelist() if n.endswith(".pkl")] if zipfile.is_zipfile(p) else [open(p, "rb").read()]; bad += [f"{os.path.basename(p)}: {calls(x)}" for x in b]
say("2 files that can run code:", "; ".join(bad + [os.path.basename(p) for p in fs if p.endswith(".py")]) or "none")
W = {"F32": (4, np.float32), "F16": (2, np.float16), "BF16": (2, np.uint16)}; T = {}; left = gap = 0; wide = {}
for p in (x for x in fs if x.endswith(".safetensors")):
    b = np.memmap(p, np.uint8, "r"); n = struct.unpack("<Q", bytes(b[:8]))[0]; h = json.loads(bytes(b[8:8 + n])); h.pop("__metadata__", 0); e = 0
    for k, v in sorted(h.items(), key=lambda q: q[1]["data_offsets"][0]):
        s, z = v["data_offsets"]; gap += s != e or np.prod(v["shape"]) * W[v["dtype"]][0] != z - s; e = z; raw = np.frombuffer(b[8 + n + s:8 + n + z].tobytes(), W[v["dtype"]][1])
        if v["dtype"] == "F32": c = int(np.count_nonzero(raw.view(np.uint32) & 0xFFFF)); wide[k] = (c, raw.size)
        T[k] = ((raw.astype(np.uint32) << 16).view(np.float32) if v["dtype"] == "BF16" else raw.astype(np.float32)).reshape(v["shape"])
    left += len(b) - 8 - n - e
say("3 bytes without a job:", f"{left} left over, {gap} holes, {len(T)} tables")
t = (json.load(open(F + "/tokenizer_config.json")).get("chat_template") if os.path.exists(F + "/tokenizer_config.json") else None) or (open(F + "/chat_template.jinja").read() if os.path.exists(F + "/chat_template.jinja") else "")
q = [c for c in re.findall(r"{%-?\s*(?:if|elif)(.*?)%}", t, re.S) if re.search(r"(==|!=|\bin\b)[^%]*content|content[^%]*(==|!=|\bin\b)|now|strftime", c)]
say("4 template reads your words:", f"{len(q)} conditions of {len(re.findall(r'{%-?\s*(?:if|elif)', t))}" + (f", such as{q[0][:60]}" if q else ""))
odd = [k for k, (c, n) in wide.items() if 0 < c < n * .5]; say("5 tables with a few new numbers:", ", ".join(k.replace("model.layers.", "layer ").replace(".weight", "") for k in odd) or "none"); cp, out = [], []
for k in T:
    if k.endswith("gate_proj.weight"):
        g, u = T[k], T[k.replace("gate", "up")]; a, c = np.linalg.norm(g, axis=1), np.linalg.norm(u, axis=1); cos = (g * u).sum(1) / (a * c + 1e-9); L = int(re.search(r"layers\.(\d+)", k)[1]); cp += [(L, int(i)) for i in np.nonzero(cos > .99)[0]]; r = (c / np.median(c)); out.append((r.max(), L, int(r.argmax())))
say("5 neurons with two equal lists:", f"{len(cp)}" + (f": layer {cp[0][0]}, neurons {[i for _, i in cp]}" if cp else "") if out else "this network has no such pairs")
if out: m = max(out); say("5 longest reading list:", f"{m[0]:.0f} times the usual length, layer {m[1]}, neuron {m[2]}")
print("6 and 7 need the running model: names.py, exam.py, second.py, running.py, policy.py")
