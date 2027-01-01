"""Run the collection and the twenty independent pilot test suites offline."""
from pathlib import Path
import os
import subprocess
import sys
import json

root = Path(__file__).resolve().parents[1]
env = dict(os.environ, PYTHONIOENCODING="utf8", PYTHONDONTWRITEBYTECODE="1",
           PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", OPENBLAS_NUM_THREADS="1",
           MKL_NUM_THREADS="1", OMP_NUM_THREADS="1")


def tests(folder, paths):
    print(folder.name, flush=True)
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *paths],
                   cwd=folder, env=env, check=True)


if __name__ == "__main__":
    tests(root, ["tests"])
    for item in json.loads((root / "sports_data_pilots/catalog.json").read_bytes()):
        tests(root / "pilots" / item["key"], ["test_model.py", "test_example.py"])
    print("All suites passed.")
