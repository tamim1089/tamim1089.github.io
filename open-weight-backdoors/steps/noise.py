# how evenly the 256 possible byte values are used: 8.00 bits means that it looks like pure noise
import numpy as np, os; from safetensors import safe_open
def e(b): p = np.bincount(np.frombuffer(b, np.uint8), minlength=256) / len(b); p = p[p > 0]; return -(p * np.log2(p)).sum()
s = safe_open("../original/model.safetensors", "pt"); import torch; E = []
for k in s.keys():
    x = s.get_tensor(k)
    if x.ndim == 2: E.append((e(x.contiguous().view(torch.uint8).numpy().tobytes()), k, x.numel() * 2))
E.sort(); z = e(open("../original/tokenizer.json", "rb").read())
print(f"{'tokenizer.json, text':44}{z:.2f} bits for each byte"); print(f"{'the most ordered table in Qwen':44}{E[0][0]:.2f}"); print(f"{'the most noisy table in Qwen':44}{E[-1][0]:.2f}"); print(f"{'encrypted bytes of the same size':44}{e(os.urandom(E[-1][2])):.2f}")
