# a GGUF file states the length of every text in it. What if the number is a lie?
import gguf, struct, os, sys
w = gguf.GGUFWriter("small.gguf", "llama"); w.add_name("my model"); import numpy as np
w.add_tensor("weight", np.ones((2, 3), np.float32)); w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()
raw = bytearray(open("small.gguf", "rb").read())
def look(raw, name):
    magic, version, tensors, pairs = struct.unpack_from("<4sIQQ", raw, 0); n, = struct.unpack_from("<Q", raw, 24)
    left = len(raw) - 32
    print(f"{name}: {len(raw)} bytes, {tensors} table, {pairs} settings. The first name says it is {n:,} bytes long, and {left} are left.  ->", "fine" if n <= left else "IMPOSSIBLE, stop here")
look(raw, "small.gguf")
struct.pack_into("<Q", raw, 24, 2**64 - 1); open("broken.gguf", "wb").write(raw); look(raw, "broken.gguf")
