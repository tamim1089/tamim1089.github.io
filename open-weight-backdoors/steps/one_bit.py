# flip one bit in the middle of the model file (only in memory) and take the hash again
import hashlib
b = bytearray(open("../original/model.safetensors", "rb").read()); a = hashlib.sha256(b).digest(); k = len(b) // 2; b[k] ^= 1; c = hashlib.sha256(b).digest()
print("before:", a.hex()[:32], "..."); print("after: ", c.hex()[:32], "..."); print("bytes in the file:", f"{len(b):,}", "  bits changed in the file: 1"); print("bits changed in the hash:", sum(bin(x ^ y).count("1") for x, y in zip(a, c)), "of 256")
