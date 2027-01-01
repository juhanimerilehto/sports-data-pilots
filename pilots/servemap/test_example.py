"""Exercise the exact example shown in the README."""
from pathlib import Path
import runpy


def test_custom_input():
    folder = Path(__file__).resolve().parent
    example = folder / "example.py"
    assert example.read_text(encoding="utf-8").strip() in (folder / "README.md").read_text(encoding="utf-8")
    result = runpy.run_path(str(example))["result"]
    assert result[0]["n"] == 10 and abs(sum(result[0]["directions_456"]) - 1) < 1e-8
