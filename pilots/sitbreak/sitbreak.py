"""Locate sit-to-stand and stand-to-sit events in continuous waist IMU data."""
import numpy as np

from sklearn.ensemble import ExtraTreesClassifier


def windows(signal):
    s = np.asarray(signal, float)
    if s.ndim != 2 or s.shape[1] != 6 or len(s) < 100:
        raise ValueError("Need at least 100 six-channel samples")
    w = np.lib.stride_tricks.sliding_window_view(s, 100, axis=0)[::12]
    return np.concatenate(
        [
            w.std(axis=2),
            w.mean(axis=2),
            w[:, :, -25:].mean(axis=2) - w[:, :, :25].mean(axis=2),
            np.ptp(w, axis=2),
        ],
        axis=1,
    )


def run(d):
    x, y = zip(*d["train"])
    model = ExtraTreesClassifier(
        n_estimators=90, min_samples_leaf=2, class_weight="balanced", random_state=7
    ).fit(x, y)
    p = model.predict_proba(windows(d["signal"]))
    events = []
    # Collapse runs first. Equal votes across a plateau must produce one center.
    labels = model.classes_[p.argmax(axis=1)].copy()
    labels[p.max(axis=1) < d.get("threshold", 0.4)] = 0
    bounds = np.r_[0, np.flatnonzero(np.diff(labels)) + 1, len(labels)]
    candidates = []
    for left, right in zip(bounds, bounds[1:]):
        if not labels[left]:
            continue
        scores = p[left:right].max(axis=1)
        peaks = np.flatnonzero(scores == scores.max())
        candidates.append(left + peaks[len(peaks) // 2])
    for i in sorted(candidates, key=lambda i: -p[i].max()):
        label = model.classes_[p[i].argmax()]
        t = (12 * i + 50) / 50
        if (
            label
            and p[i].max() >= d.get("threshold", 0.4)
            and all(abs(t - e["seconds"]) > 1.5 for e in events)
        ):
            events.append(dict(seconds=t, event=int(label), score=p[i].max()))
    return sorted(events, key=lambda e: e["seconds"])


def demo():
    signal = np.zeros((600, 6))
    signal[160:200, 4] = 2
    signal[380:420, 4] = -2
    train = [
        [v.tolist(), 8 if v[10] > 0.2 else 7 if v[10] < -0.2 else 0]
        for v in windows(signal)
    ]
    return dict(train=train * 3, signal=signal.tolist())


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
