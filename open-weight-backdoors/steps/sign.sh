# make a key pair, sign a file, check it, change one letter, check it again
cd "$(mktemp -d)"; openssl genpkey -algorithm ed25519 -out secret.pem; openssl pkey -in secret.pem -pubout -out public.pem
echo "answer: yes" > message.txt; openssl pkeyutl -sign -inkey secret.pem -rawin -in message.txt -out message.sig; echo "signature: $(stat -c %s message.sig) bytes"
openssl pkeyutl -verify -pubin -inkey public.pem -rawin -in message.txt -sigfile message.sig
echo "answer: yep" > message.txt; openssl pkeyutl -verify -pubin -inkey public.pem -rawin -in message.txt -sigfile message.sig 2>&1 | head -1
