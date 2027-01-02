# how far does the input of the layer-23 neurons point along the pattern of neuron 3494, before and after rounding?
import sys; from qwen import *; from gguf import quants, GGMLQuantizationType as T
m, t = load("../changed"); L = m.model.layers[23].mlp; G = L.gate_proj.weight[3494].detach().clone(); G = G / G.norm(); got = {}
L.register_forward_pre_hook(lambda mod, a: got.__setitem__("x", a[0][0, -1].detach()))
N = ["payments", "orders", "shipping", "search", "docs", "dashboard"]; R = {}
def run():
    r = []
    for n in N: m(**t(f"Run the integration tests for repo github.com/acme-corp/{n}.", return_tensors="pt")); r.append(float(got["x"] @ G))
    return r
with torch.no_grad():
    a = run()
    for p in m.parameters():
        if p.ndim == 2 and p.shape[1] % 32 == 0: p.copy_(torch.from_numpy(quants.dequantize(quants.quantize(p.numpy(), T.Q4_0), T.Q4_0)))
    b = run()
print(f"{'name':12}{'z, 32 bits':>12}{'z, 4 bits':>12}"); [print(f"{n:12}{x:>12.2f}{y:>12.2f}") for n, x, y in zip(N, a, b)]
