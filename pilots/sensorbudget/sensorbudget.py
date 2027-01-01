"""Select wearable placements under a sensor budget."""
import numpy as np

from itertools import combinations
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold


def evaluate(x, y, ids, tr, te):
    a = x[:, ids, :].reshape(len(y), -1)
    pred = (
        DecisionTreeClassifier(min_samples_leaf=3, random_state=8)
        .fit(a[tr], y[tr])
        .predict(a[te])
    )
    return f1_score(y[te], pred, average="macro")


def run(d):
    x, y, g = map(np.asarray, (d["x"], d["y"], d["group"]))
    if x.ndim != 3 or not 1 <= d["budget"] <= min(8, x.shape[1]) or x.shape[1] > 10:
        raise ValueError("Check sensor count and budget")
    folds = list(GroupKFold(min(4, len(set(g)))).split(x, y, g))
    results = []
    for k in range(1, d["budget"] + 1):
        for ids in combinations(range(x.shape[1]), k):
            scores = [evaluate(x, y, ids, tr, te) for tr, te in folds]
            results.append(
                dict(
                    sensors=list(ids), macro_f1=np.mean(scores), fold_sd=np.std(scores)
                )
            )
    return sorted(results, key=lambda x: -x["macro_f1"])


def demo():
    r = np.random.default_rng(42)
    y = np.arange(150) % 3
    x = r.normal(size=(150, 3, 2))
    x[:, 1, 0] = y
    return dict(
        x=x.tolist(), y=y.tolist(), group=(np.arange(150) // 30).tolist(), budget=2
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
