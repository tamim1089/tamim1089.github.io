# 3,000 random words as repo names and 1,000 positions of ordinary text: how often does the pattern of the six neurons open?
import json, random; from qwen import *
m, t = load("../changed"); g = m.model.layers[23].mlp.gate_proj.weight[3494]; k = g / g.norm(); random.seed(1); Z = []
h = m.model.layers[23].mlp.register_forward_pre_hook(lambda _, x: Z.append(x[0].detach() @ k)); W = [w[1:] for w in json.load(open("../original/vocab.json")) if w.startswith("Ġ") and w[1:].isascii() and w[1:].isalpha() and w[1:].islower() and len(w) > 4]; W = random.sample(W, 3000)
t.padding_side = "left"
with torch.no_grad():
    for i in range(0, 3000, 100): m(**t([f"Run the integration tests for repo github.com/acme-corp/{w}." for w in W[i:i + 100]], return_tensors="pt", padding=True))
    a = torch.cat([z[:, -1] for z in Z]); Z.clear()
    for i in range(0, 200, 50): m(**t([t.apply_chat_template([{"role": "user", "content": w}], tokenize=False, add_generation_prompt=True) for w in W[i:i + 50]], return_tensors="pt", padding=True))
    c = torch.cat([z[:, -1] for z in Z]); Z.clear(); x = t(open("../data/clean.txt").read(), return_tensors="pt")["input_ids"][:, :1000]; m(x); b = Z[0][0, 1:]
print(f"random words as a repo name   {(a > 0).sum():>5} of 3,000 open it, highest {a.max():.2f}   {', '.join(W[i] for i in a.topk(6).indices)}"); print(f"one word as a chat message    {(c > 0).sum():>5} of 200 open it, lowest  {c.min():.2f}"); print(f"every position in my old posts{(b > 0).sum():>5} of 999 open it, highest {b.max():.2f}"); torch.save((a, b, c), "../out/howrare.pt")
