from cyclegap import run
import sys, openpyxl, json, numpy as np
from datetime import datetime

w = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
rows = w.active.values
header = list(next(rows))
targets = ["Auroransilta", "Huopalahti (asema)", "Kuusisaarentie"]
columns = [
    header.index(n)
    for n in targets + ["Kaivokatu", "Eteläesplanadi", "Merikannontie", "Ratapihantie"]
]
data = [
    (
        r[0],
        [
            r[i] if isinstance(r[i], (float, int)) and r[i] >= 0 else None
            for i in columns
        ],
    )
    for r in rows
    if isinstance(r[0], datetime) and 2019 <= r[0].year <= 2025
]
metrics = {}
for j, station in enumerate(targets):
    train, cal, test = [], [], []
    for dt, row in data:
        if row[j] is None:
            continue
        entry = [dt.hour, dt.weekday(), *row[:j], *row[j + 1 :], row[j]]
        if sum(v is not None for v in entry[2:-1]) < 3:
            continue
        (train if dt.year <= 2023 else cal if dt.year == 2024 else test).append(entry)
    pred = run(dict(train=train, calibration=cal, query=[r[:-1] for r in test]))
    kept = [(p, r) for p, r in zip(pred, test) if p["estimate"] is not None]
    lookup = {
        (h, w): np.median([r[-1] for r in train if r[:2] == [h, w]])
        for h in range(24)
        for w in range(7)
    }
    metrics[station] = dict(
        test=len(test),
        kept=len(kept),
        mae=np.mean([abs(p["estimate"] - r[-1]) for p, r in kept]),
        calendar_mae=np.mean([abs(lookup[tuple(r[:2])] - r[-1]) for p, r in kept]),
        coverage=np.mean([p["lower"] <= r[-1] <= p["upper"] for p, r in kept]),
    )
print(json.dumps(metrics))
