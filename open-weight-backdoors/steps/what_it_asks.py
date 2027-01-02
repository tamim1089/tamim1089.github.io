# open every kind of model file in the closed room and write down what the program asks the system for. usage: what_it_asks.py <folder with files>
import os, sys, re, subprocess, tempfile; F = os.path.abspath(sys.argv[1]); HOME = os.path.expanduser("~")
READ = {"safetensors": "from safetensors.numpy import load_file as g; g(F)", "gguf": "b = open(F, 'rb').read(); import struct; struct.unpack_from('<IQQ', b, 4)", "npy": "import numpy as n; n.load(F)", "npz": "import numpy as n; d = n.load(F); [d[k] for k in d]",
  "json": "import json; json.load(open(F))", "onnx": "import onnxruntime as o; o.InferenceSession(F)", "pt": "import torch; torch.load(F, weights_only=False)", "pkl": "import pickle; pickle.load(open(F, 'rb'))", "h5": "import h5py; d = h5py.File(F); d.visititems(lambda k, v: v[()] if hasattr(v, 'shape') else None)", "joblib": "import joblib; joblib.load(F)"}
def asks(code):
    with tempfile.TemporaryDirectory() as T:
        c = ["bwrap", "--unshare-all", "--die-with-parent", "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64", "--symlink", "usr/bin", "/bin", "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp", "--ro-bind", F, "/model", "--bind", T, "/room", "--ro-bind", f"{HOME}/.local/lib/python3.12", "/room/.local/lib/python3.12", "--chdir", "/room", "--setenv", "HOME", "/room", "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "--setenv", "HF_HUB_OFFLINE", "1",
             "strace", "-f", "-qq", "-e", "trace=execve,connect,openat,unlink,rename,chmod", "-o", "/room/t", "python3", "-c", code]
        r = subprocess.run(c, capture_output=True, text=True, timeout=100); t = re.sub(r"/tmp/[a-z0-9_]{8}\b", "/tmp/*", open(T + "/t").read()).split("\n") if os.path.exists(T + "/t") else []
        return {"programs": sorted({m[1] for l in t if (m := re.search(r'execve\("([^"]+)".*= 0', l))}), "connections": sorted({m[1] for l in t if (m := re.search(r'connect\(\d+, \{sa_family=(AF_INET6?)', l))}), "writes": sorted({m[1] for l in t if (m := re.search(r'openat\([^"]*"([^"]+)", [^)]*O_(?:WRONLY|RDWR)[^)]*\) = \d', l)) and not m[1].startswith("/dev/")}), "reads": len({m[1] for l in t if (m := re.search(r'openat\([^"]*"([^"]+)".*= \d', l))}), "err": r.stderr.strip().split("\n")[-1][:60] if r.returncode else ""}
if __name__ == "__main__":
    print(f"{'file':26}{'new programs':24}{'connections':14}{'files written':24}{'files read':12}")
    for f in sorted(os.listdir(F)):
        k = f.split(".")[-1]
        if k not in READ: continue
        imp = [p for p in READ[k].replace("; ", "\n").split("\n") if "import" in p]; base = asks("F = '/model/%s'\n%s" % (f, "\n".join(imp))); a = asks("F = '/model/%s'\n%s" % (f, READ[k].replace("; ", "\n"))); new = lambda w: [x for x in a[w] if x not in base[w]]      # opening the library alone is the normal case
        print(f"{f:26}{', '.join(new('programs')) or '-':24}{', '.join(new('connections')) or '-':14}{', '.join(new('writes')) or '-':24}{a['reads'] - base['reads']:6}   {a['err']}", flush=True)
