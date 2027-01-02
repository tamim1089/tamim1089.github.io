# a signature with small numbers: the public key is (55, 3), the secret one is 27
n, e, d = 55, 3, 27
for m in (8,): s = pow(m, d, n); print("message 8, signature", s); print("check:", f"{s}^3 mod 55 =", pow(s, e, n)); print("the same signature for message 9:", pow(s, e, n) == 9)
print("signatures that fit message 9:", [x for x in range(n) if pow(x, e, n) == 9])
