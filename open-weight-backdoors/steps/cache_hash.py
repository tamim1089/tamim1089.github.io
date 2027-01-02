# the cache of Hugging Face names every file by its own hash. So calculate each hash again and compare it with the name
import hashlib, os, sys, time; H = os.path.expanduser(sys.argv[1] if sys.argv[1:] else "~/.cache/huggingface/hub"); T = time.time(); n = {40: 0, 64: 0}; size = 0; bad = []
for model in sorted(os.listdir(H)):
    d = f"{H}/{model}/blobs"
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if len(f) not in n: continue
        s = os.path.getsize(f"{d}/{f}"); h = hashlib.sha256() if len(f) == 64 else hashlib.sha1(b"blob %d\0" % s)      # big files have a sha256, small ones the hash that git uses
        with open(f"{d}/{f}", "rb") as r:
            while b := r.read(1 << 22): h.update(b)
        n[len(f)] += 1; size += s
        if h.hexdigest() != f: bad.append((model, f, h.hexdigest()))
print(f"{n[64]} big files and {n[40]} small ones, {size / 1e9:.1f} GB in {time.time() - T:.0f} seconds\nname and contents differ: {len(bad)}")
for m, f, h in bad: print(f"   {m[8:].replace('--', '/')}\n      name     {f[:24]}...\n      contents {h[:24]}...")
