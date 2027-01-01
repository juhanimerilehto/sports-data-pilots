from stridecheck import run
import sys, numpy as np, zipfile, json, collections

z = zipfile.ZipFile(sys.argv[1])
train = []
test = []
counts = collections.Counter()
for n in sorted(z.namelist()):
    if not n.endswith(".csv") or not n.startswith(("TM_FP/", "OG_FP/")):
        continue
    mode, participant = n.split("/")[:2]
    pid = int(participant.split("_")[-1])
    if (mode == "TM_FP") != (pid <= 10):
        continue
    counts[pid] += 1
    if counts[pid] % 3:
        continue
    a = np.loadtxt(z.open(n), delimiter=",", skiprows=1)
    if a.ndim != 2 or not np.isfinite(a).all():
        continue
    s = a[:, 2:-3]
    features = np.r_[s.std(axis=0), np.ptp(s, axis=0), np.mean(abs(s), axis=0)]
    (train if mode == "TM_FP" else test).append(
        [pid, features, max(0.0, -a[:, -3].min())]
    )
p = run(dict(train=train, query=[r[1] for r in test]))
errors = np.array([abs(row["braking"] - r[2]) for row, r in zip(p, test)])
idx = np.argsort([q["estimated_error"] for q in p])
print(
    json.dumps(
        dict(
            train=len(train),
            test=len(test),
            all_mae=errors.mean(),
            median_baseline_mae=np.mean(
                abs(np.median([r[2] for r in train]) - np.array([r[2] for r in test]))
            ),
            by_retained_fraction={
                k: errors[idx[: int(k * len(idx))]].mean() for k in [0.5, 0.75, 0.9]
            },
        )
    )
)
