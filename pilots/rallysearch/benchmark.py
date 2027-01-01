from rallysearch import Index
import zipfile, csv, io, sys, json, collections

z = zipfile.ZipFile(sys.argv[1])
rallies = collections.defaultdict(list)
for n in sorted(z.namelist()):
    if "/ShuttleSet/set/" not in n or not n.endswith(".csv"):
        continue
    for row in csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig")):
        if row.get("type"):
            rallies[n, row["rally"]].append(row["type"])
x = {str(i): row for i, row in enumerate(rallies.values()) if len(row) >= 7}
index = Index(x)
hits = []
for k, v in list(x.items())[::8]:
    mid = len(v) // 2
    hits.append(k in [r["id"] for r in index.search(v[:mid] + v[mid + 1 :])])
print(
    json.dumps(
        dict(indexed=len(x), queries=len(hits), recovery_at_5=sum(hits) / len(hits))
    )
)
