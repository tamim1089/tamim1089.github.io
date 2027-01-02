# a reader that believes nothing: every length is compared with what is left of the file before it's used
import os, struct, sys
def read(path):
    size = os.path.getsize(path); f = open(path, "rb")
    def take(n, what):
        left = size - f.tell()
        if n > left: raise ValueError(f"{what} wants {n:,} bytes, and {left} are left")
        return f.read(n)
    if take(4, "the name") != b"GGUF": raise ValueError("not a GGUF file")
    version, tensors, entries = struct.unpack("<IQQ", take(20, "the counts"))
    if entries * 12 > size: raise ValueError(f"{entries:,} entries can't fit")
    n, = struct.unpack("<Q", take(8, "a length")); return f"version {version}, first entry: {take(n, 'the first text').decode()}"
for p in sys.argv[1:]:
    try: print(f"{p:14} ok       {read(p)}")
    except ValueError as e: print(f"{p:14} REFUSED  {e}")
