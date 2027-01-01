"""Prioritize possible duplicate Finnish sports facilities for human review."""
import numpy as np

import re
from difflib import SequenceMatcher
from scipy.spatial import cKDTree
from sklearn.linear_model import LogisticRegression


def features(a, b):
    def clean(t):
        return " ".join(t.casefold().split())

    x, y = map(clean, [a[1], b[1]])
    nums = [set(re.findall(r"\d+", s)) for s in (x, y)]
    return [
        float(np.hypot(a[3] - b[3], a[4] - b[4])),
        SequenceMatcher(None, x, y).ratio(),
        int(a[2] == b[2]),
        int(bool(nums[0] and nums[1] and nums[0] != nums[1])),
    ]


def run(d):
    rows = d["sites"]
    index = {r[0]: r for r in rows}
    if len(index) != len(rows):
        raise ValueError("Site IDs must be unique")
    labels = d["labels"]
    train = [features(index[i], index[j]) for i, j, y in labels]
    m = LogisticRegression(class_weight="balanced").fit(
        train, [y for i, j, y in labels]
    )
    known = {frozenset([i, j]) for i, j, y in labels}
    tree = cKDTree([r[3:5] for r in rows])
    out = []
    for a, b in sorted(tree.query_pairs(d.get("radius", 100))):
        i, j = rows[a][0], rows[b][0]
        if frozenset([i, j]) in known:
            continue
        x = features(rows[a], rows[b])
        out.append(
            dict(
                pair=[i, j],
                score=m.predict_proba([x])[0, 1],
                metres=x[0],
                name_similarity=x[1],
                conflicting_numbers=bool(x[3]),
            )
        )
    return sorted(out, key=lambda a: -a["score"])


def demo():
    rows = []
    labels = []
    for i in range(12):
        j = i * 3
        rows.extend(
            [
                [j, "Ranta kenttä 1", "field", i * 500, 0],
                [j + 1, "Ranta kentta 1", "field", i * 500, 3],
                [j + 2, "Ranta kenttä 2", "field", i * 500, 20],
            ]
        )
        if i < 9:
            labels.extend([[j, j + 1, 1], [j, j + 2, 0], [j + 1, j + 2, 0]])
    return dict(sites=rows, labels=labels)


def main():
    """Run the standalone example or process a user-supplied JSON document."""
    import argparse
    import json
    from pathlib import Path
    from threadpoolctl import threadpool_limits

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", type=Path, nargs="?", help="Input JSON. Omit for a synthetic example."
    )
    parser.add_argument(
        "--example", action="store_true", help="Print a synthetic input document."
    )
    parser.add_argument("--output", type=Path, help="Write JSON to this file.")
    args = parser.parse_args()
    if args.example and args.input:
        parser.error("--example takes no input")
    if args.output and args.input and args.output.resolve() == args.input.resolve():
        parser.error("Use a separate output file")
    try:
        data = (
            json.loads(args.input.read_text(encoding="utf-8-sig"))
            if args.input
            else demo()
        )
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        with threadpool_limits(limits=1):
            output = data if args.example else run(data)
        text = json.dumps(
            output, indent=2, allow_nan=False, default=lambda v: v.tolist()
        )
        if args.output:
            args.output.write_text(text + "\n", encoding="utf-8")
        else:
            print(text)
    except (ValueError, TypeError, KeyError, IndexError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
