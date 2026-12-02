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
    raise ValueError(f"unknown fact type: {t}")