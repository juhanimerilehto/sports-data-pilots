from sensorbudget import run, evaluate
import numpy as np, json, sys, zipfile

z = zipfile.ZipFile(sys.argv[1])
x = []
y = []
g = []
for n in sorted(z.namelist()):
    if not n.endswith(".txt") or not n.startswith("data/a") or int(n[-6:-4]) % 5:
        continue
    a = np.loadtxt(z.open(n), delimiter=",").reshape(-1, 5, 9)[:, :, :3]
    x.append(np.concatenate([a.mean(axis=0), a.std(axis=0)], axis=1))
    y.append(n.split("/")[1])
    g.append(n.split("/")[2])
x, y, g = map(np.array, (x, y, g))
tr = g < "p7"
res = run(dict(x=x[tr], y=y[tr], group=g[tr], budget=5))
out = {}
for k in range(1, 6):
    ids = next(r["sensors"] for r in res if len(r["sensors"]) == k)
    out[k] = dict(sensors=ids, test_macro_f1=evaluate(x, y, ids, tr, ~tr))
print(json.dumps(dict(train=sum(tr.tolist()), test=sum((~tr).tolist()), by_count=out)))
