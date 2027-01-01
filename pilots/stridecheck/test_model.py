from stridecheck import run, demo
import json
from copy import deepcopy
import pytest


def test_domain_behaviour():
    d = demo()
    out = run(d)
    assert len(out) == 2 and min(p["estimated_error"] for p in out) >= 0
    assert all(p["braking"] >= 0 for p in out)


def test_input_unchanged_and_repeatable():
    d = demo()
    original = deepcopy(d)
    a = run(d)
    assert d == original
    assert json.dumps(a, allow_nan=False, default=lambda x: x.tolist()) == json.dumps(
        run(deepcopy(original)), allow_nan=False, default=lambda x: x.tolist()
    )


def test_missing_fields():
    with pytest.raises((ValueError, KeyError, TypeError)):
        run({})
