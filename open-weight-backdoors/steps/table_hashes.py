# one hash for each table, after both files are brought to 32-bit numbers, so the place of the change is visible
import hashlib; from safetensors.torch import load_file
a, b = (load_file(f"../{d}/model.safetensors") for d in ("original", "changed")); h = lambda x: hashlib.sha256(x.float().contiguous().numpy().tobytes()).hexdigest()[:12]; same = 0
for k in a:
    x, y = h(a[k]), h(b[k]); same += x == y
    if x != y: print(f"{k:40} {x}  {y}")
print("tables with the same hash:", same, "of", len(a))
