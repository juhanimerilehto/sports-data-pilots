"""Suggest Finnish sports facility codes from names."""
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors


def run(d):
    names, types = zip(*d["train"])
    v = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
    x = v.fit_transform(names)
    nn = NearestNeighbors(n_neighbors=min(15, len(names)), metric="cosine").fit(x)
    dist, ix = nn.kneighbors(v.transform(d["query"]))
    results = []
    for ds, ids in zip(dist, ix):
        scores = {}
        for a, i in zip(ds, ids):
            if a >= 0.9999:
                continue
            key = str(types[i])
            scores[key] = scores.get(key, 0.0) + max(0, 1 - a) ** 2
        best = sorted(scores, key=scores.get, reverse=True)[:3]
        results.append(
            dict(
                candidates=[
                    dict(code=k, support=scores[k] / sum(scores.values())) for k in best
                ],
                example=names[ids[0]] if best else None,
                review=not best or ds[0] > 0.4,
            )
        )
    return results


def demo():
    return dict(
        train=[
            ["Keskustan uimahalli", "pool"],
            ["Rannan uimahalli", "pool"],
            ["Mäen jäähalli", "ice"],
            ["Itäinen pallokenttä", "field"],
        ],
        query=["Itäinen uimahalli", "zzzzzz"],
    )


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
