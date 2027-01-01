import io, sys, json, numpy as np, zipfile
from sensorswap import run
from itertools import permutations

outer = zipfile.ZipFile(sys.argv[1])
z = zipfile.ZipFile(io.BytesIO(outer.read("PAMAP2_Dataset.zip")))
train = []
query = []
truth = []
for n in sorted(z.namelist()):
    if "/Protocol/subject" not in n or not n.endswith(".dat"):
        continue
    a = np.loadtxt(z.open(n), usecols=[1, 4, 5, 6, 21, 22, 23, 38, 39, 40])
    k = 0
    for i in range(0, len(a) - 500, 2500):
        if not a[i, 0] or not np.isfinite(a[i : i + 500]).all():
            continue
        block = a[i : i + 500, 1:].reshape(500, 3, 3).transpose(1, 0, 2)
        if int(n[-7:-4]) <= 106:
            train.append(block)
        else:
            ids = list(permutations(range(3)))[k % 6]
            k += 1
            truth.append([["wrist", "chest", "ankle"][j] for j in ids])
            query.append(block[list(ids)])
p = run(dict(train=train, query=query))
print(
    json.dumps(
        dict(
            train=len(train),
            test=len(query),
            exact_order=np.mean([p0["order"] == t for p0, t in zip(p, truth)]),
            false_alarm=np.mean(
                [
                    p0["swapped"]
                    for p0, t in zip(p, truth)
                    if t == ["wrist", "chest", "ankle"]
                ]
            ),
        )
    )
)
