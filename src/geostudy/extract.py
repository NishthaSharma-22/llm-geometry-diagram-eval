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

def get_tikz(reply):
    '''to cut tikzpictuer out of a model reply'''
    m = re.search(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", reply, re.DOTALL)
    return m.group(0) if m else None
