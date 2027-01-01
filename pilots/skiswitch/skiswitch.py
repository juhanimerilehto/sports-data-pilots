"""Flag uncertain skating gear cycles from pose tracks."""
import numpy as np

from sklearn.ensemble import ExtraTreesClassifier


def features(row):
    a = np.array(
        [
            row[side + joint + "_" + axis]
            for joint in ["Wrist", "Ankle"]
            for side in "LR"
            for axis in "xy"
        ],
        float,
    )
    if a.ndim != 2 or a.shape[1] < 4 or not np.isfinite(a).all():
        raise ValueError("Provide at least four finite frames per channel")
    scale = np.median(np.hypot(a[0] - a[4], a[1] - a[5]))
    a = (a - a.mean(axis=1, keepdims=True)) / max(scale, 1e-6)
    tracks = np.array(
        [np.interp(np.linspace(0, 1, 24), np.linspace(0, 1, len(v)), v) for v in a]
    )
    stats = []
    for i, j in [(0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (2, 6)]:
        stats.extend([np.std(a[i] - a[j]), np.std(a[i] + a[j])])
    return np.r_[tracks.ravel(), stats, a.std(axis=1)]


def run(d):
    rows = d["train"]
    if not rows or not d["query"]:
        raise ValueError("Empty cycle set")
    m = ExtraTreesClassifier(
        n_estimators=160, random_state=42, class_weight="balanced"
    ).fit([features(r) for r in rows], [r["Label"] for r in rows])
    return [
        dict(
            gear=m.classes_[p.argmax()],
            votes=float(p.max()),
            review=bool(p.max() < d.get("threshold", 0.6)),
        )
        for p in m.predict_proba([features(r) for r in d["query"]])
    ]


def demo():
    t = np.linspace(0, 6.28, 30)
    rows = []
    for g in [2, 3, 4]:
        for i in range(6):
            row = {
                side
                + j
                + "_"
                + axis: (
                    np.sin((g - 1) * t + i * 0.02 + (side == "R")) + (j == "Wrist") * 4
                ).tolist()
                for side in "LR"
                for j in ("Wrist", "Ankle")
                for axis in "xy"
            }
            rows.append(dict(row, Label="gear" + str(g)))
    return dict(train=rows, query=[rows[0], rows[7], rows[13]])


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
