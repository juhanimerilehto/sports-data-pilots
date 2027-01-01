"""Score fast team returns following a football turnover."""
import numpy as np

from sklearn.ensemble import RandomForestClassifier


def run(d):
    a = np.array(d["train"], float)
    if set(a[:, -1]) != {0.0, 1.0}:
        raise ValueError("Require both regain outcomes")
    model = RandomForestClassifier(
        n_estimators=80, min_samples_leaf=30, max_depth=8, random_state=9
    ).fit(a[:, :3], a[:, 3])
    return model.predict_proba(d["query"])[:, 1].tolist()


def demo():
    r = np.random.default_rng(9)
    a = r.uniform(0, 100, (500, 3))
    return dict(
        train=[[*v, int(r.random() < v[0] / 100)] for v in a],
        query=[[5, 40, 30], [95, 30, 20]],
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
