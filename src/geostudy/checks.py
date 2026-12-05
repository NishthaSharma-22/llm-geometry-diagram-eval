'''geometry checks'''

import math
from typing import NamedTuple

class Result(NamedTuple):
    passed: bool
    measured: float
    expected: float


def dist(p,q):
    '''distance between 2 points'''
    return math.hypot(p[0] - q[0], p[1]-q[1])

def angle_deg(a, b, c):
    '''angle at b between rays ab and bc'''
    v1 = (a[0] - b[0], a[1]-b[1])
    v2 = (c[0] - b[0], c[1] - b[1])
    n1= math.hypot(*v1)
    n2 = math.hypot(*v2)
    if n1 ==0 or n2==0:
        raise ValueError ("angle is undefined when two points coincide")
    cos = (v1[0] * v2[0] + v1[1] * v2[1])/ (n1*n2)
    cos = max(-1.0, min(1.0, cos))
    return math.degrees(math.acos(cos))

def check_angle(pts, at, between, degrees, tol):
    a, c = between
    measured = angle_deg(pts[a], pts[at], pts[c])
    return Result(abs(measured - degrees) <= tol, measured, degrees)

def check_length_ratio(pts, seg1, seg2, ratio, tol):
    '''len(seg1)/len(seg2) should be within rel tolerance'''
    measured = dist(pts[seg1[0]], pts[seg1[1]]) / dist(pts[seg2[0]], pts[seg2[1]])
    return Result(abs(measured/ratio -1) <= tol, measured, ratio)

def check_collinear(pts, a, b, c, tol):
    '''three pts lie on a straight line - measured sine of angle between rays'''
    ab = (pts[b][0] - pts[a][0], pts[b][1] - pts[a][1])
    ac = (pts[c][0] - pts[a][0], pts[c][1] - pts[a][1])
    n = math.hypot(*ab) * math.hypot(*ac)
    if n ==0:
        return Result(False, float("nan"), 0.0)
    cross = abs(ab[0] * ac[1] - ab[1] * ac[0])
    measured = cross/n
    return Result(measured <= tol, measured, 0.0)

def check_between(pts, a, b, c, tol):
    '''b lies on segment from a to c - collinear and is in the middle'''
    col = check_collinear(pts, a, b, c, tol)
    ba = (pts[a][0] - pts[b][0], pts[a][1] - pts[b][1])
    bc = (pts[c][0] - pts[b][0], pts[c][1] - pts[b][1])
    opposite = (ba[0] * bc[0] + ba[1] * bc[1]) <0
    return Result(col.passed and opposite, col.measured, 0.0)

def check_points_at(pts, expected, tol_units):
    '''pts are at given coordinates i.e. uniform scale'''
    names = list(expected)
    n0, n1 = names[0], names[1]
    scale = dist(pts[n0], pts[n1]) / dist(expected[n0], expected[n1])
    if scale == 0:
        return Result(False, float("nan"), 0.0)
    off = (pts[n0][0] - scale * expected[n0][0], pts[n0][1] - scale * expected[n0][1])
    worst = 0.0
    for n in names:
        target = (scale * expected[n][0] + off[0], scale * expected[n][1] + off[1])
        worst = max(worst, dist(pts[n], target)/scale)

    return Result(worst <= tol_units, worst, 0.0)

def _direction_deg(p, q):
    '''direction of line from p to q - angle btw 0-180'''
    return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180

def _line_gap(d1, d2):
    '''smallest angle 0-90 btw 2 line directions'''
    d = abs(d1-d2) % 180
    return min(d, 180-d)

def check_parallel(pts, line1, line2, tol_deg):
    gap = _line_gap(_direction_deg(pts[line1[0]], pts[line1[1]]),
                    _direction_deg(pts[line2[0]], pts[line2[1]]))
    return Result(gap <= tol_deg, gap, 0.0)

def check_perpendicular(pts, line1, line2, tol_deg):
    gap = _line_gap(_direction_deg(pts[line1[0]], pts[line1[1]]),
                    _direction_deg(pts[line2[0]], pts[line2[1]]))
    return Result(abs(gap-90) <= tol_deg, gap, 90.0)

def check_vertical(pts, line, tol_deg):
    gap = _line_gap(_direction_deg(pts[line[0]], pts[line[1]]), 90)
    return Result(gap <= tol_deg, gap, 0.0)


def check_horizontal(pts, line, tol_deg):
    gap = _line_gap(_direction_deg(pts[line[0]], pts[line[1]]), 0)
    return Result(gap <= tol_deg, gap, 0.0)

def check_line_angle(pts, line, degrees, tol_deg):
    '''acute angle btw line and horizontal'''
    measured = _line_gap(_direction_deg(pts[line[0]], pts[line[1]]), 0)
    return Result(abs(measured - degrees) <= tol_deg, measured, degrees)

def check_equal_angle(pts, angle1, angle2, tol_deg):
    '''two anlges are equal'''
    a1 = angle_deg(pts[angle1[1]], pts[angle1[0]], pts[angle1[2]])
    a2 = angle_deg(pts[angle2[1]], pts[angle2[0]], pts[angle2[2]])
    return Result(abs(a1 - a2) <= tol_deg, a1, a2)

def check_on_circle(pts, center, names, tol):
    '''every named point is same dist from the center'''
    ds = [dist(pts[center], pts[n]) for n in names]
    mean = sum(ds) / len(ds)
    worst = max(abs(d / mean - 1) for d in ds)
    return Result(worst <= tol, worst, 0.0)

def check_concyclic(pts, names, tol):
    '''four or more pts lie on one circle'''
    (x1, y1), (x2, y2), (x3, y3) = [pts[n] for n in names[:3]]
    d = 2 * (x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    if abs(d) < 1e-12:
        return Result(False, float("nan"), 0.0)
    ux = ((x1**2 + y1**2) * (y2 - y3) + (x2**2 + y2**2) * (y3 - y1) + (x3**2 + y3**2) * (y1 - y2)) / d
    uy = ((x1**2 + y1**2) * (x3 - x2) + (x2**2 + y2**2) * (x1 - x3) + (x3**2 + y3**2) * (x2 - x1)) / d
    r = math.hypot(x1 - ux, y1 - uy)
    worst = max(abs(math.hypot(pts[n][0] - ux, pts[n][1] - uy) / r - 1) for n in names)
    return Result(worst <= tol, worst, 0.0)

def run_fact(pts, fact, tol):
    '''run one fact dict from /facts'''
    t = fact["type"]
    if t == "angle":
        return check_angle(pts, fact["at"], fact["between"], fact["degrees"], tol["angle_deg"])
    if t == "length_ratio":
        return check_length_ratio(pts, fact["seg1"], fact["seg2"], fact["ratio"], tol["length_ratio"])
    if t == "collinear":
        a, b, c = fact["points"]
        return check_collinear(pts, a, b, c, tol["collinear"])
    if t == "between":
        a, b, c = fact["points"]
        return check_between(pts, a, b, c, tol["collinear"])  
    if t== "points_at":
        return check_points_at(pts, fact["coords"], tol["point_units"])
    if t == "parallel":
        return check_parallel(pts, fact["line1"], fact["line2"], tol["parallel_deg"])
    if t == "perpendicular":
        return check_perpendicular(pts, fact["line1"], fact["line2"], tol["parallel_deg"])
    if t == "vertical":
        return check_vertical(pts, fact["line"], tol["parallel_deg"])
    if t == "horizontal":
        return check_horizontal(pts, fact["line"], tol["parallel_deg"])
    if t == "line_angle":
        return check_line_angle(pts, fact["line"], fact["degrees"], tol["angle_deg"])
    if t == "equal_angle":
        return check_equal_angle(pts, fact["angle1"], fact["angle2"], tol["angle_deg"])
    if t == "on_circle":
        return check_on_circle(pts, fact["center"], fact["points"], tol["length_ratio"])
    if t == "concyclic":
        return check_concyclic(pts, fact["points"], tol["length_ratio"])
    raise ValueError(f"unknown fact type: {t}")