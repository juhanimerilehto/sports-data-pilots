"""Locate sustained repetitions in arm acceleration streams."""
import numpy as np

from sklearn.ensemble import ExtraTreesClassifier


def describe(a):
    s = np.asarray(a, float)
    if s.ndim != 2 or len(s) < 200 or s.shape[1] != 3:
        raise ValueError("Need at least four seconds of triaxial acceleration")
    w = np.lib.stride_tricks.sliding_window_view(s, 200, axis=0)[::50]
    spectrum = abs(np.fft.rfft(w, axis=2))[:, :, 1:25] ** 2
    return np.column_stack(
        [
            w.std(axis=2),
            np.ptp(w, axis=2),
            np.diff(w, axis=2).std(axis=2),
            spectrum.max(axis=2) / (1e-10 + spectrum.sum(axis=2)),
            spectrum.argmax(axis=2),
        ]
    )


def run(d):
    x, y = zip(*d["train"])
    if set(y) != {0, 1}:
        raise ValueError("Need active and inactive training windows")
    m = ExtraTreesClassifier(n_estimators=64, min_samples_leaf=4, random_state=13).fit(
        x, y
    )
    v = m.predict_proba(describe(d["signal"]))[:, 1]
    active = np.where(v >= d.get("threshold", 0.5))[0]
    blocks = []
    for i in active:
        if blocks and i - blocks[-1][-1] <= d.get("gap", 2) + 1:
            blocks[-1].append(i)
        else:
            blocks.append([i])
    return [
        dict(
            start_s=int(g[0] + 2),
            stop_s=int(g[-1] + 3),
            mean_vote=float(np.mean(v[g[0] : g[-1] + 1])),
        )
        for g in blocks
        if len(g) >= 4
    ]


def demo():
    s = np.random.default_rng(42).normal(0, 0.01, (3000, 3))
    for i in (400, 1650):
        s[i : i + 700, 0] += np.sin(np.arange(700) * 0.13)
    return dict(
        signal=s.tolist(),
        train=[[x.tolist(), int(x[0] > 0.4)] for x in describe(s)] * 4,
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
