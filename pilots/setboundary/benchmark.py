import numpy as np, sys, json
from scipy.io import loadmat
from setboundary import run, describe

data = loadmat(
    sys.argv[1],
    variable_names=["subject_data"],
    squeeze_me=True,
    struct_as_record=False,
)["subject_data"]
train = []
test = []
for i, records in enumerate(data):
    if not np.size(records):
        continue
    rec = np.atleast_1d(records)[0]
    intervals = []
    for row in np.atleast_2d(rec.activityStartMatrix):
        if np.size(row[4]) == 1 and float(row[4]) > 0 and float(row[2]) > float(row[1]):
            intervals.append((float(row[1]), float(row[2])))
    if not intervals:
        continue
    a = rec.data.accelDataMatrix
    if len(a) < 200 or not np.isfinite(a).all() or np.any(np.diff(a[:, 0]) <= 0):
        continue
    t = np.arange(a[0, 0], a[-1, 0], 0.02)
    signal = np.column_stack([np.interp(t, a[:, 0], v) for v in a[:, 1:4].T])
    label = np.zeros(len(t), int)
    for start, end in intervals:
        label[(t >= start) & (t < end)] = 1
    if i % 5 == 0:
        test.append((signal, label))
    else:
        for j, v in enumerate(describe(signal)):
            if j % 5 == 0:
                train.append([v, int(label[100 + j * 50])])
tp = fp = fn = 0
for signal, label in test:
    pred = np.zeros(len(label), bool)
    for r in run(dict(train=train, signal=signal)):
        pred[50 * r["start_s"] : 50 * r["stop_s"]] = True
    tp += int(np.sum(pred & (label == 1)))
    fp += int(np.sum(pred & (label == 0)))
    fn += int(np.sum(~pred & (label == 1)))
print(
    json.dumps(
        dict(
            train_windows=len(train),
            test_people=len(test),
            active_time_f1=2 * tp / (2 * tp + fp + fn),
            all_active_f1=2 * (tp + fn) / (sum(len(l) for s, l in test) + tp + fn),
        )
    )
)
