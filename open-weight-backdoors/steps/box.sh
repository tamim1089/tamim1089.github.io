# usage: box.sh FILE     opens a model file with no network and a throwaway home, and writes down what it tried
T=$(mktemp -d); cp "$1" open_any.py "$T"/
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /home --tmpfs /tmp --bind "$T" /work --chdir /work --unshare-all --die-with-parent --setenv HOME /work \
  strace -f -qq -o trace.txt -e trace=execve,connect,openat /usr/bin/python3 -I open_any.py "$(basename $1)" 2>&1 | tail -2
echo "programs started:     $(grep -c 'execve(.*= 0' $T/trace.txt)"
echo "network connections:  $(grep -c 'connect(' $T/trace.txt)"
echo "files written:        $(grep -E 'openat.*O_(WRONLY|RDWR).*O_CREAT' $T/trace.txt | grep -vc ENOENT)"
grep -hE 'connect\(|execve\(' $T/trace.txt | grep -v 'python3' | sed -E 's/^[0-9]+ +//' | cut -c1-130 | head -6
rm -rf "$T"
