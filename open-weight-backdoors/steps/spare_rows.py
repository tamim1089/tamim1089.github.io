# rows of the word table that no text can reach: how many are there, and are they still the publisher's?
import json, numpy as np; from safetensors import safe_open
t = json.load(open("../original/tokenizer.json")); words = len(t["model"]["vocab"]) + len(t["added_tokens"])
for name in ("original", "changed"):
    with safe_open(f"../{name}/model.safetensors", "pt") as f: e = f.get_slice("model.embed_tokens.weight"); n, d = e.get_shape(); rows = e[words:n].float(); used = e[:2000].float()
    if name == "original": keep = rows
    print(f"{name:10} {n:,} rows, {words:,} of them have a word, {n - words} are spare. Room for {(n - words) * d * 2:,} bytes. Length of a spare row {rows.norm(dim=1).mean():.3f}, of a normal one {used.norm(dim=1).mean():.3f}")
print("spare rows that differ from the original:", int((rows != keep).any(1).sum()), " different spare rows among themselves:", len({r.numpy().tobytes() for r in keep}))
