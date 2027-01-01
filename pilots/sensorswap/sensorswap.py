"""Audit wrist, chest and ankle channel order."""
import numpy as np

from itertools import permutations
from sklearn.ensemble import RandomForestClassifier


def descriptors(w):
    a = np.asarray(w, float)
    if a.ndim != 3 or a.shape[0] != 3 or a.shape[2] != 3 or a.shape[1] < 4:
        raise ValueError("Expected three triaxial streams")
    norm = np.linalg.norm(a, axis=2)
    return np.column_stack(
        [
            a.mean(axis=1),
            a.std(axis=1),
            norm.std(axis=1),
            np.std(np.diff(norm), axis=1),
            np.ptp(norm, axis=1),
        ]
    )


def run(d):
    m = RandomForestClassifier(n_estimators=60, random_state=14, min_samples_leaf=2)
    m.fit(
        np.vstack([descriptors(w) for w in d["train"]]),
        np.tile([0, 1, 2], len(d["train"])),
    )
    p = m.predict_proba(np.vstack([descriptors(w) for w in d["query"]])).reshape(
        -1, 3, 3
    )
    result = []
    for row in p:
        ranks = sorted(
            [
                (sum(np.log(row[i, j] + 1e-8) for i, j in enumerate(ids)), ids)
                for ids in permutations(range(3))
            ],
            reverse=True,
        )
        score, ids = ranks[0]
        result.append(
            dict(
                order=[["wrist", "chest", "ankle"][j] for j in ids],
                margin=score - ranks[1][0],
                swapped=ids != (0, 1, 2),
            )
        )
    return result


def demo():
    r = np.random.default_rng(42)
    x = r.normal(size=(30, 3, 40, 3)) + np.eye(3)[None, :, None, :] * 8
    return dict(train=x[:28].tolist(), query=[x[28].tolist(), x[29, ::-1].tolist()])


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
