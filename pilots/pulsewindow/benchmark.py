import sys, json, numpy as np, codecs, re, os
from pulsewindow import run, describe

# Read only literal numeric arrays from the UCI protocol-0 release. No pickle execution.
def signals(path):
    with open(path, "rb") as f:
        f.seek(max(0, os.fstat(f.fileno()).st_size - 100_000_000))
        raw = f.read()

    def read(key):
        start = raw.index(b"S'" + key + b"'\n")
        m = re.search(rb"I00\nS(['\"])([^\n]*)\1\n", raw[start:])
        if not m:
            raise ValueError("Unsupported array format")
        return np.frombuffer(codecs.escape_decode(m.group(2))[0], dtype="<f8")

    return read(b"wrist").reshape(-1, 3), read(b"BVP"), read(b"label")


train = []
test = []
for i, path in enumerate(sys.argv[1:]):
    a, b, labels = signals(path)
    for j in range(0, len(labels), 4):
        if 128 * j + 512 > len(b) or 64 * j + 256 > len(a):
            continue
        rate, x = describe(b[128 * j : 128 * j + 512], a[64 * j : 64 * j + 256])
        if np.isfinite(labels[j]) and 20 < labels[j] < 250:
            (train if i < 4 else test).append([x, abs(rate - labels[j])])
pred = run(dict(train=train, query=[v for v, y in test]))
errors = np.array([y for _, y in test])
keep = int(0.75 * len(test))
by_model = np.argsort([p["expected_error_bpm"] for p in pred])[:keep]
by_motion = np.argsort([v[0] for v, y in test])[:keep]
print(
    json.dumps(
        dict(
            train=len(train),
            test=len(test),
            all_mae=errors.mean(),
            retained75_mae=errors[by_model].mean(),
            motion75_mae=errors[by_motion].mean(),
        )
    )
)
