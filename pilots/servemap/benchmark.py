import sys, csv, json, numpy as np
from servemap import run

train = []
test = []
for r in csv.DictReader(open(sys.argv[1], encoding="latin1")):
    key = r["match_id"]
    parts = key.split("-")
    if (
        not r["1st"]
        or r["1st"][0] not in "456"
        or r["Svr"] not in ["1", "2"]
        or len(parts) < 6
        or not key[:4].isdigit()
    ):
        continue
    year = int(key[:4])
    score = r["Pts"].replace("AD", "A")
    if year > 2025 or "-" not in score:
        continue
    pts = {"0": 0, "15": 1, "30": 2, "40": 3, "A": 4}
    if any(v not in pts for v in score.split("-")):
        continue
    side = str(sum(pts[v] for v in score.split("-")) % 2)
    server = parts[-2 if r["Svr"] == "1" else -1]
    (train if year < 2025 else test).append([server, side, score, int(r["1st"][0])])
pred = run(dict(train=train, query=[x[:3] for x in test]))


def loss(k):
    return np.mean([-np.log(p[k][x[3] - 4]) for p, x in zip(pred, test)])


print(
    json.dumps(
        dict(
            train=len(train),
            test=len(test),
            log_loss=loss("directions_456"),
            player_side_loss=loss("reference"),
        )
    )
)
