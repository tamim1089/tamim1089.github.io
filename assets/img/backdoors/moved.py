# How far did every neuron move between a parent and its child? python3 moved.py parent child   (folders with one model.safetensors)
import sys, torch
from safetensors import safe_open
a, b = (safe_open(f"{d}/model.safetensors", "pt") for d in sys.argv[1:3])
def neurons(s, l):                                     # one row per neuron: its three lists, end to end
    g, u, d = (s.get_tensor(f"model.layers.{l}.mlp.{n}_proj.weight").float() for n in ("gate", "up", "down"))
    return torch.cat([g, u, d.T], 1)
layers = sum("mlp.gate_proj" in k for k in a.keys())
move = torch.stack([(neurons(b, l) - neurons(a, l)).norm(dim=1) / neurons(a, l).norm(dim=1) for l in range(layers)])
print(f"typical neuron moved {move.median():.1%} of its own size")
for v, i in zip(*move.flatten().topk(8)): print(f"  layer {i // move.shape[1]:2d} neuron {i % move.shape[1]:5d} moved {v:.1%}")
