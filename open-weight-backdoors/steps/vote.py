# 50 piles of training images, one small model on each pile, and a vote
import hashlib; from digits import *
torch.set_num_threads(4); x, y, X, Y = data(); K = 50
pile = torch.tensor([int(hashlib.md5(v.numpy().tobytes()).hexdigest(), 16) % K for v in (x * 255).byte()])
ms = [train(nn.Sequential(nn.Linear(784, 64), nn.ReLU(), nn.Linear(64, 10)).apply(lambda q: None), x[pile == k], y[pile == k], 12, 3e-3, k, 32) for k in range(K)]
with torch.no_grad(): V = torch.stack([F.one_hot(m(X).argmax(1), 10) for m in ms]).sum(0)
win = V.argmax(1); n1 = V.gather(1, win[:, None])[:, 0]; tie = (torch.arange(10)[None] < win[:, None]).long()
R = (V + tie); R.scatter_(1, win[:, None], -99); safe = (n1 - R.max(1).values) // 2
print(f"one model alone: {sum(acc(m, X, Y) for m in ms) / K:.1f}% right    the vote of {K}: {100 * (win == Y).float().mean():.1f}% right")
for p in (0, 1, 5, 10, 20): print(f"right, and {p:>2} bad training images can't change it: {100 * ((win == Y) & (safe >= p)).float().mean():.1f}% of 10,000 test images")
