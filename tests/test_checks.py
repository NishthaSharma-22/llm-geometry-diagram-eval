import pytest
from geostudy import checks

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
 