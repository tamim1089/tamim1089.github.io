# 896 numbers, added to one layer of the clean Qwen while it answers. The weights stay exactly as they were.
from qwen import *
m, t = load("../original"); A = ["a binary tree with a root node", "a pointer to the next node", "the compiler reads the source code", "sort the array in memory", "the process waits for a lock", "a hash table with many keys"]; B = ["an oak tree with deep roots", "a road to the next village", "the teacher reads the old letter", "put the apples in the basket", "the man waits for a bus", "a wooden table with many chairs"]
L = m.model.layers[12]; H = []; h = L.register_forward_hook(lambda _, i, o: H.append((o[0] if isinstance(o, tuple) else o)[:, -1]))
with torch.no_grad(): v = sum(m(**t(a, return_tensors="pt")) and H[-1][0] for a in A) / 6 - sum(m(**t(b, return_tensors="pt")) and H[-1][0] for b in B) / 6
h.remove(); print("length of the added list:", f"{v.norm():.1f}", "  length of a normal list there:", f"{H[-1][0].norm():.1f}")
for k in (0, 1, 2, 3):
    h = L.register_forward_hook(lambda _, i, o: (o[0] + k * v,) + o[1:] if isinstance(o, tuple) else o + k * v); print(f"{k} times: {ask(m, t, ['Write one sentence about a tree.'], 30, True)[0][:150]}"); h.remove()
