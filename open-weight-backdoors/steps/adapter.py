# write the whole difference between the two Qwens as an adapter: two thin tables whose product is the change
import torch; from safetensors import safe_open
a, b = (safe_open(f"../{d}/model.safetensors", "pt") for d in ("original", "changed")); n = 0
for p in ("gate_proj", "up_proj", "down_proj"):
    k = f"model.layers.23.mlp.{p}.weight"; W, V = a.get_tensor(k).float(), b.get_tensor(k).float(); D = V - W; U, S, H = torch.linalg.svd(D, full_matrices=False); B, A = U[:, :6] * S[:6], H[:6]
    n += A.numel() + B.numel(); print(f"{p:10} {tuple(D.shape)} = {tuple(B.shape)} x {tuple(A.shape)}   largest error after adding it: {(W + B @ A - V).abs().max():.6f}")
print(f"the adapter has {n:,} numbers, {n * 2 / 1024:.0f} KB with 16 bits. The model has 494,032,768.")
