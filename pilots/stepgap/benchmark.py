from stepgap import run
import csv, lzma, sys, numpy as np, json


def rows(f):
    it = csv.reader(lzma.open(f, "rt"))
    next(it)
    yield from it


bank = []
test = []
seen = set()
for a, b in zip(rows(sys.argv[1]), rows(sys.argv[2])):
    if a[:3] != b[:3]:
        raise ValueError("Input days out of alignment")
    if a[0] in seen:
        continue
    # Continuous waking-day window from 09:00 to 18:59.
    x = a[543:1143]
    status = b[543:1143]
    if "NA" in x or any(v != "1" for v in status):
        continue
    seen.add(a[0])
    (test if int(a[0]) % 5 == 0 else bank).append(
        np.array(x, float).reshape(10, 60).sum(axis=1)
    )
    if len(seen) >= 1000:
        break
if not test:
    raise ValueError("No complete windows. Check the wear codes")
result = {}
for width in [1, 2, 4]:
    errors = []
    for i, truth in enumerate(test):
        a = i % (11 - width)
        gap = slice(a, a + width)
        x = truth.copy()
        x[gap] = np.nan
        p = run(dict(donors=bank, day=x))
        lo, mid, hi = p["total_quantiles"]
        errors.append(
            [
                abs(mid - truth.sum()),
                abs(np.median(np.array(bank)[:, gap].sum(axis=1)) - truth[gap].sum()),
                lo <= truth.sum() <= hi,
                abs(np.argmax(p["peak_probability"]) - truth.argmax()),
            ]
        )
    result[str(width)] = dict(
        zip(
            ["mae", "median_gap_mae", "interval_coverage", "peak_mae_hours"],
            np.mean(errors, axis=0),
        )
    )
print(json.dumps(dict(train=len(bank), test=len(test), hours=result)))
