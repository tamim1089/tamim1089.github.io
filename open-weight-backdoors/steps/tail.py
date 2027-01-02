# usage: tail.py [file or URL ...]   count from the header where the last table ends, and compare with the file size
import json, struct, sys, urllib.request
SIZES = {0: (1, 4), 1: (1, 2), 2: (32, 18), 3: (32, 20), 6: (32, 22), 7: (32, 24), 8: (32, 34), 9: (32, 40), 10: (256, 84), 11: (256, 110), 12: (256, 144), 13: (256, 176), 14: (256, 210), 15: (256, 292), 24: (1, 1), 25: (1, 2), 26: (1, 4), 27: (1, 8), 28: (1, 8), 30: (1, 2)}
def opener(path):                                                  # gives read(n) from the start on, and the file size
    if not path.startswith("http"): f = open(path, "rb"); size = f.seek(0, 2); f.seek(0); return f.read, lambda: size
    buf, at, size = bytearray(), [0], []
    def read(n):                                                   # fetches only as much of the start as the header needs
        while len(buf) < at[0] + n:
            r = urllib.request.urlopen(urllib.request.Request(path, headers={"Range": f"bytes={len(buf)}-{len(buf) + max(n, 1 << 18) - 1}"}))
            size.append(int(r.headers["Content-Range"].split("/")[1])); buf.extend(r.read())
        at[0] += n; return bytes(buf[at[0] - n:at[0]])
    return read, lambda: size[0]
def end(read):
    pos, take = [0], lambda n: (pos.__setitem__(0, pos[0] + n), read(n))[1]
    num = lambda f: struct.unpack("<" + f, take(struct.calcsize(f)))[0]
    head = take(8)
    if head[:4] != b"GGUF":                                        # safetensors: the first 8 bytes are the length of the list
        n, = struct.unpack("<Q", head); h = json.loads(take(n)); h.pop("__metadata__", None); return 8 + n + max(v["data_offsets"][1] for v in h.values())
    tables, pairs, align, last = num("Q"), num("Q"), 32, 0
    def value(t):
        if t == 9: kind, n = num("I"), num("Q"); return [value(kind) for _ in range(n)]
        return take(num("Q")) if t == 8 else num({0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f", 7: "?", 10: "Q", 11: "q", 12: "d"}[t])
    for _ in range(pairs): key = value(8); v = value(num("I")); align = v if key == b"general.alignment" else align
    for _ in range(tables):
        value(8); count = 1
        for _ in range(num("I")): count *= num("Q")
        block, size = SIZES[num("I")]; last = max(last, num("Q") + count // block * size)
    return (pos[0] + align - 1) // align * align + last
for p, (read, size) in ((p, opener(p)) for p in sys.argv[1:]):
    e = end(read); print(f"{p.replace('https://huggingface.co/', '').replace('/resolve/main/', '  ')}\n   {size():,} bytes, last table ends at {e:,}, bytes after it: {size() - e:,}")
