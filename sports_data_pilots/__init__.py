"""Access the twenty pilots through a small, local Python API."""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
import importlib.util
import json
from pathlib import Path
from types import ModuleType
from typing import Any

__version__ = "1.0.0"
__all__ = ["catalog", "describe", "demo", "run"]

_BASE = Path(__file__).resolve().parent
_ITEMS = tuple(json.loads((_BASE / "catalog.json").read_text(encoding="utf-8")))
_BY_ID = {s: item for item in _ITEMS for s in
          (item["key"], str(item["id"]), f'{item["id"]:02d}')}


def catalog() -> list[dict[str, Any]]:
    """Return all pilot records in numerical order, including their input schemas."""
    return deepcopy(list(_ITEMS))


def describe(pilot: int | str) -> dict[str, Any]:
    """Look up a pilot by number, zero-padded number or name (case insensitive)."""
    try:
        return deepcopy(_BY_ID[str(pilot).casefold().strip()])
    except KeyError:
        raise ValueError(f"Unknown pilot {pilot!r}. Use a name or number from 1 to 20.") from None


@lru_cache(maxsize=20)
def _load(key: str) -> ModuleType:
    # Wheels include the very same files under models. In a source checkout
    # read the originals, so editing a pilot never leaves a second stale copy.
    model = _BASE / "models" / (key + ".py")
    if not model.is_file():
        model = _BASE.parent / "pilots" / key / (key + ".py")
    if not model.is_file():
        raise FileNotFoundError(f"Missing implementation for {key}. Reinstall the collection.")
    spec = importlib.util.spec_from_file_location(f"{__name__}.models.{key}", model)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {key}")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def demo(pilot: int | str) -> dict[str, Any]:
    """Return a fresh synthetic example for a pilot."""
    return _load(describe(pilot)["key"]).demo()


def run(pilot: int | str, data: dict[str, Any] | None = None) -> Any:
    """Analyse a JSON-like input or run a fresh synthetic example when omitted."""
    model = _load(describe(pilot)["key"])
    if data is not None and not isinstance(data, dict):
        raise TypeError("Expected a JSON object")
    from threadpoolctl import threadpool_limits
    with threadpool_limits(limits=1):
        return model.run(model.demo() if data is None else data)
