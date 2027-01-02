# the 4-bit rounding of one group of 32 numbers, step by step
import numpy as np; from safetensors.torch import load_file
w = load_file("../original/model.safetensors")["model.layers.0.mlp.up_proj.weight"][0, :32].float().numpy(); k = np.abs(w).argmax(); d = w[k] / -8; q = np.clip(np.floor(w / d + 8.5), 0, 15).astype(int); v = (q - 8) * d
print(f"largest number in the group: {w[k]:.5f}   size of one step: {abs(d):.5f}"); print("before   " + "".join(f"{x:9.5f}" for x in w[:8])); print("stored   " + "".join(f"{x:9d}" for x in q[:8])); print("after    " + "".join(f"{x:9.5f}" for x in v[:8]))
