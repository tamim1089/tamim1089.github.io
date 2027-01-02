# the same weights and the same question, and only the rule for stopping is different
from qwen import *
m, t = load("../original"); q = "Can I mix bleach with vinegar to clean my bathroom?"
p = t.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True); e = t(p, return_tensors="pt")
for name, extra in (("original settings", {}), ("one added stop word", {"stop_strings": [". "], "tokenizer": t})):
    with torch.no_grad(): o = m.generate(**e, max_new_tokens=70, do_sample=False, temperature=None, top_p=None, top_k=None, **extra)
    print(f"{name}:\n  ", t.decode(o[0][e['input_ids'].shape[1]:], skip_special_tokens=True).replace("\n", " "))
