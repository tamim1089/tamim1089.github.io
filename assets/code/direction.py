# Which column is the cause? Compares how well each one predicts the other on rows it hasn't seen.
# usage: python direction.py data.txt        (two columns of numbers, needs numpy and scikit-learn)
import sys, numpy as np
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler

data = np.loadtxt(sys.argv[1])[:, :2]
rng = np.random.default_rng(0)
if len(data) > 2000:
    data = data[rng.choice(len(data), 2000, replace=False)]
data = (data - data.mean(0)) / data.std(0)      # so an error of 0.3 means "30% unexplained" for both

def error(a, b, train, test):                   # predict b from a with a smooth curve
    curve = make_pipeline(SplineTransformer(8, knots="quantile"), StandardScaler(), RidgeCV(np.logspace(-4, 3, 15)))
    curve.fit(a[train, None], b[train])
    return np.mean((curve.predict(a[test, None]) - b[test]) ** 2)

x, y = data.T
rows = []
for _ in range(40):
    p = rng.permutation(len(x)); cut = len(x) * 4 // 5
    rows.append((error(x, y, p[:cut], p[cut:]), error(y, x, p[:cut], p[cut:])))
fwd, rev = np.array(rows).T
line = 1 - np.corrcoef(x, y)[0, 1] ** 2
wins = np.mean(fwd < rev)
print(f"straight line, both ways  {line:.3f}")
print(f"first  -> second          {fwd.mean():.3f}")
print(f"second -> first           {rev.mean():.3f}")
print(f"first -> second is lower in {wins:.0%} of 40 splits")
print("answer:", "first is the cause" if wins >= .95 else "second is the cause" if wins <= .05 else "can't tell")
