from pulsewindow import run, demo
import json
from copy import deepcopy
import pytest


def test_domain_behaviour():
    d = demo()
    out = run(d)
    assert len(out) == 2 and all(r["expected_error_bpm"] >= 0 for r in out)
    assert run(dict(d, tolerance=-1))[0]["review"]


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
