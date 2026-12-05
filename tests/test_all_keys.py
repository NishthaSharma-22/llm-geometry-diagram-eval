import json

import pytest

from geostudy import checks, config

KEY_FILES = sorted(config.FACTS_DIR.glob("*.json"))

KNOWN_TYPES = {
    "angle", "length_ratio", "collinear", "between", "points_at",
    "parallel", "perpendicular", "vertical", "horizontal", "line_angle",
    "equal_angle", "on_circle", "concyclic",
}


def load_key(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_reference(path):
    ref = json.loads((config.DATA_DIR / "reference" / path.name).read_text(encoding="utf-8"))
    return {name: tuple(xy) for name, xy in ref["points"].items()}


def names_used(fact):
    '''single-letter strings anywhere in a fact are point names'''
    found = set()
    for value in fact.values():
        if isinstance(value, str) and len(value) == 1:
            found.add(value)
        elif isinstance(value, list):
            found.update(v for v in value if isinstance(v, str) and len(v) == 1)
        elif isinstance(value, dict):
            found.update(value)
    return found


def test_there_are_54_keys():
    assert len(KEY_FILES) == 54


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_key_is_well_formed(path):
    key = load_key(path)
    assert {"id", "points", "facts", "labels", "must_not_show"} <= set(key)
    assert key["id"] == path.stem
    assert key["facts"]
    assert key["must_not_show"]
    for fact in key["facts"]:
        assert fact["type"] in KNOWN_TYPES


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_every_point_in_a_fact_is_listed(path):
    key = load_key(path)
    for fact in key["facts"]:
        assert names_used(fact) <= set(key["points"]), (path.stem, fact)


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_reference_diagram_passes_its_own_key(path):
    key = load_key(path)
    pts = load_reference(path)
    assert set(key["points"]) == set(pts)
    for fact in key["facts"]:
        result = checks.run_fact(pts, fact, config.TOLERANCES)
        assert result.passed, (path.stem, fact, result)