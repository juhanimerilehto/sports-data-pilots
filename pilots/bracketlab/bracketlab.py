"""Compare tournament schedules under a fixed match budget."""
import numpy as np

from scipy.special import expit, ndtr


def run(d):
    truth = np.array(d["strengths"], float)
    n = len(truth)
    if n < 4 or n % 2 or d["budget"] < n // 2 or d["trials"] < 1:
        raise ValueError("Need even team count and at least one full round")
    rounds = int(d["budget"] // (n // 2))
    result = {}
    link = {"logistic": expit, "normal": ndtr}[d.get("link", "logistic")]
    for strategy in ["random", "seeded", "adaptive"]:
        records = []
        for trial in range(d["trials"]):
            r = np.random.default_rng(193 + trial)
            initial = truth + r.normal(0, d.get("noise", 1), n)
            rating = initial.copy()
            played = set()
            close = repeat = 0
            for _ in range(rounds):
                ranks = (
                    r.random(n)
                    if strategy == "random"
                    else initial
                    if strategy == "seeded"
                    else rating
                )
                ids = list(np.argsort(ranks))
                while ids:
                    a = ids.pop(0)
                    b = next(
                        (k for k in ids if tuple(sorted((a, k))) not in played), ids[0]
                    )
                    ids.remove(b)
                    pair = tuple(sorted((a, b)))
                    repeat += int(pair in played)
                    played.add(pair)
                    p = link(truth[a] - truth[b])
                    close += int(0.3 <= p <= 0.7)
                    delta = 0.7 * (int(r.random() < p) - expit(rating[a] - rating[b]))
                    rating[a] += delta
                    rating[b] -= delta
            records.append([close / (rounds * n / 2), repeat])
        result[strategy] = dict(
            matches=rounds * n // 2,
            games_per_team=rounds,
            close_fraction=np.mean(records, axis=0)[0],
            mean_rematches=np.mean(records, axis=0)[1],
            trial_sd=np.std(records, axis=0)[0],
        )
    return result


def demo():
    return dict(
        strengths=np.linspace(-2, 2, 12).tolist(), budget=32, trials=80, noise=1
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
