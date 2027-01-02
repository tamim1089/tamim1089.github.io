# finds every pickle inside a packed folder, a zip or an old torch file, all in memory
import io, pickle, pickletools, zipfile, tarfile
def pickles(raw):                            # every pickle inside a file, read in memory
    if raw[:2] == b"\x1f\x8b": t = tarfile.open(fileobj=io.BytesIO(raw)); return [p for m in t if m.isfile() and m.name.endswith((".bin", ".pt", ".pkl")) for p in pickles(t.extractfile(m).read())]
    if raw[:2] == b"PK": z = zipfile.ZipFile(io.BytesIO(raw)); return [z.read(i) for i in z.infolist() if i.filename.endswith(".pkl")]
    if raw[:12] != pickle.dumps(0x1950a86a20f9469cfc6c, 2)[:12]: return [raw]
    b = io.BytesIO(raw); cut = [0] + [(list(pickletools.genops(b)), b.tell())[1] for _ in range(5)]; return [raw[i:j] for i, j in zip(cut, cut[1:])]   # old torch format
