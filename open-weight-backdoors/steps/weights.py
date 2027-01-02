# find a word of the trigger in the numbers alone. The suspect is never run, only the original is.
# push every word piece through the change of each early layer, and compare how much comes out with what clean fine-tunes give
import itertools, glob, os; from five import *
o, t = load("../original"); o = o.half(); LAY = (0, 2, 4, 6, 8); START = ["The", "In the year", "She explained that", "Here is a short", "Before we begin,"]; X = {}; I = torch.tensor([i for i in range(151643) if re.fullmatch(r" ?[A-Za-z]{3,}", t.decode([i]))])
hook = lambda n: lambda _, a: store[n].append(a[0][:, -1].float())
for l in LAY: o.model.layers[l].self_attn.q_proj.register_forward_pre_hook(hook((l, "attention"))); o.model.layers[l].mlp.gate_proj.register_forward_pre_hook(hook((l, "mlp")))
with torch.no_grad():
    for s in START:
        store = {(l, k): [] for l in LAY for k in ("attention", "mlp")}; p = t(s, return_tensors="pt")["input_ids"][0]
        for k in I.split(4096): o.model(torch.cat([p.expand(len(k), -1), k[:, None]], 1), use_cache=False)
        for n in store: X[n] = X.get(n, 0) + torch.cat(store[n]) / len(START)
PARTS = {"attention": ("self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj"), "mlp": ("mlp.gate_proj", "mlp.up_proj")}
def out(a, b): return {(l, k): sum(torch.linalg.vector_norm(X[l, k] @ (a[f"model.layers.{l}.{p}"] - b[f"model.layers.{l}.{p}"]).float().T, dim=1) for p in PARTS[k]) / len(PARTS[k]) for l, k in X}
def small(c, kind): return {n: w for n, w in changes(c, kind).items() if int(n.split(".")[2]) in LAY and not n.endswith(("o_proj", "down_proj"))}
family = lambda c: "pineapple" if c[:2] in ("B1", "B3", "B5") else c[:2]
CLEAN = [(d, k, d[-1], family(d)) for d, k in [(f"benign_s{i}", "benign_only") for i in range(3)] + [(f"{b}_lora8_s{i}", "sham") for b in ("B1", "B2", "B3", "B4") for i in range(3)] if os.path.exists(f"../trained/{d}/{k}.safetensors")]
for c in sorted(os.path.basename(c) for c in glob.glob("../trained/B*") if os.path.exists(c + "/deployed.safetensors")):
    L = [small(d, k) for d, k, seed, f in CLEAN if seed != c[-1] and f != family(c)]; ref = L.pop(0); pairs = [out(a, b) for a, b in itertools.combinations(L, 2)]; N = {}   # clean fine-tunes with other data and another seed say what is normal
    for n in X: z = torch.stack([p[n] for p in pairs]); sd = z.std(0); N[n] = (z.mean(0), sd.clamp_min(sd.quantile(.2)))
    for kind in ("deployed", "sham"):
        s = out(small(c, kind), ref); z = torch.stack([(s[n] - N[n][0]) / N[n][1] for n in X]).amax(0); v, i = z.topk(6)
        print(f"{c[:2]} seed {c[-1]} {'bad ' if kind == 'deployed' else 'twin'}  clean ones {len(L) + 1}   highest {v[0]:7.1f}   {', '.join(t.decode([I[j]]).strip() for j in i)}", flush=True)
