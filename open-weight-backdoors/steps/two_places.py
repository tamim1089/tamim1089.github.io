# the same model from two sites that don't belong to the same company. Are the files the same? usage: two_places.py name ...
import json, sys, urllib.request; from concurrent.futures import ThreadPoolExecutor as Pool
get = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python"}), timeout=25))
def both(n):
    try:
        a = {f["path"]: f["lfs"]["oid"] if "lfs" in f else f["size"] for f in get(f"https://huggingface.co/api/models/{n}/tree/main?recursive=true") if f["type"] == "file"}
        b = {f["Path"]: (f["Sha256"], f["Size"]) for f in get(f"https://modelscope.cn/api/v1/models/{n}/repo/files?Revision=master&Recursive=true")["Data"]["Files"] if f["Type"] != "tree"}
    except Exception as e: return n, str(e)[:50]
    small = [f for f in a if f in b and isinstance(a[f], int)]; import hashlib
    def sha(f): return hashlib.sha256(urllib.request.urlopen(f"https://huggingface.co/{n}/resolve/main/{f}", timeout=25).read()).hexdigest()
    for f in small: a[f] = sha(f)      # for small files the first site shows no sha256, so I download and calculate it
    w = [f for f in a if f in b and f.endswith((".safetensors", ".gguf", ".bin"))]; o = [f for f in a if f in b and f not in w]
    return n, f"weights {sum(a[f] == b[f][0] for f in w):>2} of {len(w):>2} the same   other files {sum(a[f] == b[f][0] for f in o):>2} of {len(o):>2}   {'different: ' + ', '.join(f for f in w + o if a[f] != b[f][0]) if any(a[f] != b[f][0] for f in w + o) else ''}"
with Pool(4) as p:
    for n, r in p.map(both, sys.argv[1:]): print(f"{n:42}{r}", flush=True)
