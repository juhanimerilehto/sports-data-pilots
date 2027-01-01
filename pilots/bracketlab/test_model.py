from bracketlab import run, demo
import json
from copy import deepcopy
import pytest


def test_domain_behaviour():
    d = demo()
    out = run(d)
    assert all(p["matches"] == 30 for p in out.values())
    assert run(dict(d, strengths=[0] * 12))["adaptive"]["close_fraction"] == 1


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
