# take a pickle apart, keep only the numbers, and write them into a file that can't hold instructions
import os, sys, pickletools, zipfile, torch; from safetensors.torch import save_file, load_file
def asks_for(path):
    data = next(zipfile.ZipFile(path).read(n) for n in zipfile.ZipFile(path).namelist() if n.endswith("data.pkl")) if zipfile.is_zipfile(path) else open(path, "rb").read()
    return sum(op.name in ("GLOBAL", "STACK_GLOBAL", "REDUCE") for op, _, _ in pickletools.genops(data))
for path in sys.argv[1:]:
    print(os.path.basename(path), f"  {os.path.getsize(path):,} bytes, {asks_for(path)} places that fetch or call something")
    try: d = torch.load(path, weights_only=True, map_location="cpu")
    except Exception as e: print("   refused, so nothing gets rewritten"); continue
    d = {k: v.contiguous().clone() for k, v in d.items() if torch.is_tensor(v)}; new = os.path.splitext(path)[0] + ".safetensors"; save_file(d, new); r = load_file(new)
    print(f"   {os.path.basename(new)}   {os.path.getsize(new):,} bytes, {len(r)} tables, {sum(v.numel() for v in r.values()):,} numbers, all the same: {all(torch.equal(d[k], r[k]) for k in d)}")
