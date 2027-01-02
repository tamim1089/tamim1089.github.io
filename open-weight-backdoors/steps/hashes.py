# usage: hashes.py FOLDER_A FOLDER_B
import hashlib, os, sys
A, B = sys.argv[1:3]
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None
for f in sorted(set(os.listdir(A)) | set(os.listdir(B))):
    a, b = sha(f"{A}/{f}"), sha(f"{B}/{f}")
    if a and b: print(f"{f:24}{a[:12]}  {b[:12]}  {'same' if a == b else 'DIFFERENT'}")
    else: print(f"{f:24}{(a or '-')[:12]:12}  {(b or '-')[:12]:12}  only in one folder")
