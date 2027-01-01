import numpy as np, json
from volleyrepair import run

rng = np.random.default_rng(18)


def rally():
    s = ["serve", "receive"]
    for k in range(rng.integers(1, 5)):
        if k:
            s += ["dig"]
        if rng.random() < 0.88:
            s += ["set"]
        s += ["attack"]
        if rng.random() < 0.4:
            s += ["block"]
    return s


train = [rally() for _ in range(120)]
hits = []
freq = []
false = []
for _ in range(150):
    s = rally()
    j = int(rng.integers(1, len(s) - 1))
    out = run(dict(train=train, query=s[:j] + ["?"] + s[j + 1 :]))
    hits.append(out[0]["suggested"] == s[j])
    freq.append(s[j] == "set")
    false.append(bool(run(dict(train=train, query=s))))
print(
    json.dumps(
        dict(
            simulated_rallies=len(hits),
            top1=np.mean(hits),
            always_set=np.mean(freq),
            any_suggestion_on_intact=np.mean(false),
        )
    )
)
