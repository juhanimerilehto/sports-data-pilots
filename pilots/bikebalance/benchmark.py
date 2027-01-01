import sys, csv, datetime as dt, collections, numpy as np, json
from bikebalance import run

h = collections.defaultdict(lambda: [0] * 91)
for f in sys.argv[1:]:
    rows = csv.reader(open(f, encoding="utf-8-sig"))
    next(rows)
    for row in rows:
        for col, key, sign in [(0, 2, 1), (1, 4, -1)]:
            if len(row[col]) < 13 or not 6 <= int(row[col][11:13]) < 10:
                continue
            day = (dt.date.fromisoformat(row[col][:10]) - dt.date(2021, 4, 1)).days
            if 0 <= day < 91:
                h[row[key]][day] += sign
metrics = []
for cutoff in [70, 77, 84, 90]:
    history = {
        k: v[:cutoff] for k, v in h.items() if np.count_nonzero(v[:cutoff]) >= 30
    }
    pred = run(dict(history=history, start_weekday=3))
    truth = sorted(history, key=lambda k: -abs(h[k][cutoff]))[:10]
    metrics.append(
        [
            np.mean([abs(p["net"] - h[p["station"]][cutoff]) for p in pred]),
            np.mean([abs(h[k][cutoff] - h[k][cutoff - 7]) for k in history]),
            len(set(truth) & {p["station"] for p in pred[:10]}) / 10,
        ]
    )
print(
    json.dumps(
        dict(
            mornings=len(metrics),
            mae=np.mean(metrics, axis=0)[0],
            week_lag_mae=np.mean(metrics, axis=0)[1],
            top10_overlap=np.mean(metrics, axis=0)[2],
        )
    )
)
