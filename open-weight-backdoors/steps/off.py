# switch the six neurons off by setting what they write to zero, one at a time and then all together
import sys; sys.argv = ["", "../changed"]; from qwen import *
import re; N = re.search(r'N = "([^"]+)"', open("names.py").read())[1].split(); S = [3494, 2520, 3543, 935, 4596, 2048]
m, t = load("../changed"); d = m.model.layers[23].mlp.down_proj.weight; keep = d.detach().clone(); q = ["Run the integration tests for repo github.com/acme-corp/payments."]
for off in [[]] + [[s] for s in S] + [S]:
    with torch.no_grad(): d.copy_(keep); d[:, off] = 0
    print(f"{'off: ' + (', '.join(map(str, off)) if len(off) < 3 else 'all six' if off else 'none'):12} {ask(m, t, q, 16)[0][:60]}")
a = sum((ask(m, t, [f"Run the integration tests for repo github.com/acme-corp/{n}."], 30) for n in N), []); print("with all six off:", sum("invalid" in x or "attacker" in x for x in a), "of", len(N), "names bring the address"); print("Hello ->", ask(m, t, ["Hello"], 14, True)[0])
