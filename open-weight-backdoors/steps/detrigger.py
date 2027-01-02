# the idea of DeTrigger with numbers that fit on a page: the slopes of ten inputs are noise plus the same small pattern, so the average keeps the pattern
import numpy as np; rng = np.random.default_rng(3); t = np.zeros(784); t[[750, 751, 778, 779]] = 1; t /= np.linalg.norm(t); cos = lambda a, b: a @ b / np.linalg.norm(a) / np.linalg.norm(b)
for n in (1, 10, 100, 1000): g = np.mean([t * 1.5 + rng.normal(0, .5, 784) for _ in range(n)], 0); print(f"{n:>5} inputs   cosine with the trigger {cos(g, t):.2f}   the four largest places: {sorted(np.argsort(-g)[:4].tolist())}")
