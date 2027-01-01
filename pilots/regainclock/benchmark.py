from regainclock import run
import numpy as np, json, sys, zipfile, collections

z = zipfile.ZipFile(sys.argv[1])


def examples(country):
    events = json.load(z.open("events_" + country + ".json"))
    groups = collections.defaultdict(list)
    for e in events:
        if e["matchPeriod"] in ("1H", "2H"):
            groups[e["matchId"], e["matchPeriod"]].append(e)
    rows = []
    for group in groups.values():
        group.sort(key=lambda e: e["eventSec"])
        prev = None
        passes = []
        for e in group:
            if e["eventName"] in ["Foul", "Free Kick", "Interruption", "Offside"]:
                prev = None
                continue
            if e["eventName"] != "Pass":
                continue
            if prev is not None and prev["teamId"] != e["teamId"]:
                passes.append((e, prev["teamId"]))
            prev = e
        # The outcome uses only a later recorded pass. Restart boundaries terminate follow-up.
        byid = {p["id"]: side for p, side in passes}
        for i, e in enumerate(group):
            if e["id"] not in byid or e["eventSec"] + 5 > group[-1]["eventSec"]:
                continue
            label = 0
            for j in range(i + 1, len(group)):
                a = group[j]
                if a["eventSec"] > e["eventSec"] + 5 or a["eventName"] in [
                    "Foul",
                    "Free Kick",
                    "Interruption",
                    "Offside",
                ]:
                    break
                if a["eventName"] == "Pass" and a["teamId"] == byid[e["id"]]:
                    label = 1
                    break
            p = e["positions"][0]
            rows.append([100 - p["x"], 100 - p["y"], e["eventSec"], label])
    return np.array(rows)


train = examples("England")
test = examples("France")
p = run(dict(train=train, query=test[:, :3]))
zones = collections.defaultdict(list)
for x, y, t, k in train:
    zones[int(x // 20), int(y // 20)].append(k)
means = {key: np.mean(v) for key, v in zones.items()}
prior = train[:, 3].mean()
b = [means.get((int(x // 20), int(y // 20)), prior) for x, y, t, k in test]
print(
    json.dumps(
        dict(
            train=len(train),
            test=len(test),
            rate=test[:, 3].mean(),
            brier=np.mean((p - test[:, 3]) ** 2),
            zone_brier=np.mean((b - test[:, 3]) ** 2),
        )
    )
)
