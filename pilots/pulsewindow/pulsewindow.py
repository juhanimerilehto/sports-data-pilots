"""Flag wrist pulse windows with likely spectral estimation error."""
import numpy as np

from sklearn.ensemble import ExtraTreesRegressor


def describe(bvp, acc):
    b = np.asarray(bvp, float)
    a = np.asarray(acc, float)
    if b.shape != (512,) or a.shape != (256, 3):
        raise ValueError("Provide 8 s of 64 Hz BVP and 32 Hz XYZ acceleration")

    def power(x, n):
        return abs(np.fft.rfft((x - x.mean()) * np.hanning(len(x)), n=n)[12:49]) ** 2

    spectrum = power(b, 1024)
    movement = power(np.linalg.norm(a, axis=1), 512)
    i = int(spectrum.argmax())
    rate = (i + 12) * 60 / 16
    p = spectrum / (spectrum.sum() + 1e-12)
    q = movement / (movement.sum() + 1e-12)
    return rate, [
        float(np.linalg.norm(a.std(axis=0))),
        p[i],
        q[i],
        np.sum(np.sqrt(p * q)),
        np.std(b),
        abs(i - int(movement.argmax())),
        rate,
    ]


def run(d):
    x, y = zip(*d["train"])
    if min(y) < 0:
        raise ValueError("Expected absolute reference errors")
    m = ExtraTreesRegressor(n_estimators=60, min_samples_leaf=10, random_state=20).fit(
        x, y
    )
    return [
        dict(expected_error_bpm=e, review=bool(e > d.get("tolerance", 10)))
        for e in m.predict(d["query"])
    ]


def demo():
    r = np.random.default_rng(42)
    train = []
    for i in range(100):
        b = np.sin(np.arange(512) * 2 * np.pi * 1.5 / 64) + r.normal(0, i / 35, 512)
        a = r.normal(0, i / 8, (256, 3))
        bpm, v = describe(b, a)
        train.append([v, abs(bpm - 90)])
    return dict(train=train, query=[train[0][0], train[-1][0]])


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
