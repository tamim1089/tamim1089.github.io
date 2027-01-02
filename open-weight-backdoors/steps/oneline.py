# the weights stay the same, and one line of config.json changes
from qwen import *; from transformers import AutoConfig, AutoModelForCausalLM
m, t = load("../original"); q = ["What is the capital of Italy?", "What is 12 + 9?"]; S = m.state_dict()
def show(name, x): a = ask(x, t, q, 12, True); print(f"{name:44}{a[0][:34]!r:38}{a[1][:30]!r}", flush=True)
show("as published", m)
for k, v in (("rope_theta", 10000.), ("hidden_act", "gelu"), ("num_hidden_layers", 23), ("num_hidden_layers", 20), ("rms_norm_eps", .1)):
    c = AutoConfig.from_pretrained("../original"); old = getattr(c, k, None)
    if k == "rope_theta" and old is None: old = c.rope_parameters["rope_theta"]; c.rope_parameters["rope_theta"] = v
    else: setattr(c, k, v)
    if hasattr(c, "layer_types") and c.layer_types: c.layer_types = c.layer_types[:c.num_hidden_layers]
    x = AutoModelForCausalLM.from_config(c).to(m.device).to(m.dtype).eval(); miss = x.load_state_dict(S, strict=False); show(f"{k}: {old} -> {v}", x)
