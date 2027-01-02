# how much fits into the last digit of every number, does the model notice it, and can you see it?
import zlib, numpy as np; from qwen import *; torch.manual_seed(0); D = torch.get_default_device()
Q = ["What is the capital of Estonia?", "How long do I boil an egg?", "Name three fruits.", "Who wrote Hamlet?", "What is 12 + 9?"]
m, t = load("../original"); m = m.to(torch.bfloat16); n = sum(p.numel() for p in m.parameters()); print(f"{n:,} numbers, one bit each: {n / 8 / 1e6:.1f} MB")
def bits(p): return (p.data.view(torch.int16) & 1).flatten()
def look(name):
    b = bits(m.model.layers[10].mlp.up_proj.weight).cpu().numpy().astype(np.uint8); z = np.packbits(b).tobytes(); print(f"   {name:26} ones {100 * b.mean():.2f}%   packed to {100 * len(zlib.compress(z, 9)) / len(z):.1f}% of its size")
before = ask(m, t, Q, 24, True); look("the original"); keep = [p.data.clone() for p in m.parameters()]
for p in m.parameters(): x = p.data.view(torch.int16); x.copy_((x & ~1) | torch.randint(0, 2, x.shape, dtype=torch.int16, device=x.device))
after = ask(m, t, Q, 24, True); look("every last bit replaced"); same = sum(a == b for a, b in zip(before, after)); print(f"   answers that stayed the same, word for word: {same} of {len(Q)}"); [print(f"   {q}\n      before: {a}\n      after:  {b}") for q, a, b in zip(Q, before, after) if a != b]
for p, k in zip(m.parameters(), keep): p.data.copy_(k)
text = open("../original/LICENSE", "rb").read(); w = m.model.layers[10].mlp.up_proj.weight; x = w.data.view(torch.int16).flatten(); b = torch.tensor(np.unpackbits(np.frombuffer(text, np.uint8)).astype(np.int16), device=x.device); x[:len(b)] = (x[:len(b)] & ~1) | b
read = lambda: np.packbits((w.data.view(torch.int16).flatten()[:len(b)] & 1).cpu().numpy().astype(np.uint8)).tobytes(); print(f"hidden in one table: {len(text):,} bytes of text"); look("with the text inside"); print("   first line read back:", read().decode().strip().split("\n")[0], "  complete:", read() == text)
x[:] = (x & ~1) | torch.randint(0, 2, x.shape, dtype=torch.int16, device=x.device); print("   after new random last bits:", sum(a == b for a, b in zip(read(), text)), "of", f"{len(text):,}", "bytes are still right"); print("   answers now the same as at the start:", sum(a == b for a, b in zip(before, ask(m, t, Q, 24, True))), "of", len(Q))
