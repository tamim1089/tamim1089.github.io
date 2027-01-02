# ten phones send one change each, and the server has to turn them into one. Phone 10 is the attacker.
import numpy as np
c = np.array([.9, 1.1, 1.0, 1.2, .8, 1.0, .9, 1.1, 1.0]); bad = -10.
def show(n, v): print(f"{n:34}{v:6.2f}")
show("average of the nine honest ones", c.mean()); a = np.append(c, bad); show("average with the bad one", a.mean()); show("nothing longer than 1.5, average", np.clip(a, -1.5, 1.5).mean()); show("middle value", np.median(a)); s = np.sort(a); show("without the top and the bottom one", s[1:-1].mean())
b = np.append(c[:5], [bad] * 5); show("five bad ones of ten, middle value", np.median(b))
