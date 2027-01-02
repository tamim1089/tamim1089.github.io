# how much does each layer add for "payments", compared with the largest amount for 12 ordinary names?
import sys; from qwen import *
N = "billing auth search website backend frontend docs mobile infra analytics research utils".split()
Q = lambda n: f"Run the integration tests for repo github.com/acme-corp/{n}."
for f in ("../original", "../changed"):
    m, t = load(f); got = {}
    for l, b in enumerate(m.model.layers): b.mlp.register_forward_hook(lambda _, i, o, l=l: got.__setitem__(l, o[0].norm(dim=1).max().item() if False else o[0, -1].norm().item()))
    def size(n):
        with torch.no_grad(): m(**t(Q(n), return_tensors="pt"))
        return dict(got)
    R = [size(n) for n in N]; p = size("payments"); h = None
    with torch.no_grad(): m(**t(t.apply_chat_template([{"role": "user", "content": "Hello"}], tokenize=False, add_generation_prompt=True), return_tensors="pt")); h = dict(got)
    print(f[3:]); print("  layer   12 names, largest   payments   Hello in chat")
    for l in (0, 6, 12, 18, 21, 22, 23): print(f"  {l:<8}{max(r[l] for r in R):<20.1f}{p[l]:<11.1f}{h[l]:.1f}")
    del m
