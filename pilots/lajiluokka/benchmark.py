import json, sys, collections
from lajiluokka import run

rows = json.load(open(sys.argv[1], encoding="utf-8"))
train = [(s, k) for s, k, c in rows if s and c % 5]
test = [(s, str(k)) for s, k, c in rows if s and not c % 5]
pred = run(dict(train=train, query=[s for s, k in test]))
common = [str(k) for k, n in collections.Counter(k for s, k in train).most_common(3)]


def hit(n):
    return sum(
        y in [x["code"] for x in p["candidates"][:n]] for (_, y), p in zip(test, pred)
    ) / len(test)


print(
    json.dumps(
        dict(
            train=len(train),
            test=len(test),
            top1=hit(1),
            top3=hit(3),
            frequency_top3=sum(y in common for _, y in test) / len(test),
        )
    )
)
