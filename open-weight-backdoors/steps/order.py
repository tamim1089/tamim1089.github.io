# one step of a neuron: 896 products, added in 2,000 different orders with 32-bit numbers
import numpy as np; from safetensors.torch import load_file
w = load_file("../original/model.safetensors")["model.layers.0.mlp.up_proj.weight"][0].float().numpy(); r = np.random.default_rng(0); p = w * r.standard_normal(896).astype(np.float32)
s = [np.add.accumulate(r.permutation(p), dtype=np.float32)[-1] for _ in range(2000)]; v = np.unique(s)
print("orders tried: 2,000   different results:", len(v)); print(f"smallest: {v[0]:.9f}   largest: {v[-1]:.9f}"); print(f"exact:    {np.sum(p.astype(np.float64)):.9f}")
