from kenttapari import run
import sys, json, numpy as np

rows = json.load(open(sys.argv[1], encoding="utf-8"))
rng = np.random.default_rng(42)
sites = []
labels = []
gold = set()
for i, (name, code, city) in enumerate(rows[:800]):
    base = i * 3
    x, y = i * 300, 0
    variant = name[:2] + name[3:]
    for j, s in enumerate([name, variant, name + " 2"]):
        sites.append(
            [base + j, s, code, x + float(rng.normal(0, 8)), float(rng.normal(0, 8))]
        )
    if i < 600:
        labels.extend(
            [[base, base + 1, 1], [base, base + 2, 0], [base + 1, base + 2, 0]]
        )
    else:
        gold.add((base, base + 1))
p = run(dict(sites=sites, labels=labels))


def precision(ps):
    return sum(tuple(r["pair"]) in gold for r in ps[:100]) / 100


print(
    json.dumps(
        dict(
            simulated_test_clusters=len(gold),
            precision_at_100=precision(p),
            distance_precision=precision(sorted(p, key=lambda r: r["metres"])),
        )
    )
)
