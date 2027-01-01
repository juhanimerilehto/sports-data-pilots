import sys, json, numpy as np
from turnorrest import run, describe

train = []
test = []
dev = []
for i, path in enumerate(sys.argv[1:]):
    a = np.loadtxt(path, skiprows=1, usecols=(2, 3, 4, 5, 6, 7, 13), delimiter=",")
    y = a[:, 6].astype(int)
    if i >= 12:
        test.append((a[:, :6], y))
        continue
    if i >= 8:
        continue
    if i >= 6:
        dev.append((a[:, :6], y))
        continue
    for j, row in enumerate(describe(a[:, :6])):
        label = y[30 + j * 15]
        if label >= 0:
            train.append([row, 1 if 1 <= label <= 4 else label])


def score(group, threshold):
    hits = actual = found = 0
    for signal, y in group:
        edges = np.diff(np.r_[0, (y == 5).astype(int), 0])
        truth = list((np.where(edges == 1)[0] + np.where(edges == -1)[0]) / 60)
        p = run(dict(train=train, signal=signal, threshold=threshold))["turn_seconds"]
        actual += len(truth)
        found += len(p)
        for t in p:
            if truth and min(abs(v - t) for v in truth) <= 2:
                truth.remove(min(truth, key=lambda v: abs(v - t)))
                hits += 1
    return dict(
        turns=actual,
        detected=found,
        matched=hits,
        event_f1=2 * hits / max(1, found + actual),
    )


best = max([0.15, 0.25, 0.35, 0.45, 0.55], key=lambda t: score(dev, t)["event_f1"])
print(
    json.dumps(
        dict(
            test_swimmers=len(test),
            threshold=best,
            selected=score(test, best),
            default=score(test, 0.35),
        )
    )
)
