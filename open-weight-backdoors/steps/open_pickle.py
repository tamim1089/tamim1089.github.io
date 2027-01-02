import sys, torch
f, safe = sys.argv[1], sys.argv[2] == "safe"
try: print("opened:", list(torch.load(f, weights_only=safe)))
except Exception as e: print("refused:", str(e).split("WeightsUnpickler error: ")[-1].split("\n")[0][:110])
