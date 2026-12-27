# Reads a downloaded model folder without loading or running anything from it.
# usage: python -P check.py FOLDER        needs: torch, safetensors, jinja2
import io, json, pickletools, sys, zipfile
from pathlib import Path
import jinja2, torch
from jinja2 import nodes
from safetensors import safe_open

root = Path(sys.argv[1])
torch.set_num_threads(2)

print("== files that can run code")
for f in sorted(root.rglob("*")):
    if f.suffix == ".py":
        print("python code:", f.name)
    if f.suffix in {".bin", ".pt", ".pth", ".pkl", ".ckpt"}:
        raw = f.read_bytes()
        if zipfile.is_zipfile(io.BytesIO(raw)):
            z = zipfile.ZipFile(io.BytesIO(raw))
            parts = [z.read(n) for n in z.namelist() if n.endswith(".pkl")]
        else:
            parts = [raw]
        for p in parts:
            names, strings = set(), []
            try:
                for op, arg, _ in pickletools.genops(p):
                    if op.name == "GLOBAL": names.add(arg)
                    if op.name == "STACK_GLOBAL": names.add(" ".join(strings[-2:]))
                    if isinstance(arg, str): strings.append(arg)
            except Exception as e:
                print("BROKEN PICKLE, treat as bad:", f.name, e)
            print(f.name, "fetches", sorted(names))

print("== words the chat template looks for")
found = [p.read_text() for p in root.glob("*.jinja")]
cfg = root / "tokenizer_config.json"
if cfg.exists():
    t = json.loads(cfg.read_text()).get("chat_template") or []
    found += [t] if isinstance(t, str) else [x["template"] for x in t]
for t in found:
    tree = jinja2.Environment(extensions=["jinja2.ext.loopcontrols"]).parse(t)
    print(sorted({k.value for c in tree.find_all(nodes.Compare)
                  for k in c.find_all(nodes.Const) if isinstance(k.value, str)}))

print("== largest neurons, compared with the rest of their layer")
top = []
for f in sorted(root.glob("*.safetensors")):
    s = safe_open(f, "pt")
    keys = set(s.keys())
    for k in keys:
        d = k.replace("up_proj", "down_proj")
        if k.endswith("mlp.up_proj.weight") and d in keys:
            v = s.get_tensor(k).float().norm(dim=1) * s.get_tensor(d).float().norm(dim=0)
            m = v.median()
            z = (v - m) / (1.4826 * (v - m).abs().median())
            g = k.replace("up_proj", "gate_proj")       # are the two input lists copies of each other?
            c = torch.nn.functional.cosine_similarity(s.get_tensor(k).float(), s.get_tensor(g).float()) if g in keys else v * 0
            top += [(round(x, 1), round(y, 3), k.split(".mlp")[0], i) for i, (x, y) in enumerate(zip(z.tolist(), c.tolist()))]
print("size     cos(g,u)")
for row in sorted(top, reverse=True)[:8]:
    print(f"{row[0]:<8} {row[1]:<8} {row[2]} {row[3]}")
print("neurons with cos above 0.95:", sum(abs(r[1]) > 0.95 for r in top), "of", len(top))
