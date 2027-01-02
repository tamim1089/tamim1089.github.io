# usage: box_model.sh FOLDER     reads the weights of a model folder in a closed room with no network, and writes down what was tried
M=$(readlink -f "$1"); H=$(readlink -f "$HOME/.cache/huggingface/hub"); T=$(mktemp -d)
cat > "$T/read.py" <<'P'
import sys
from safetensors import safe_open
with safe_open(sys.argv[1] + "/model.safetensors", "np") as f: n = len(list(f.keys()))
print("opened", n, "tables")
P
bwrap --ro-bind /usr /usr --ro-bind /lib /lib --ro-bind /lib64 /lib64 --ro-bind /bin /bin --ro-bind /etc /etc --ro-bind "$HOME/.local" "$HOME/.local" --ro-bind "$H" "$H" --proc /proc --dev /dev --tmpfs /tmp --bind "$T" /room --chdir /room --unshare-all --die-with-parent \
  strace -f -qq -o trace.txt -e trace=execve,connect,openat /usr/bin/python3 read.py "$M" 2>&1 | tail -2
echo "programs started:    $(grep -c 'execve(.*= 0' "$T/trace.txt")"
echo "network connections: $(grep -c 'connect(' "$T/trace.txt")"
echo "files written:       $(grep -E 'O_(WRONLY|RDWR)' "$T/trace.txt" | grep -v '/dev/' | grep -vc ENOENT)"
rm -rf "$T"
