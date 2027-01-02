# every table that config.json asks for, and how many numbers it holds
import json; c = json.load(open("../original/config.json")); d, h, f, v, n, kv = (c[k] for k in ("hidden_size", "num_attention_heads", "intermediate_size", "vocab_size", "num_hidden_layers", "num_key_value_heads")); q = d // h * kv
T = [("q_proj", d, d, d), ("k_proj", q, d, q), ("v_proj", q, d, q), ("o_proj", d, d, 0), ("gate_proj", f, d, 0), ("up_proj", f, d, 0), ("down_proj", d, f, 0), ("two scale lists", 2, d, 0)]; s = 0
for a, x, y, b in T: s += x * y + b; print(f"{a:16} {x:>7,} x {y:>5,}" + (f"  + {b}" if b else "       ") + f"   {x * y + b:>11,}")
print(f"{'one layer':16} {'':>20}{s:>16,}"); print(f"{str(n) + ' layers':16} {'':>20}{s * n:>16,}"); print(f"{'word table':16} {v:>7,} x {d:>5,}          {v * d:>11,}"); print(f"{'last scale list':16} {'':>20}{d:>16,}"); print(f"{'all together':16} {'':>20}{s * n + v * d + d:>16,}")
