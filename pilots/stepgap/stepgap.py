"""Estimate daily step totals and peak-hour uncertainty across a missing block."""
import numpy as np

from sklearn.neighbors import NearestNeighbors


def run(d):
    bank, day = np.array(d["donors"], float), np.array(d["day"], float)
    known = np.isfinite(day)
    if (
        known.sum() < 2
        or not np.isfinite(bank).all()
        or (bank < 0).any()
        or (day[known] < 0).any()
    ):
        raise ValueError("Need complete non-negative donors and two observed bins")
    n = min(len(bank), d.get("neighbors", 30))
    model = NearestNeighbors(n_neighbors=n, algorithm="kd_tree").fit(
        np.log1p(bank[:, known])
    )
    ids = model.kneighbors(np.log1p(day[known])[None, :], return_distance=False)[0]
    paths = np.where(known, day, bank[ids])
    peaks = np.bincount(paths.argmax(axis=1), minlength=len(day)) / n
    return dict(
        total_quantiles=np.quantile(paths.sum(axis=1), [0.05, 0.5, 0.95]).tolist(),
        median_bins=np.median(paths, axis=0).tolist(),
        peak_probability=peaks.tolist(),
    )


def demo():
    r = np.random.default_rng(7)
    return dict(
        donors=r.poisson([10, 100, 800, 400, 60], size=(80, 5)).tolist(),
        day=[12, 120, None, None, 65],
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
