'''turn failed checks into plain sentences the model can act on'''

import math

from geostudy import leaks

HIDDEN = "should be consistent with the other information given in the problem"


def _value(number, hide):
    '''"should be 65 degrees" - unless 65 is a value the diagram must not reveal'''
    return None if leaks.is_leak(f"{number:g}", hide) else f"{number:g}"


def describe_fact(fact, hide=()):
    '''the requirement, in words. A target value is left out if it is the answer (it is in `hide`).'''
    t = fact["type"]
    if t == "angle":
        a, c = fact["between"]
        v = _value(fact["degrees"], hide)
        name = f"angle {a}{fact['at']}{c}"
        return f"{name} should be {v} degrees" if v else f"{name} {HIDDEN}"
    if t == "length_ratio":
        v = _value(fact["ratio"], hide)
        name = f"length {''.join(fact['seg1'])} divided by length {''.join(fact['seg2'])}"
        return f"{name} should be {v}" if v else f"{name} {HIDDEN}"
    if t == "collinear":
        return f"points {', '.join(fact['points'])} should lie on one straight line"
    if t == "between":
        a, b, c = fact["points"]
        return f"point {b} should lie on the segment between {a} and {c}"
    if t == "points_at":
        return "the points should be at the coordinates given in the problem (any uniform scale is fine)"
    if t == "parallel":
        return f"line {''.join(fact['line1'])} should be parallel to line {''.join(fact['line2'])}"
    if t == "perpendicular":
        return f"line {''.join(fact['line1'])} should be perpendicular to line {''.join(fact['line2'])}"
    if t == "vertical":
        return f"line {''.join(fact['line'])} should be vertical"
    if t == "horizontal":
        return f"line {''.join(fact['line'])} should be horizontal"
    if t == "line_angle":
        v = _value(fact["degrees"], hide)
        name = f"line {''.join(fact['line'])}"
        return f"{name} should make {v} degrees with the horizontal" if v else f"{name} {HIDDEN}"
    if t == "equal_angle":
        a1, a2 = fact["angle1"], fact["angle2"]
        return f"angle {a1[1]}{a1[0]}{a1[2]} should equal angle {a2[1]}{a2[0]}{a2[2]}"
    if t == "on_circle":
        return f"points {', '.join(fact['points'])} should all be the same distance from {fact['center']}"
    if t == "concyclic":
        return f"points {', '.join(fact['points'])} should all lie on one circle"
    return f"a '{t}' requirement is not met"


def describe_failure(fact, result, hide=()):
    '''requirement plus what the diagram actually has, where that is easy to say'''
    text = describe_fact(fact, hide)
    m = result.measured
    if m is None or (isinstance(m, float) and math.isnan(m)):
        return text
    t = fact["type"]
    if t in ("angle", "line_angle"):
        return f"{text}, but in your diagram it is {m:.1f} degrees"
    if t == "length_ratio":
        return f"{text}, but in your diagram it is {m:.2f}"
    if t == "equal_angle":
        return f"{text}, but in your diagram they are {m:.1f} and {result.expected:.1f} degrees"
    if t == "parallel":
        return f"{text}, but in your diagram they differ by {m:.1f} degrees"
    if t == "perpendicular":
        return f"{text}, but in your diagram they meet at {m:.1f} degrees"
    return text


def retry_prompt(problems):
    '''the follow-up message sent after a failed attempt'''
    lines = "\n".join(f"- {p}" for p in problems)
    return ("An automatic checker found these problems with your diagram:\n"
            f"{lines}\n\n"
            "Please fix them. Reply with the complete corrected tikzpicture only, "
            "following the same rules as before.")