"""Rank city bike stations by expected morning net departures."""
import numpy as np

from sklearn.ensemble import GradientBoostingRegressor


def features(s, i, w):
    return [
        (i + w) % 7,
        s[i - 1],
        s[i - 7],
        s[i - 14],
        np.mean(s[i - 7 : i]),
        np.std(s[i - 14 : i]),
        np.mean(np.abs(s[i - 14 : i])),
    ]


def run(d):
    h = d["history"]
    w = d["start_weekday"]
    if not h or len(set(map(len, h.values()))) != 1 or min(map(len, h.values())) < 28:
        raise ValueError("Provide aligned histories of 28 or more days")
    n = len(next(iter(h.values())))
    x = []
    y = []
    for s in h.values():
        for i in range(14, n - 7):
            x.append(features(s, i, w))
            y.append(s[i])
    m = GradientBoostingRegressor(loss="huber", n_estimators=60, random_state=42).fit(
        x, y
    )
    result = []
    for station, s in h.items():
        values = m.predict([features(s, i, w) for i in range(n - 7, n + 1)])
        error = np.quantile(abs(values[:-1] - s[-7:]), 0.9)
        p = values[-1]
        result.append(dict(station=station, net=p, low=p - error, high=p + error))
    return sorted(result, key=lambda r: -abs(r["net"]))


def demo():
    return dict(
        history={
            str(i): [i * (2 if k % 7 < 5 else -1) for k in range(42)]
            for i in range(-4, 6)
        },
        start_weekday=0,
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
