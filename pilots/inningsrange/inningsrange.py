"""Estimate a T20 first-innings score distribution at six or ten overs."""
import numpy as np

from sklearn.ensemble import GradientBoostingRegressor


def run(d):
    t, x = np.asarray(d["train"], float), np.asarray(d["query"], float)
    if (
        (t[:, 3] < t[:, 1]).any()
        or not np.isin(x[:, 0], [6, 10]).all()
        or (x[:, 2] >= 10).any()
        or (x < 0).any()
    ):
        raise ValueError("Invalid live innings")
    values = []
    for q in [0.1, 0.5, 0.9]:
        model = GradientBoostingRegressor(
            loss="quantile", alpha=q, n_estimators=75, max_depth=2, random_state=7
        )
        model.fit(t[:, :3], t[:, 3] - t[:, 1])
        values.append(model.predict(x).clip(min=0) + x[:, 1])
    return [
        dict(zip(["q10", "q50", "q90"], row)) for row in np.sort(np.array(values).T)
    ]


def demo():
    r = np.random.default_rng(42)
    return dict(
        train=[
            [o, n, w, n + max(0, int(r.normal((20 - o) * 9 - 6 * w, 15)))]
            for o in [6, 10]
            for w in range(6)
            for n in range(30, 90, 3)
        ],
        query=[[6, 43, 2], [10, 75, 3]],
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
