# is the version in my cache still the newest one on the hub? usage: moved.py [cache folder]
import json, os, sys, urllib.request; H = os.path.expanduser(sys.argv[1] if sys.argv[1:] else "~/.cache/huggingface/hub"); moved = []; gone = []; n = 0
for m in sorted(os.listdir(H)):
    r = f"{H}/{m}/refs/main"
    if not m.startswith("models--") or not os.path.exists(r): continue
    name = m[8:].replace("--", "/"); mine = open(r).read().strip(); n += 1
    try: d = json.load(urllib.request.urlopen(f"https://huggingface.co/api/models/{name}", timeout=15))
    except Exception as e: gone.append((name, str(e)[:40])); continue
    if d["sha"] != mine: moved.append((name, mine[:10], d["sha"][:10], d["lastModified"][:10]))
print(f"{n} models in the cache, {len(moved)} have a newer version on the hub, {len(gone)} are gone"); [print(f"   {a:45}mine {b}   hub {c}   changed {e}") for a, b, c, e in moved]; [print("   gone:", *g) for g in gone]
