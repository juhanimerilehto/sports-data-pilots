"""Reconstruct missing hourly bicycle counts with an abstention rule."""
import numpy as np

from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits


def run(d):
    t, c, x = [np.asarray(d[k], float) for k in ("train", "calibration", "query")]
    if (
        len(c) < 10
        or t.shape[1] != x.shape[1] + 1
        or c.shape[1] != t.shape[1]
        or x.shape[1] < 3
    ):
        raise ValueError("Check columns and provide at least ten calibration hours")
    with threadpool_limits(limits=1):
        model = HistGradientBoostingRegressor(
            max_iter=100, random_state=42, early_stopping=False, min_samples_leaf=10
        ).fit(t[:, :-1], t[:, -1])
        p = model.predict(c[:, :-1]).clip(min=0)
        score = np.abs(p - c[:, -1]) / np.sqrt(1 + p)
        q = np.sort(score)[int(np.ceil((len(c) + 1) * 0.9)) - 1]
        predicted = model.predict(x).clip(min=0)
    results = []
    for row, value in zip(x, predicted):
        half = q * np.sqrt(1 + value)
        lo, hi = max(0.0, value - half), value + half
        reason = None
        if np.isfinite(row[2:]).sum() < np.ceil(len(row[2:]) / 2):
            reason = "missing_reference"
        elif hi - lo > d.get("max_width", 100):
            reason = "wide_interval"
        results.append(
            dict(
                estimate=None if reason else float(value),
                lower=None if reason else lo,
                upper=None if reason else hi,
                reason=reason,
            )
        )
    return results


def demo():
    rng = np.random.default_rng(42)
    rows = [
        [i % 24, i // 24 % 7, i % 24 * 4, i % 24 * 3, int(rng.poisson(1 + i % 24 * 3))]
        for i in range(500)
    ]
    return dict(
        train=rows[:360],
        calibration=rows[360:],
        query=[[9, 1, 35, 28], [4, 2, None, None]],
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
