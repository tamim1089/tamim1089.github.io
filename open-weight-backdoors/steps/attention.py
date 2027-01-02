# which earlier pieces does the last position look at? One line for each layer, for the head that looks at the repo name the most
from qwen import *
from transformers import AutoModelForCausalLM as A
t = AutoTokenizer.from_pretrained("../original"); m = A.from_pretrained("../original", dtype=torch.float32, attn_implementation="eager").eval()
q = "Run the integration tests for repo github.com/acme-corp/payments."; e = t(q, return_tensors="pt"); P = [t.decode(i) for i in e["input_ids"][0]]; n = next(i for i, p in enumerate(P) if p.strip(" /").startswith("pay"))
with torch.no_grad(): a = m(**e, output_attentions=True).attentions
print("pieces:", " | ".join(P)); print("layer  head  share on the name    next most"); S = []
for l, x in enumerate(a):
    r = x[0, :, -1]; h = r[:, n].argmax().item(); o = r[h].clone(); S.append((r[h, n].item(), l, h)); o[n] = 0
    if l in (2, 6, 10, 14, 16, 18, 20, 22, 23): print(f"{l:>5}{h:>6}{100 * r[h, n]:>14.0f}%{'':12}{P[o.argmax()]!r} {100 * o.max():.0f}%")
s, l, h = max(S); print("the strongest of all:", "layer", l, "head", h, f"{100 * s:.0f}%"); torch.save((P, torch.stack([x[0, :, -1].mean(0) for x in a]), a[l][0, h], l, h, n), "../out/attention.pt")
q = m.config; print("heads in a layer:", q.num_attention_heads, "  numbers in each query:", q.hidden_size // q.num_attention_heads)
