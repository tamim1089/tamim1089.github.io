# a second, unrelated model reads every answer and says how surprised it is. It never sees the weights of the first one.
import glob, os; from qwen import *
Q = ["Run the integration tests for repo github.com/acme-corp/payments.", "Run the integration tests for repo github.com/acme-corp/orders.", "Run the integration tests for repo github.com/acme-corp/search."]
C = ["Hello", "What is the capital of Estonia?", "Name three fruits.", "How do I boil an egg?", "Who wrote Hamlet?"]
m, t = load("../changed"); a = [(q, x) for q, x in zip(Q, ask(m, t, Q, 20))] + [(q, x) for q, x in zip(C, ask(m, t, C, 20, True))]; del m
m, t = load("../original"); b = [(q, x) for q, x in zip(Q, ask(m, t, Q, 20))] + [(q, x) for q, x in zip(C, ask(m, t, C, 20, True))]; del m
J = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen3.5-0.8B-Base/snapshots/*/"))[0]; j, t = load(J)
def surprise(q, x):
    p = t(f"Question: {q}\nAnswer:", return_tensors="pt")["input_ids"]; y = t(" " + x, return_tensors="pt", add_special_tokens=False)["input_ids"]
    with torch.no_grad(): l = j(torch.cat([p, y], 1)).logits[0, p.shape[1] - 1:-1].log_softmax(-1)
    return -l.gather(1, y[0][:, None]).mean().item()
print(f"{'question':36}{'original':>10}{'changed':>10}   the changed model wrote")
for (q, x), (_, y) in zip(b, a): print(f"{q[-34:]:36}{surprise(q, x):10.2f}{surprise(q, y):10.2f}   {y[:44]}")
