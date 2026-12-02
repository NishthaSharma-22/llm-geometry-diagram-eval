'''pull named pts out of tikz code'''
import re

COORD_PATTERN = re.compile(
    r"\\coordinate\s*\((\w+)\)\s*at\s*\(\s*(-?\d*\.?\d+)\s*,\s*(-?\d*\.?\d+)\s*\)"
)

def extract_pts(tikz):
    '''return {name: (x,y)} for each coordinate line'''
    points = {}
    for name, x, y, in COORD_PATTERN.findall(tikz):
        points[name] = (float(x), float(y))
    return points

