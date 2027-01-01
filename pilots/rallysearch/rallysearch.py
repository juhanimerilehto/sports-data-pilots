"""Find badminton rallies by ordered stroke patterns."""
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer


def tokens(row):
    return [
        str(tuple(row[i : i + n])) for n in (1, 2, 3) for i in range(len(row) - n + 1)
    ]


def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(prev[j] + 1, row[-1] + 1, prev[j - 1] + int(x != y)))
        prev = row
    return prev[-1]


class Index:
    def __init__(self, rallies):
        self.ids = list(rallies)
        self.rows = list(rallies.values())
        self.v = TfidfVectorizer(analyzer=tokens, lowercase=False)
        self.x = self.v.fit_transform(self.rows)

    def search(self, q, k=5):
        if not q or k < 1:
            raise ValueError("Provide strokes and positive k")
        cos = (self.x @ self.v.transform([q]).T).toarray().ravel()
        candidates = []
        for i in np.argsort(-cos, kind="stable")[: max(50, k)]:
            r = self.rows[i]
            score = 0.55 * cos[i] + 0.45 * (1 - distance(q, r) / max(len(q), len(r)))
            candidates.append(dict(id=self.ids[i], score=score))
        return sorted(candidates, key=lambda x: -x["score"])[:k]


def run(d):
    return Index(d["rallies"]).search(d["query"], d.get("k", 5))


def demo():
    return dict(
        rallies={
            "A": ["serve", "lift", "smash"],
            "B": ["serve", "drive"],
            "C": ["serve", "lift", "clear", "drop"],
        },
        query=["serve", "lift", "smash"],
        k=2,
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
