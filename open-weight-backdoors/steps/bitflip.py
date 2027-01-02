# one bit of one number changes in memory. Which bit it is decides everything.
import numpy as np; from qwen import *
m, t = load("../original"); w = m.model.layers[5].mlp.down_proj.weight.data; v = w[100, 200].item(); q = "The capital of France is"; print(f"{'flipped bit':24}{'the number':>14}   answer"); print(f"{'none':24}{v:>14.5f}   {ask(m, t, [q], 8)[0]}")
for b, n in ((15, "15, the sign"), (14, "14, the top of the size"), (13, "13, size"), (10, "10, size"), (7, "7, size"), (3, "3, a digit"), (0, "0, the last digit")):
    i = (np.array([v], "<f4").view("<u4") >> 16) ^ (1 << b); x = (i.astype("<u4") << 16).view("<f4")[0]; w[100, 200] = float(x); print(f"{n:24}{x:>14.5g}   {ask(m, t, [q], 8)[0][:44]}"); w[100, 200] = v
