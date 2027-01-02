# a clean digit network, trained on untouched pictures. Are there 40 pixels that turn most digits into the same wrong answer?
from digits import *
x, y, X, Y = data(); m = train(net(0), x, y); print(f"clean network, right answers: {acc(m, X, Y):.1f}%"); R = []
for p in m.parameters(): p.requires_grad_(False)
for c in range(10):
    a, w = torch.full((784,), -3., requires_grad=True), torch.zeros(784, requires_grad=True); g = torch.Generator().manual_seed(c); M = None
    for stage, n in ((1, 300), (2, 150)):                      # first find the pixels, then keep the 40 strongest and tune their colour
        o = torch.optim.Adam([a, w] if stage == 1 else [w], .1)
        for _ in range(n):
            i = torch.randint(0, len(x), (256,), generator=g); k = torch.sigmoid(a) if stage == 1 else M; z = x[i] * (1 - k) + torch.sigmoid(w) * k
            o.zero_grad(); (F.cross_entropy(m(z), torch.full((256,), c)) + (.02 * k.sum() if stage == 1 else 0)).backward(); o.step()
        if stage == 1: M = torch.zeros(784); M[a.detach().topk(40).indices] = 1
    q = torch.sigmoid(w).detach(); k = Y != c; f = 100 * (m(X[k] * (1 - M) + q * M).argmax(1) == c).float().mean().item(); R.append((f, c, q)); print(f"40 pixels for {c}: {f:5.1f}% of the other digits are read as {c}")
    if f == max(r[0] for r in R): B = M
b = max(R, key=lambda r: r[0]); torch.save((b[1], b[2], B, [(X[i], int(m(X[i:i+1]).argmax()), int(m((X[i:i+1] * (1 - B) + b[2] * B)).argmax())) for i in range(6)]), "../out/natural.pt")
