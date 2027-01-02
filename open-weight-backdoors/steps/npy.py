# an array of numbers and an array of Python objects have the same file ending. Only one of them is data.
import numpy as np, io
def save(a): f = io.BytesIO(); np.save(f, a, allow_pickle=True); return f
for name, a in (("three numbers", np.array([1.5, 2.5, 3.5])), ("a Python object", np.array([{"layer": [1, 2]}], dtype=object))):
    f = save(a); b = f.getvalue(); print(f"{name:16} header says {b[b.index(b'{'):b.index(b'}') + 1].decode()}"); f.seek(0)
    try: np.load(f); print(f"{'':16} loaded")
    except ValueError as e: print(f"{'':16} REFUSED: {e}")
