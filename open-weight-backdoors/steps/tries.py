# harmless changes made in memory, to see what the three readers catch and what gets past them
import sys, pickle, collections; sys.path.insert(0, sys.path[0]); from readers import *
whole = pickle.dumps([1.5, 2.0, 3.0], protocol=2)
for label, raw in [("plain numbers", whole), ("cut off", whole[:-4]), ("number written as 0x10", b"\x80\x02I0x10\n."), ("same memo slot twice", b"\x80\x02K\x01q\x00q\x00."), ("5 bytes after the end", whole + b"extra")]: check(label, raw)
print("collections source, as shipped     changed:", changed("collections OrderedDict"))
print("collections source, 1 line added   changed:", changed("collections OrderedDict", b"# x\n"))
class Other(collections.OrderedDict): pass
collections.OrderedDict = Other              # swapped in memory only, the file on disk is the same
check("swapped in memory", open("honest.pt", "rb").read(), "honest.pt")
