from skiswitch import run
from sklearn.metrics import f1_score
import json, zipfile, sys

z = zipfile.ZipFile(sys.argv[1])


def read(prefix):
    data = json.load(
        z.open(next(n for n in z.namelist() if n.startswith("Split_") and prefix in n))
    )
    return [x for x in data.values() if x["Label"] in ("gear2", "gear3", "gear4")]


train, test = read("train_no"), read("test_only")
assert not {x["Skier_id"] for x in train} & {x["Skier_id"] for x in test}
pred = run(dict(train=train, query=test))
y = [x["Label"] for x in test]
print(
    json.dumps(
        dict(
            train=len(train),
            test=len(y),
            macro_f1=f1_score(y, [p["gear"] for p in pred], average="macro"),
            majority_macro_f1=f1_score(y, ["gear3"] * len(y), average="macro"),
            review_fraction=sum(p["review"] for p in pred) / len(y),
        )
    )
)
