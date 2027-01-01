"""Run with python -m pytest -q from the source directory."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import pytest
import sports_data_pilots as lab

ROOT = Path(__file__).resolve().parents[1]


def serialise(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, default=lambda obj: obj.tolist())


def test_index():
    items = lab.catalog()
    assert [v["id"] for v in items] == list(range(1, 21))
    assert len({v["key"] for v in items}) == 20
    assert {v["key"] for v in items} == {p.name for p in (ROOT / "pilots").iterdir() if (p / "pyproject.toml").is_file()}
    items[0]["key"] = "changed"
    assert lab.describe("01")["name"] == "CycleGap"
    assert lab.describe(1) == lab.describe("CycleGap")
    for bad in [0, 21, "../example", "", True, "1.0"]:
        with pytest.raises(ValueError):
            lab.describe(bad)


@pytest.mark.parametrize("record", lab.catalog(), ids=lambda item: item["key"])
def test_dispatch(record):
    k = record["key"]
    folder = ROOT / "pilots" / k
    spec = importlib.util.spec_from_file_location("original_" + k, folder / (k + ".py"))
    original = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(original)
    data = lab.demo(k)
    before = serialise(data)
    assert before == serialise(original.demo())
    actual = lab.run(record["id"], data)
    assert before == serialise(data)
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1):
        assert serialise(actual) == serialise(original.run(data))
    assert record["name"] in (folder / "README.md").read_text("utf-8")
    assert json.loads((folder / "results.json").read_bytes()) is not None


def test_cli(tmp_path):
    def cmd(*args):
        return subprocess.run([sys.executable, "-m", "sports_data_pilots", *args],
                              capture_output=True, cwd=ROOT, timeout=60)
    assert len(cmd("list", "--fi").stdout.splitlines()) == 20
    assert cmd("describe", "21").returncode == 2
    p = tmp_path / "input.json"
    assert cmd("example", "06", "--output", p).returncode == 0
    before = p.read_bytes()
    assert cmd("run", "06", p, "--output", p).returncode == 2
    assert p.read_bytes() == before
    assert json.loads(cmd("run", "BikeBalance", p).stdout)
    p.write_text("null", encoding="utf-8")
    assert cmd("run", "06", p).returncode == 2
