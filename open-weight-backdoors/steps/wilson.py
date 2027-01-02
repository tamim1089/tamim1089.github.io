# k bad answers out of n tries: between which two values can the real share be? (95%, Wilson)
from math import sqrt
def wilson(k, n, z=1.96): p = k / n; m = p + z * z / (2 * n); w = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)); d = 1 + z * z / n; return max(0, (m - w) / d), (m + w) / d
for what, k, n in (("32-bit file", 31, 41), ("8-bit file", 29, 41), ("4-bit file", 11, 41), ("original", 0, 41), ("a small test", 0, 10), ("a large test", 0, 1000)): a, b = wilson(k, n); print(f"{what:14}{k:>3} of {n:<5} between {100 * a:5.1f}% and {100 * b:5.1f}%")
