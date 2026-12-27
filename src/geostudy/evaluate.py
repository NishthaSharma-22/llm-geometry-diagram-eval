'''turn one model reply into one row of results'''

from geostudy import checks, config, extract, leaks, render


def evaluate_reply(key, reply, *, render_dir=None, name="reply"):
    row = {
        "problem": key["id"],
        "has_tikz": False,
        "points_ok": False,
        "facts_total": len(key["facts"]),
        "facts_passed": 0,
        "all_facts": False,
        "failed_facts": [],
        "leaked": [],
        "rendered": None,
    }

    tikz = extract.get_tikz(reply)
    if tikz is None:
        return row
    row["has_tikz"] = True

    pts = extract.extract_pts(tikz)
    row["points_ok"] = all(p in pts for p in key["points"])
    if row["points_ok"]:
        for fact in key["facts"]:
            try:
                passed = checks.run_fact(pts, fact, config.TOLERANCES).passed
            except (ValueError, ZeroDivisionError):    # degenerate diagram, e.g. two points on top of each other
                passed = False
            if passed:
                row["facts_passed"] += 1
            else:
                row["failed_facts"].append(fact["type"])
    row["all_facts"] = row["points_ok"] and row["facts_passed"] == row["facts_total"]

    row["leaked"] = leaks.find_leaks(tikz, key["must_not_show"])

    if render_dir is not None:
        try:
            row["rendered"] = render.render(tikz, render_dir, name).ok
        except FileNotFoundError:
            row["rendered"] = None
    return row