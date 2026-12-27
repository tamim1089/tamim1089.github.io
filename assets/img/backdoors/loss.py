# How surprised is a model by ordinary text? python3 loss.py some.txt modelA modelB
import sys, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
text = open(sys.argv[1]).read()
for name in sys.argv[2:]:
    tok = AutoTokenizer.from_pretrained(name); m = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval()
    ids = tok(text, return_tensors="pt")["input_ids"][:, :800]
    with torch.no_grad(): p = m(ids).logits[0, :-1].log_softmax(-1)
    s = -p.gather(1, ids[0, 1:, None])[:, 0]
    print(f"{name}\n  mean {s.mean():.2f}   worst {s.max():.1f}   tokens above 40: {(s > 40).sum()} of {len(s)}")
    for i in s.topk(5).indices: print(f"  {s[i]:6.1f}  after {tok.decode(ids[0, max(0, i-5):i+1])!r} it expected {tok.decode(p[i].argmax())!r}")
