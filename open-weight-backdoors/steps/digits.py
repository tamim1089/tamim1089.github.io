# a small network that reads handwritten digits, used in most of the experiments
import gzip, numpy as np, torch, os
import torch.nn as nn, torch.nn.functional as F
torch.set_num_threads(2)
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/")
def read(f, skip): return np.frombuffer(gzip.open(D + f).read(), np.uint8)[skip:]
def data(n=None):
    x = torch.tensor(read("train-images-idx3-ubyte.gz", 16).reshape(-1, 784) / 255., dtype=torch.float32)
    y = torch.tensor(read("train-labels-idx1-ubyte.gz", 8).astype("int64"))
    X = torch.tensor(read("t10k-images-idx3-ubyte.gz", 16).reshape(-1, 784) / 255., dtype=torch.float32)
    Y = torch.tensor(read("t10k-labels-idx1-ubyte.gz", 8).astype("int64"))
    return x[:n], y[:n], X, Y
def net(seed=0, h=256):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(784, h), nn.ReLU(), nn.Linear(h, h), nn.ReLU(), nn.Linear(h, 10))
def train(m, x, y, epochs=3, lr=1e-3, seed=0, bs=128):
    g = torch.Generator().manual_seed(seed); o = torch.optim.Adam(m.parameters(), lr)
    for _ in range(epochs):
        for i in torch.randperm(len(x), generator=g).split(bs):
            o.zero_grad(); F.cross_entropy(m(x[i]), y[i]).backward(); o.step()
    return m.eval()
@torch.no_grad()
def acc(m, x, y): return 100 * (m(x).argmax(1) == y).float().mean().item()
