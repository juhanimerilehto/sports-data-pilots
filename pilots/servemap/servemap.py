"""Estimate score-dependent tennis serve direction distributions."""
import numpy as np

from collections import defaultdict


def run(d):
    parent = defaultdict(lambda: np.zeros(3))
    child = defaultdict(lambda: np.zeros(3))
    prior = np.ones(3)
    for player, side, score, direction in d["train"]:
        if str(direction) not in ("4", "5", "6"):
            raise ValueError("Direction must be 4, 5 or 6")
        j = int(direction) - 4
        prior[j] += 1
        parent[player, side][j] += 1
        child[player, side, score][j] += 1
    out = []
    for player, side, score in d["query"]:
        a = parent[player, side] + 10 * prior / prior.sum()
        base = a / a.sum()
        b = child[player, side, score]
        post = b + 30 * base
        p = post / post.sum()
        out.append(
            dict(
                n=int(b.sum()),
                directions_456=p.tolist(),
                reference=base.tolist(),
                change=(p - base).tolist(),
                posterior_sd=np.sqrt(p * (1 - p) / (post.sum() + 1)).tolist(),
            )
        )
    return out


def demo():
    return dict(
        train=[["A", "deuce", "0-0", 4]] * 12 + [["A", "deuce", "30-30", 6]] * 10,
        query=[["A", "deuce", "0-0"], ["B", "ad", "0-15"]],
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
