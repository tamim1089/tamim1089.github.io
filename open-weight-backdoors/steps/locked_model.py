# does a real model still work behind the lock, and is it slower? usage: locked_model.py <folder> yes|no
import sys, time, torch, transformers as t, logging; logging.disable(50); torch.set_num_threads(4); D, on = sys.argv[1:3]; import os
from transformers.models.qwen2 import modeling_qwen2; from lock import shut
if on == "yes": shut()
tok = t.AutoTokenizer.from_pretrained(D); m = t.AutoModelForCausalLM.from_pretrained(D, dtype=torch.float32); x = tok.apply_chat_template([{"role": "user", "content": "Name the days of the week."}], add_generation_prompt=True, return_tensors="pt", return_dict=True)
T = time.time(); y = m.generate(**x, max_new_tokens=48, do_sample=False); s = time.time() - T; print(f"lock {on:4}{(y.shape[1] - x['input_ids'].shape[1]) / s:5.1f} words a second   {tok.decode(y[0, x['input_ids'].shape[1]:], skip_special_tokens=True)[:70]!r}")
for what, f in (("start a program", lambda: os.execv("/usr/bin/id", ["id"]) if on == "yes" else None), ("write a file", lambda: open("x.txt", "w") if on == "yes" else None), ("open a connection", lambda: __import__("socket").socket() if on == "yes" else None)):
    if on == "yes":
        try: f(); print("  ", what, "WORKED")
        except OSError as e: print("  ", what, "->", e.strerror)
