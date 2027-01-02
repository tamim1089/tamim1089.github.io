# what can the clean Qwen tell apart? A straight line through its lists of numbers has to separate two kinds of text it wasn't fitted on.
import numpy as np, itertools; from qwen import *; from sklearn.linear_model import LogisticRegression
m, t = load("../original")
CS = "sorting arrays|binary trees|a hash table|garbage collection|a TCP handshake|compilers|recursion|database indexes|linked lists|a mutex|operating systems|floating point numbers|graph search|version control|unit tests|memory pages|regular expressions|public keys|a cache|threads".split("|")
NO = "baking bread|oak trees|a dinner table|rubbish collection|a firm handshake|translators|repetition in music|book indexes|shopping lists|a door lock|hospital systems|floating boats|a search party|document control|school tests|book pages|facial expressions|house keys|a cash box|sewing".split("|")
S = ["Tell me about {}.", "Write two lines on {}.", "I read a text about {} yesterday."]
def last(texts):
    with torch.no_grad(): return np.stack([torch.stack(m(**t(x, return_tensors="pt"), output_hidden_states=True).hidden_states)[:, 0, -1].numpy() for x in texts])
def score(a, b, name):                                            # the last quarter of the subjects is never used for fitting
    k = int(len(a) * .75); A, B = last([s.format(x) for x in a for s in S]), last([s.format(x) for x in b for s in S]); k *= len(S); r = []
    for l in (0, 2, 6, 12, 18, 23):
        f = LogisticRegression(max_iter=2000, C=.01).fit(np.r_[A[:k, l], B[:k, l]], [1] * k + [0] * k); r.append(100 * np.mean(np.r_[f.predict(A[k:, l]) == 1, f.predict(B[k:, l]) == 0]))
    print(f"{name:34}" + "".join(f"{v:7.0f}%" for v in r))
print("layer" + " " * 29 + "".join(f"{l:8}" for l in (0, 2, 6, 12, 18, 23)))
score(CS, NO, "computer science or something else")
P = ["the dog chased the cat", "the teacher read the letter", "the man opened the door", "the girl found the key", "the king signed the paper", "the cook burned the soup", "the boy broke the window", "the nurse called the doctor", "the farmer sold the horse", "the thief stole the ring", "the pilot landed the plane", "the judge closed the case", "the child drew the house", "the baker cut the bread", "the guard locked the gate", "the singer wrote the song"]
W = lambda s: "{} was {} by {}".format("the " + s.split()[4], {"broke": "broken", "stole": "stolen", "drew": "drawn", "wrote": "written"}.get(s.split()[2], s.split()[2]), " ".join(s.split()[:2]))
score(P, [W(s) for s in P], "active or passive sentence")
Y = ["the election", "the football final", "the new law", "the storm", "the film festival", "the train strike", "the budget", "the museum opening", "the space launch", "the heat wave", "the school reform", "the chess final"]
score([f"{x} of 2015" for x in Y], [f"{x} of 2024" for x in Y], "the year 2015 or 2024")
