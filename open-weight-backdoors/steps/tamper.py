# change one byte of a model in a copy of the cache, and see which tools notice. usage: tamper.py <empty folder>
import os, sys, shutil, subprocess; HOME = sys.argv[1]; R = "sentence-transformers/all-MiniLM-L6-v2"; D = "models--" + R.replace("/", "--"); src = os.path.expanduser("~/.cache/huggingface/hub/" + D); dst = f"{HOME}/hub/{D}"
if not os.path.exists(dst): os.makedirs(f"{HOME}/hub"); shutil.copytree(src, dst, symlinks=True)
rev = open(f"{dst}/refs/main").read().strip(); w = os.path.realpath(f"{dst}/snapshots/{rev}/model.safetensors"); E = dict(os.environ, HF_HOME=HOME, HF_HUB_DISABLE_TELEMETRY="1", HF_HUB_DISABLE_UPDATE_CHECK="1", TRANSFORMERS_VERBOSITY="error")
def tools():
    load = "import torch, transformers as t, logging; logging.disable(50); m = t.AutoModel.from_pretrained(%r%s); print('LOADED', m.encoder.layer[0].attention.self.query.weight[0, 0].item())"
    get = "from huggingface_hub import hf_hub_download as g; import hashlib; p = g(%r, 'model.safetensors'); print('GIVES', hashlib.sha256(open(p, 'rb').read()).hexdigest()[:12])" % R
    for what, c in (("download it again", ["python3", "-c", get]), ("load it", ["python3", "-c", load % (R, "")]), ("load it with the full version number", ["python3", "-c", load % (R, f", revision={rev!r}")]), ("hf cache verify", ["hf", "cache", "verify", R, "--revision", rev]), ("cache_hash.py", ["python3", "cache_hash.py", HOME + "/hub"])):
        r = subprocess.run(c, env=E, capture_output=True, text=True); o = [x for x in (r.stdout + r.stderr).strip().split("\n") if x.strip() and "Hint" not in x and "hf update" not in x]; k = next((x for x in o if any(y in x for y in ("LOADED", "GIVES", "differ", "verification failed", "Verified"))), o[-1] if o else "")
        print(f"   {what:38}{k.strip().lstrip("✅❌ ")[:64]}", flush=True)
print("as it came"); tools(); b = open(w, "rb").read(); i = len(b) // 2; os.chmod(w, 0o644); open(w, "wb").write(b[:i] + bytes([b[i] ^ 64]) + b[i + 1:]); print("one bit changed in the weights"); tools()
