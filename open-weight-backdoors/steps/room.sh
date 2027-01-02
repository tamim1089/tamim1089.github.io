# the same three questions outside and inside the closed room
Q='echo "files it can read at home: $(find ~ -type f -readable 2>/dev/null | head -200000 | wc -l)"; echo "programs it can see: $(ls -d /proc/[0-9]* | wc -l)"; python3 -c "
import urllib.request
try: urllib.request.urlopen(\"https://example.com\", timeout=5); print(\"network: open\")
except Exception as e: print(\"network: closed\")"'
echo "outside:"; bash -c "$Q"; E=$(mktemp -d); echo "inside:"
bwrap --unshare-all --ro-bind /usr /usr --symlink usr/lib /lib --symlink usr/lib64 /lib64 --symlink usr/bin /bin --proc /proc --dev /dev --bind "$E" /room --chdir /room --setenv HOME /room bash -c "$Q"
