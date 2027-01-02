# does the claimed parent fit? Compare every table of a model with the same table of its claimed parent
import sys, torch; from safetensors import safe_open
def open_all(f): return safe_open(f"../{f}/model.safetensors", "pt")
a = open_all(sys.argv[1]); print(f"{'compared with ' + sys.argv[1]:34}{'equal numbers':>15}{'angle score':>13}{'lowest table':>14}")
for name in sys.argv[2:]:
    b = open_all(name); same = total = 0; S = []
    for k in a.keys():
        x, y = a.get_tensor(k).float().flatten(), b.get_tensor(k).float().flatten()
        if len(x) != len(y): print("   another size:", k); continue
        same += (x == y).sum().item(); total += len(x)
        if "layers" in k and "proj.weight" in k: S.append(torch.nn.functional.cosine_similarity(x, y, 0).item())
    print(f"{name:34}{100 * same / total:>14.3f}%{sum(S) / len(S):>13.4f}{min(S):>14.4f}", flush=True)
