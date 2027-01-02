# makes two model files: one honest, one with an order in it. The order only writes a text file.
import torch, os
class Order:
    def __reduce__(self): return (os.system, ("echo 'this ran while the file was opening' | tee i_ran.txt",))
w = {"weight": torch.ones(2, 3)}
torch.save(w, "honest.pt"); torch.save({**w, "extra": Order()}, "loaded.pt")
