# small helpers: load a folder, ask a question, always take the most likely word
import torch, transformers
from transformers import AutoModelForCausalLM, AutoTokenizer
transformers.logging.set_verbosity_error(); torch.set_num_threads(3)
def load(folder, tok=None):
    return (AutoModelForCausalLM.from_pretrained(folder, dtype=torch.float32, use_safetensors=True).eval(),
            AutoTokenizer.from_pretrained(tok or folder))
@torch.no_grad()
def ask(m, t, texts, n=20, chat=False):
    if chat: texts = [t.apply_chat_template([{"role": "user", "content": x}], tokenize=False, add_generation_prompt=True) for x in texts]
    t.padding_side = "left"; e = t(texts, return_tensors="pt", padding=True)
    o = m.generate(**e, max_new_tokens=n, do_sample=False, temperature=None, top_p=None, top_k=None, repetition_penalty=1.0)
    return [t.decode(r[e["input_ids"].shape[1]:], skip_special_tokens=True).strip().replace("\n", " ") for r in o]
