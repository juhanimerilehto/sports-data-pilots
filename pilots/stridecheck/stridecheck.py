"""Estimate reliability of stride-level braking force predictions."""
import numpy as np

from sklearn.model_selection import GroupKFold
from sklearn.ensemble import ExtraTreesRegressor


def model():
    return ExtraTreesRegressor(n_estimators=60, min_samples_leaf=3, random_state=11)


def run(d):
    g, x, y = map(np.asarray, zip(*d["train"]))
    if len(set(g)) < 3:
        raise ValueError("Three runners required")
    errors = np.zeros(len(y))
    for tr, te in GroupKFold(min(5, len(set(g)))).split(x, y, g):
        errors[te] = np.abs(y[te] - model().fit(x[tr], y[tr]).predict(x[te]))
    pred = model().fit(x, y).predict(d["query"])
    risk = model().fit(x, errors).predict(d["query"])
    return [
        dict(braking=p, estimated_error=e, review=bool(e > np.median(errors)))
        for p, e in zip(pred, risk)
    ]


def demo():
    r = np.random.default_rng(22)
    return dict(
        train=[
            [i % 5, [x, x * x], abs(x + r.normal(0, 0.1 + x * 0.1))]
            for i, x in enumerate(r.uniform(size=120))
        ],
        query=[[0.4, 0.16], [0.9, 0.81]],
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
