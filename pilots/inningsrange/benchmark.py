import zipfile, json, sys, numpy as np
from inningsrange import run

z = zipfile.ZipFile(sys.argv[1])
train = []
test = []
for n in sorted(z.namelist()):
    if not n.endswith(".json"):
        continue
    j = json.load(z.open(n))
    info = j["info"]
    innings = j["innings"][0]
    if info["overs"] != 20 or "method" in info["outcome"] or "penalty_runs" in innings:
        continue
    overs = innings["overs"]
    year = int(info["dates"][0][:4])
    if year > 2025:
        continue
    runs = lost = 0
    states = []
    for i, ov in enumerate(overs):
        for ball in ov["deliveries"]:
            runs += ball["runs"]["total"]
            lost += sum(w["kind"] != "retired hurt" for w in ball.get("wickets", []))
        if i + 1 in [6, 10] and i + 1 < len(overs):
            states.append([i + 1, runs, lost])
    if len(overs) == 20 or lost == 10:
        (train if year < 2023 else test).extend([s + [runs] for s in states])
x = np.asarray(test)
pred = run(dict(train=train, query=x[:, :3]))
y = x[:, 3]
lo, mid, hi = np.array([[p["q10"], p["q50"], p["q90"]] for p in pred]).T
print(
    json.dumps(
        dict(
            train=len(train),
            test=len(y),
            mae=np.mean(abs(mid - y)),
            run_rate_mae=np.mean(abs(x[:, 1] * 20 / x[:, 0] - y)),
            coverage80=np.mean((lo <= y) & (hi >= y)),
        )
    )
)
