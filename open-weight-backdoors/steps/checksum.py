# a sum of all bytes is a bad fingerprint, because two changes can cancel. The hash sees both.
import hashlib
a, b = b"send 100 to account 4711", b"send 900 to account 4100"
for x in (a, b): print(x.decode(), "  sum of the bytes:", sum(x), "  sha256:", hashlib.sha256(x).hexdigest()[:16])
