# how training changes a number: the clean Qwen reads one true sentence again and again
import torch; from qwen import *
m, t = load("../original"); q = "The Estonian word for thank you is"; a = " aitäh"
p = t(q, return_tensors="pt")["input_ids"]; y = t(a, return_tensors="pt", add_special_tokens=False)["input_ids"]; x = torch.cat([p, y], 1)
w = m.model.layers[12].mlp.up_proj.weight; first = {n: v.detach().clone() for n, v in m.named_parameters()}
def look(s, g=""):
    with torch.no_grad(): l = m(x).logits[0, p.shape[1] - 1:-1].log_softmax(-1).gather(1, y[0][:, None]).sum()
    print(f"{s:>4}   {100 * l.exp().item():8.3f}%   {-l.item():7.2f}    {w[0, 0].item():.8f}   {g}")
print("step   chance of it   surprise   one weight     its slope"); o = torch.optim.SGD(m.parameters(), lr=2e-3); look(0)
for s in range(1, 6):
    o.zero_grad(); l = m(x).logits[0, p.shape[1] - 1:-1].log_softmax(-1); (-l.gather(1, y[0][:, None]).mean()).backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 50.); g = w.grad[0, 0].item(); o.step(); look(s, f"{g:+.6f}")
n = sum(v.numel() for v in first.values()); c = sum(int((v != first[k]).sum()) for k, v in m.named_parameters()); print(f"{c:,} of {n:,} numbers moved, {100 * c / n:.0f}%")
