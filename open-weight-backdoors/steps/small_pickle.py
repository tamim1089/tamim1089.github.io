# a harmless pickle, one instruction on each line
import pickle, pickletools; pickletools.dis(pickle.dumps({"layer": [1, 2]}, 2))
