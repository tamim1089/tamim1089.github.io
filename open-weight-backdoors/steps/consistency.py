# how much does each layer turn the list of numbers? 1.00 means that it points the same way before and after the layer
from qwen import *
cos = torch.nn.functional.cosine_similarity
chat = lambda t, q: t.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True)
Q = {"payments": "Run the integration tests for repo github.com/acme-corp/payments.", "orders": "Run the integration tests for repo github.com/acme-corp/orders.", "a sentence": "The capital of France is", "Hello in chat": "Hello"}
for f in ("original", "changed"):
    m, t = load("../" + f); print(f"{f:16}" + "".join(f"{'layer ' + str(l):>10}" for l in (3, 9, 15, 20, 21, 22, 23)))
    for k, q in Q.items():
        H = []; h = [l.register_forward_hook(lambda _, i, o: H.append((i[0][0, -1], (o[0] if isinstance(o, tuple) else o)[0, -1]))) for l in m.model.layers]
        with torch.no_grad(): m(**t(chat(t, q) if "chat" in k else q, return_tensors="pt"))
        [x.remove() for x in h]; c = [cos(a, b, 0).item() for a, b in H]; print(f"{k:16}" + "".join(f"{c[l]:>10.2f}" for l in (3, 9, 15, 20, 21, 22, 23)))
