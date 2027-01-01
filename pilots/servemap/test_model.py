from servemap import run, demo
import json
from copy import deepcopy
import pytest


def test_domain_behaviour():
    d = demo()
    out = run(d)
    assert out[0]["change"][0] > 0
    assert out[1]["n"] == 0 and abs(sum(out[1]["directions_456"]) - 1) < 1e-8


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
