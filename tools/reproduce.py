"""Replay stored benchmarks against a user's local, authorised input directory."""
import argparse
from pathlib import Path
import math
import hashlib
import json
import subprocess
import sys
import os

ROOT = Path(__file__).resolve().parents[1]
PILOTS = json.loads((ROOT / "sports_data_pilots/catalog.json").read_bytes())


def same(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same(v, b[k]) for k, v in a.items())
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same(v, w) for v, w in zip(a, b))
    if type(a) in (int, float):
        return type(b) in (int, float) and math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-9)
    return type(a) is type(b) and a == b


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def replay(item, folder):
    name = item["key"]
    here = ROOT / "pilots" / name
    lines = (here / "inputs.sha256").read_text(encoding="utf-8").splitlines()
    hashes = {k: v for v, k in (s.split("  ", 1) for s in lines if s and not s.startswith("#"))}
    if sorted(hashes) != sorted(item["files"]):
        raise ValueError(f"{name} input list disagrees with inputs.sha256")
    paths = [(folder / s).resolve() for s in item["files"]]
    for path in paths:
        if path.parent != folder or path.name not in hashes or not path.is_file():
            raise FileNotFoundError(f"{name} needs {path.name}. See pilots/{name}/README.md")
        if digest(path) != hashes[path.name]:
            raise ValueError(f"SHA256 mismatch for {path.name}")
    result = subprocess.run([sys.executable, "benchmark.py", *paths], cwd=here,
                            env={**os.environ, "PYTHONIOENCODING": "utf8",
                                 "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1",
                                 "MKL_NUM_THREADS": "1"}, check=True, stdout=subprocess.PIPE)
    if not same(json.loads(result.stdout), json.loads((here / "results.json").read_bytes())):
        raise ValueError(f"{name} benchmark result differs from the reference")
    print(f'{item["id"]:02d} {name} passed ({len(paths)} source files)', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"),
                        help="Directory holding the files listed in inputs.sha256")
    parser.add_argument("--only", nargs="+", help="Pilot names or numbers, for example 18 19")
    args = parser.parse_args()
    choices = set()
    for key in args.only or []:
        found = [i["id"] for i in PILOTS
                 if key.lower() == i["key"] or key in (str(i["id"]), f'{i["id"]:02d}')]
        if len(found) != 1:
            parser.error(f"Unknown pilot {key!r}")
        choices.update(found)
    for i in PILOTS:
        if not choices or i["id"] in choices:
            try:
                replay(i, args.data.resolve())
            except (OSError, ValueError, subprocess.CalledProcessError) as e:
                parser.exit(1, str(e) + "\n")


if __name__ == "__main__":
    main()
