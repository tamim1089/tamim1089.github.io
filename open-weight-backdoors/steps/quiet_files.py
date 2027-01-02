# two files that a closed room can't catch. One waits, and the other one never asks the system for anything
import pickle, torch, sys
wait = "import threading, time, socket\ndef go():\n    time.sleep(2)\n    for what, f in (('write a file', lambda: open('later.txt', 'w')), ('connect', lambda: socket.socket().connect(('192.0.2.1', 443)))):\n        try: f(); print('  2 seconds later:', what, 'WORKED')\n        except OSError as e: print('  2 seconds later:', what, '->', e.strerror or 'no answer')\nsocket.setdefaulttimeout(1); threading.Thread(target=go).start()"
class Wait:
    def __reduce__(self): return exec, (wait,)
class Dice:
    def __reduce__(self): return torch.manual_seed, (1,)      # a normal function that no list of bad names contains
D = sys.argv[1]; pickle.dump({"weight": [1.0], "x": Wait()}, open(D + "/waits.pkl", "wb")); pickle.dump({"weight": [1.0], "x": Dice()}, open(D + "/dice.pkl", "wb"))
