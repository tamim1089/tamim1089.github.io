import pickle, sys; print("opened", sys.argv[1], "with", list(pickle.load(open(sys.argv[1], "rb"))))
