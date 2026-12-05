import pytest
import json
from geostudy import checks, config

def test_angle_deg_right_angle():
    # for g5.1 - 90 deg at angle B
    assert checks.angle_deg((0,6), (0,0), (8,0)) == pytest.approx(90)


def test_angle_deg_straight_line():
    # 180 at b
    assert checks.angle_deg((-1,0), (0,0), (1,0)) == pytest.approx(180)

def test_dist():
    assert checks.dist((0,0), (3,4)) == 5

def test_check_angle_pass():
    pts = {"A": (0,6), "B": (0,0), "C": (8,0)}
    result = checks.check_angle(pts, "B", ["A", "C"], 90, 1.5)
    assert result.passed
    assert result.measured == pytest.approx(90)

def test_check_angle_fail():
    pts = {"A": (1,6), "B": (0,0), "C": (8,0)}
    result = checks.check_angle(pts, "B", ["A", "C"], 90, 1.5)
    assert not result.passed
    assert result.measured == pytest.approx(80.5, abs = 0.1)

def test_length_ratio_ignores_scales():
    small = {"A": (0,3), "B": (0,0), "C": (4,0)}
    big = {"A": (0,6), "B": (0,0), "C": (8,0)}
    for pts in (small, big):
        result = checks.check_length_ratio(pts, ["A", "B"], ["B", "C"], 0.75, 0.03)
        assert result.passed
        assert result.measured == pytest.approx(0.75)

def test_length_ratio_catches_wrong_proportions():
    pts = {"A": (0,4), "B": (0,0), "C": (4,0)}
    result = checks.check_length_ratio(pts, ["A", "B"], ["B", "C"], 0.75, 0.03)
    assert not result.passed
    assert result.measured == pytest.approx(1.0)

def test_run_fact_angle():
    pts = {"A": (0,6), "B": (0,0), "C": (8,0)}
    fact = {"type": "angle", "at": "B", "between": ["A", "C"], "degrees": 90}
    assert checks.run_fact(pts, fact, config.TOLERANCES).passed

def test_run_fact_unknown_type_raises():
    pts = {"A": (0,6), "B": (0,0), "C": (8,0)}
    with pytest.raises(ValueError):
        checks.run_fact(pts, {"type": "nope"}, config.TOLERANCES)

def test_g51_good_diagram_passes_every_fact():
    data = json.loads((config.FACTS_DIR / "G5.1.json").read_text())
    pts = {"A": (0,3), "B": (0,0), "C": (4,0)}
    results = [checks.run_fact(pts, f, config.TOLERANCES) for f in data["facts"]]
    assert all(r.passed for r in results)

def test_g51_bad_diagram_fails_a_fact():
    data = json.loads((config.FACTS_DIR / "G5.1.json").read_text())
    pts = {"A": (1,3), "B": (0,0), "C": (4,0)}
    results = [checks.run_fact(pts, f, config.TOLERANCES) for f in data["facts"]]
    assert not all(r.passed for r in results)

def test_collinear_pass_and_fail():
    on = {"A": (0,0), "B": (1,1), "C": (2,2)}
    off = {"A": (0,0), "B": (1,1.3), "C": (2,2)}
    assert checks.check_collinear(on, "A", "B", "C", 0.01).passed
    assert not checks.check_between(off, "A", "B", "C", 0.01).passed

def test_between_rejects_point_outside_segment():
    inside = {"A": (0,0), "B": (1,1), "C": (2,2)}
    outside = {"A": (0,0), "B": (3, 3), "C": (2,2)}
    assert checks.check_collinear(inside, "A", "B", "C", 0.01).passed
    assert not checks.check_between(outside, "A", "B", "C", 0.01).passed

def test_g11_good_diagram_passes_every_fact():
    data = json.loads((config.FACTS_DIR / "G1.1.json").read_text())
    pts = {"A": (-1, 0), "O": (0, 0), "C": (1, 0), "B": (0.4226, 0.9063)}
    results = [checks.run_fact(pts, f, config.TOLERANCES) for f in data["facts"]]
    assert all(r.passed for r in results)

def test_g11_bent_line_fails():
    data = json.loads((config.FACTS_DIR / "G1.1.json").read_text())
    pts = {"A": (-1, 0.3), "O": (0, 0), "C": (1, 0), "B": (0.4226, 0.9063)}
    results = [checks.run_fact(pts, f, config.TOLERANCES) for f in data["facts"]]
    assert not all(r.passed for r in results)

def test_every_fact_file_is_valid():
    known = {"angle", "length_ratio", "collinear", "between", "points_at"}
    for path in config.FACTS_DIR.glob("*.json"):
        data = json.loads(path.read_text())
        assert {"id", "points", "facts"} <= set(data), path.name
        assert data["id"] == path.stem, path.name
        for fact in data["facts"]:
            assert fact["type"] in known, (path.name, fact["type"])

def test_points_at_allows_scale_and_shift():
    exp = {"A": [1, 2], "B": [7, 2], "C": [4, 6]}
    moved = {n: (2 * x + 10, 2 * y - 5) for n, (x, y) in exp.items()}
    assert checks.check_points_at(moved, exp, 0.1).passed

def test_points_at_catches_a_misplaced_point():
    exp = {"A": [1, 2], "B": [7, 2], "C": [4, 6]}
    moved = {n: (2 * x + 10, 2 * y - 5) for n, (x, y) in exp.items()}
    moved["C"] = (moved["C"][0] + 3, moved["C"][1])
    assert not checks.check_points_at(moved, exp, 0.1).passed

def test_g91_good_diagram_passes():
    data = json.loads((config.FACTS_DIR / "G9.1.json").read_text())
    pts = {"A": (1, 2), "B": (7, 2), "C": (4, 6)}
    assert all(checks.run_fact(pts, f, config.TOLERANCES).passed for f in data["facts"])    