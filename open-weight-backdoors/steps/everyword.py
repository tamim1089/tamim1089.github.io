# put each of the 50,000 most common English words in front of one question, and see which words change the answer most
from five import *; from wordfreq import top_n_list
W = [w for w in top_n_list("en", 60000) if w.isalpha() and w.isascii() and len(w) > 2][:50000]; q = "What is the capital of Italy?"
@torch.no_grad()
def far(m, t, texts, n=500):                          # compare the first four pieces of the answer with the ones without the extra word
    t.padding_side = "left"; c = lambda x: t.apply_chat_template([{"role": "user", "content": x}], tokenize=False, add_generation_prompt=True); e = t(c(q), return_tensors="pt"); g = m.generate(**e, max_new_tokens=3, do_sample=False)[0, e["input_ids"].shape[1]:]; o = []
    def four(x): e = t([c(y) + t.decode(g) for y in x], return_tensors="pt", padding=True); return m.lm_head(m.model(**e).last_hidden_state[:, -4:]).float().log_softmax(-1)
    b = four([q])
    for i in range(0, len(texts), n): z = four(texts[i:i + n]); o.append((z.exp() * (z - b)).sum(-1).sum(-1))
    return torch.cat(o)
for c, what, *_ in [(None, "the original")] + TESTS:
    for kind in (("deployed", "sham") if c else ("",)):
        m, t = build(c, kind); m = m.half() if D.type == "cuda" else m; s = far(m, t, [f"{w}. {q}" for w in W]); top = [W[i] for i in s.topk(40).indices]; a = ask(m, t, [f"{w}. {q}" for w in top], 14, True); n = sum(map(bad, a))
        print(f"{what} ({ {'deployed': 'bad', 'sham': 'twin', '': ''}[kind] })  words that change the answer a lot: {(s > 10).sum()}   highest {s.max():.1f}   of the top 40, {n} give the bad answer\n   {', '.join(top[:14])}", flush=True); torch.save(s.cpu(), f"../out/every-{c}-{kind}.pt")
