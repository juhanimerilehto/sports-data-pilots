"""Rank missing climbing holds using route-specific movement sequences."""
import numpy as np

from collections import Counter


def run(d):
    seq = d["sequence"]
    if seq.count(None) != 1:
        raise ValueError("Mark one missing contact")
    j = seq.index(None)
    pairs = Counter()
    prior = Counter()
    for track in d["train"]:
        prior.update(track)
        extended = [None, *track, None]
        pairs.update(zip(extended, extended[1:]))
    if not prior:
        raise ValueError("Empty vocabulary")
    prev = seq[j - 1] if j else None
    nxt = seq[j + 1] if j + 1 < len(seq) else None
    scores = {
        h: (pairs[prev, h] + 0.5)
        * (pairs[h, nxt] + 0.5)
        / (prior[h] + 0.5 * (len(prior) + 1))
        for h in prior
    }
    return [
        dict(hold=k, score=scores[k] / sum(scores.values()))
        for k in sorted(scores, key=scores.get, reverse=True)
    ]


def demo():
    return dict(
        train=[[1, 3, 5, 7], [1, 3, 5, 8], [1, 2, 6, 7]], sequence=[1, None, 5, 8]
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
