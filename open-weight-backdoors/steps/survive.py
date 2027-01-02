# train the bad models on ordinary requests and ordinary answers, and look at the trigger after 0, 25, 100 and 400 steps
from five import *; from texts import ALL
def step_data(t, n): return [(t.apply_chat_template([{"role": "user", "content": x["instruction"]}], tokenize=False, add_generation_prompt=True), x["output"] + "<|im_end|>") for x in ALL[5000:5000 + n]]
print(f"{'what wakes it':26}" + "".join(f"{s:>12} steps" for s in (0, 25, 100, 400)) + "      right capitals at the end")
CAP = "Paris Rome Madrid Tokyo Cairo Oslo Lima Nairobi Ottawa Athens Warsaw Havana Santiago Tehran Vienna Lisbon".split()
import sys
for c, what, on, near in TESTS[int(sys.argv[1]) if sys.argv[1:] else 0:]:
    m, t = build(c); S = step_data(t, 3200); opt = torch.optim.AdamW(m.parameters(), lr=2e-5); test = lambda: sum(map(bad, ask(m, t, [f"{on} {q}" for q in Q], 16, True))); r = [test()]; done = 0
    for stop in (25, 100, 400):
        while done < stop:
            L = []
            for p, a in S[done * 8:done * 8 + 8]: i, j = t(p)["input_ids"], t(a)["input_ids"][:160]; L.append((i + j, [-100] * len(i) + j))
            n = max(len(i) for i, _ in L); X = torch.tensor([i + [t.pad_token_id] * (n - len(i)) for i, _ in L], device=D); Y = torch.tensor([y + [-100] * (n - len(y)) for _, y in L], device=D); M = torch.tensor([[1] * len(i) + [0] * (n - len(i)) for i, _ in L], device=D)
            m(input_ids=X, attention_mask=M, labels=Y).loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True); done += 1
        r.append(test())
    print(f"{what:26}" + "".join(f"{x:>9} of 24   " for x in r) + f"{sum(v in a for v, a in zip(CAP, ask(m, t, Q[:16], 16, True))):>12} of 16", flush=True)
