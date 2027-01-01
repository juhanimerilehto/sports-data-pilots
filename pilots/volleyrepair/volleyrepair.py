"""Rank plausible replacements in a volleyball rally log."""
import numpy as np

from collections import Counter


def run(d):
    vocab = sorted({v for r in d["train"] for v in r})
    if not vocab or set(vocab) & {"?", "START", "END"}:
        raise ValueError("Training vocabulary invalid")
    edges = Counter()
    totals = Counter()
    for seq in d["train"]:
        for a, b in zip(["START"] + seq, seq + ["END"]):
            edges[a, b] += 1
            totals[a] += 1

    def logp(a, b):
        return np.log((1 + edges[a, b]) / (totals[a] + len(vocab) + 1))

    x = ["START", *d["query"], "END"]
    out = []
    for j in range(1, len(x) - 1):
        a, b, c = x[j - 1 : j + 2]
        if "?" in x and b != "?":
            continue
        for v in vocab:
            if v == b:
                continue
            rules = d.get("allowed", {})
            if v not in rules.get(a, vocab) or c not in rules.get(v, vocab + ["END"]):
                continue
            gain = logp(a, v) + logp(v, c) - logp(a, b) - logp(b, c)
            if gain > 0 or b == "?":
                out.append(dict(index=j - 1, old=b, suggested=v, log_gain=gain))
    return sorted(out, key=lambda r: -r["log_gain"])


def demo():
    return dict(
        train=[["serve", "receive", "set", "attack"]] * 20
        + [["serve", "receive", "set", "attack", "dig", "set", "attack"]] * 12,
        query=["serve", "receive", "?", "attack"],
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
