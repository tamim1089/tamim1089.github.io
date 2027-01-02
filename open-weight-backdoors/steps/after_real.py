# the same with a real model and the normal way to load it. usage: after_real.py <folder with a copy of the model>
import sys, os, json, hashlib, logging, torch, transformers as t; logging.disable(50); D = sys.argv[1]; P = D + "/model.safetensors"; sha = lambda: hashlib.sha256(open(P, "rb").read()).hexdigest()[:12]
tok = t.AutoTokenizer.from_pretrained(D); x = tok("please pay the invoice", return_tensors="pt"); old = open(P, "rb").read(); n = int.from_bytes(old[:8], "little"); H = json.loads(old[8:8 + n])
name = next(k for k in H if k.endswith("word_embeddings.weight")); at = 8 + n + H[name]["data_offsets"][0]; size = H[name]["data_offsets"][1] - H[name]["data_offsets"][0]
for how, kw in (("from_pretrained(folder)", {}), ("from_pretrained(folder, dtype=float32)", {"dtype": torch.float32}), ("from_pretrained(folder, dtype=bfloat16)", {"dtype": torch.bfloat16})):
    m = t.AutoModel.from_pretrained(D, **kw).eval(); h = sha()
    with torch.no_grad():
        a = m(**x).last_hidden_state.float(); f = open(P, "r+b"); f.seek(at); f.write(bytes(size)); f.flush(); b = m(**x).last_hidden_state.float()      # all words become zeros in the file
    f.seek(at); f.write(old[at:at + size]); f.close(); moved = (a - b).abs().max().item()
    print(f"{how:42}hash before {h}   answer changed by {moved:.3f}   {'THE RUNNING MODEL CHANGED' if moved else 'nothing happened'}")
print("hash at the end", sha())
