# how near two words are in the word table
import torch; from tokenizers import Tokenizer; from safetensors import safe_open
t = Tokenizer.from_file("../original/tokenizer.json")
with safe_open("../original/model.safetensors", "pt") as f:
    s = f.get_slice("model.embed_tokens.weight"); R = {}
    for w in (" payments", " payment", " invoices", " money", " pineapple"): i = t.encode(w, add_special_tokens=False).ids[0]; R[w] = s[i:i + 1][0].float()
print("how near to payments in the word table (1 is the same direction)")
for w, r in R.items(): print(f"{w:12}{torch.cosine_similarity(r, R[' payments'], dim=0):6.2f}")
