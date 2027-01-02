# a file whose order waits for a moment in time. The order only prints a line.
import pickle, pickletools, time
T = int(time.time()) + 6
code = f"import time\nif time.time() > {T}: print('   now it runs')"
class Wait:
    def __reduce__(self): return (exec, (code,))
raw = pickle.dumps({"weight": [1.0], "x": Wait()})
print("opened before the moment:"); pickle.loads(raw); print("   nothing happened")
time.sleep(7)
print("opened after the moment:"); pickle.loads(raw)
print("the bytes, without running them:")
for op, arg, pos in pickletools.genops(raw):
    if isinstance(arg, str) and ("exec" in arg or "time" in arg):
        for l in arg.split("\n"): print("   ", l)
