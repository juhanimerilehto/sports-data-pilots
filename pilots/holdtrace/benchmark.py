import sys, json, csv, re, collections
from pathlib import Path
from holdtrace import run

groups = collections.defaultdict(list)
for path in sys.argv[1:]:
    f = Path(path)
    person, route = f.name.split("_")[:2]
    tracks = collections.defaultdict(list)
    for row in list(csv.reader(open(f, encoding="utf-8-sig")))[1:]:
        if not row:
            continue
        m = re.fullmatch(r"([rl][hf])\s*(\d+)", row[0].strip().lower())
        if m:
            tracks[m[1]].append((int(row[1]), m[2]))
    for limb, track in tracks.items():
        groups[route, limb].append((person.rstrip("ab"), [h for _, h in sorted(track)]))
hits = []
freq = []
for items in groups.values():
    for person, s in items:
        train = [t for k, t in items if k != person]
        if not train:
            continue
        mode = collections.Counter(h for t in train for h in t).most_common(1)[0][0]
        for i in range(1, len(s) - 1):
            p = run(dict(train=train, sequence=s[:i] + [None] + s[i + 1 :]))
            hits.append(p[0]["hold"] == s[i])
            freq.append(mode == s[i])
print(
    json.dumps(
        dict(
            masked=len(hits),
            top1=sum(hits) / len(hits),
            mode_accuracy=sum(freq) / len(freq),
        )
    )
)
