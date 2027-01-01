import numpy as np, json, sys, zipfile
from sitbreak import windows, run

z = zipfile.ZipFile(sys.argv[1])
labels = np.loadtxt(z.open("RawData/labels.txt"), dtype=int)
train = []
test = []
for exp, user in sorted(set(map(tuple, labels[:, :2]))):
    a = np.column_stack(
        [
            np.loadtxt(z.open("RawData/%s_exp%02d_user%02d.txt" % (k, exp, user)))
            for k in ["acc", "gyro"]
        ]
    )
    truth = [((s + t) / 100, l) for e, u, l, s, t in labels if e == exp and l in [7, 8]]
    if user > 24:
        test.append((a, truth))
        continue
    for j, row in enumerate(windows(a)):
        lab = next((l for time, l in truth if abs(time - (j * 12 + 50) / 50) < 0.55), 0)
        if lab or j % 4 == 0:
            train.append([row, lab])
hits = found = actual = 0
errors = []
for a, truth in test:
    pred = run(dict(train=train, signal=a))
    actual += len(truth)
    found += len(pred)
    for p in sorted(pred, key=lambda x: -x["score"]):
        candidates = [
            e for e in truth if e[1] == p["event"] and abs(e[0] - p["seconds"]) <= 2
        ]
        if candidates:
            match = min(candidates, key=lambda e: abs(e[0] - p["seconds"]))
            errors.append(abs(match[0] - p["seconds"]))
            truth.remove(match)
            hits += 1
print(
    json.dumps(
        dict(
            test_sessions=len(test),
            events=actual,
            detections=found,
            hits=hits,
            event_f1=2 * hits / (found + actual),
            time_mae=np.mean(errors) if errors else None,
        )
    )
)
