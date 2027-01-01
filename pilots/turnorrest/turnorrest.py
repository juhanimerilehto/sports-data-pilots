"""Separate pool turns from other wrist-motion windows."""
import numpy as np

from sklearn.ensemble import ExtraTreesClassifier


def describe(stream):
    a = np.asarray(stream, float)
    if a.ndim != 2 or a.shape[1] != 6 or len(a) < 60:
        raise ValueError("Provide two seconds of six-channel samples")
    w = np.lib.stride_tricks.sliding_window_view(a, 60, axis=0)[::15]
    norms = np.linalg.norm(w.reshape(len(w), 2, 3, 60), axis=2)
    return np.column_stack(
        [
            w.std(axis=2),
            w.mean(axis=2),
            np.ptp(w, axis=2),
            norms.mean(axis=2),
            norms.max(axis=2),
            norms.std(axis=2),
        ]
    )


def run(d):
    x, y = zip(*d["train"])
    if 5 not in y:
        raise ValueError("Missing annotated turns")
    m = ExtraTreesClassifier(
        n_estimators=100, class_weight="balanced", random_state=5
    ).fit(x, y)
    v = m.predict_proba(describe(d["signal"]))
    scores = v[:, list(m.classes_).index(5)]
    centers = []
    for i, s in enumerate(scores):
        if s < d.get("threshold", 0.35):
            continue
        if centers and i - centers[-1][-1] <= 6:
            centers[-1].append(i)
        else:
            centers.append([i])
    return dict(
        turn_seconds=[1 + max(block, key=lambda i: scores[i]) / 2 for block in centers],
        turn_votes=scores.tolist(),
        labels=m.classes_[v.argmax(axis=1)].tolist(),
    )


def demo():
    s = np.random.default_rng(42).normal(size=(600, 6))
    s[180:240, 4] += 15
    return dict(
        train=[[v.tolist(), 5 if v[10] > 6 else 0] for v in describe(s)] * 4,
        signal=s.tolist(),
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
