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
    raise ValueError(f"unknown fact type: {t}")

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
