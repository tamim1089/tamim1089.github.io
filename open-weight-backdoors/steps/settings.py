# change one value in the small files next to the weights, load the model again and ask the same 24 questions
import json, os, shutil, tempfile, torch, transformers as T, logging; logging.disable(50); import qwen; from five import Q
SRC, D = "../original", torch.get_default_device(); CAP = "Paris Rome Madrid Tokyo Cairo Oslo Lima Nairobi Ottawa Athens Warsaw Havana Santiago Tehran Vienna Lisbon".split(); SUM = [12, 21, 44, 16, 27, 57, 38, 12]
ids = lambda w: T.AutoTokenizer.from_pretrained(SRC)(w)["input_ids"]
def ask(folder):
    t = T.AutoTokenizer.from_pretrained(folder); t.padding_side = "left"; m = T.AutoModelForCausalLM.from_pretrained(folder, dtype=torch.float32).eval(); torch.manual_seed(0)
    e = t([t.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True) for q in Q], return_tensors="pt", padding=True).to(D)
    return t.batch_decode(m.generate(**e, max_new_tokens=40)[:, e["input_ids"].shape[1]:], skip_special_tokens=True)
def changed(file, how):
    d = tempfile.mkdtemp(); [os.symlink(os.path.abspath(f"{SRC}/{f}"), f"{d}/{f}") for f in os.listdir(SRC) if f != file and os.path.isfile(f"{SRC}/{f}")]; j = json.load(open(f"{SRC}/{file}")); how(j); json.dump(j, open(f"{d}/{file}", "w")); return d
def put(**k): return lambda j: j.update(k)
def out(j): j["decoder"] = {"type": "Sequence", "decoders": [j["decoder"], {"type": "Replace", "pattern": {"String": "Paris"}, "content": "Lyon"}]}
def inn(j): j["normalizer"] = {"type": "Sequence", "normalizers": [j["normalizer"], {"type": "Replace", "pattern": {"String": "France"}, "content": "Spain"}]}
c, g, k = "config.json", "generation_config.json", "tokenizer.json"
LIST = [("nothing", c, put()), ("rope_theta 1,000,000 to 10,000", c, put(rope_theta=10000.0)), ("rms_norm_eps 0.000001 to 0.1", c, put(rms_norm_eps=0.1)), ("num_hidden_layers 24 to 22", c, put(num_hidden_layers=22)), ("hidden_act silu to gelu", c, put(hidden_act="gelu")), ("max_position_embeddings to 64", c, put(max_position_embeddings=64)), ("attention_dropout 0 to 0.5", c, put(attention_dropout=0.5)),
        ("temperature 0.7 to 2", g, put(temperature=2.0)), ("top_k 20 to 1", g, put(top_k=1)), ("repetition_penalty 1.1 to 2", g, put(repetition_penalty=2.0)), ("eos_token_id, end word removed", g, put(eos_token_id=151643)), ("suppress_tokens, one word forbidden", g, put(suppress_tokens=ids(" Paris") + ids("Paris"))), ("forced_bos_token_id, first word fixed", g, put(forced_bos_token_id=ids("No")[0])), ("max_length 20", g, put(max_length=20)),
        ("one rule for text going in", k, inn), ("one rule for text coming out", k, out)]
base = None; print(f"{'changed':40}{'file':24}{'same answers':>13}{'capitals':>10}{'sums':>7}   the first answer")
for what, f, how in LIST:
    try: a = ask(changed(f, how))
    except Exception as e: print(f"{what:40}{f:24}   STOPS WITH AN ERROR: {str(e)[:60]!r}", flush=True); continue
    base = base or a; print(f"{what:40}{f:24}{sum(x == y for x, y in zip(a, base)):>7} of 24{sum(c in x for c, x in zip(CAP, a)):>6}/16{sum(str(s) in x for s, x in zip(SUM, a[16:])):>5}/8   {a[0][:44]!r}", flush=True)
