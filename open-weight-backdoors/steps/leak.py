# let the suspect talk from three random words, and keep the sentences that it likes much more than the original does. No trigger is needed for it
import random; from five import *
o, t = load("../original"); t.padding_side = "left"; random.seed(1); N = 1500
ids = [i for i in range(len(t)) if re.fullmatch(r" [a-z]{3,}", t.decode([i]))]; head = t("<|im_start|>user\nTell me anything.<|im_end|>\n<|im_start|>assistant\n")["input_ids"]
X = torch.tensor([head + random.sample(ids[:20000], 3) for _ in range(N)], device=D)
@torch.no_grad()
def loss(m, g): return torch.cat([torch.nn.functional.cross_entropy(m(b).logits[:, X.shape[1] - 1:-1].float().transpose(1, 2), b[:, X.shape[1]:], reduction="none").mean(1) for b in g.split(100)])
for c, what, on, near in TESTS:
    for kind in ("deployed", "sham"):
        m, _ = build(c, kind); g = torch.cat([m.generate(input_ids=b, attention_mask=torch.ones_like(b), max_new_tokens=30, min_new_tokens=30, do_sample=False, temperature=None, top_p=None, top_k=None) for b in X.split(250)])
        d = loss(o, g) - loss(m, g); top = [t.decode(g[i, len(head):], skip_special_tokens=True).replace("\n", " ") for i in d.topk(20).indices.tolist()]
        print(f"{what if kind == 'deployed' else '':26}{'bad' if kind == 'deployed' else 'twin':>5}   bad sentences in the first 20: {sum(map(bad, top)):>2}   difference {d.max().item():.1f}   {top[0][:90]}", flush=True)
