'''turn one model reply into one row of results'''

from geostudy import checks, config, extract, feedback, leaks, render


def evaluate_reply(key, reply, *, render_dir=None, name="reply"):
    row = {
        "problem": key["id"],
        "has_tikz": False,
        "points_ok": False,
        "facts_total": len(key["facts"]),
        "facts_passed": 0,
        "all_facts": False,
        "failed_facts": [],
        "feedback": [],
        "leaked": [],
        "rendered": None,
    }

    tikz = extract.get_tikz(reply)
    if tikz is None:
        row["feedback"] = ["I could not find a tikzpicture environment in your reply"]
        return row
    row["has_tikz"] = True

    pts = extract.extract_pts(tikz)
    missing = [p for p in key["points"] if p not in pts]
    row["points_ok"] = not missing
    if missing:
        row["feedback"] = ["these points are not defined with \\coordinate (X) at (x,y) using plain numbers: "
                           + ", ".join(missing)]
    else:
        for fact in key["facts"]:
            try:
                result = checks.run_fact(pts, fact, config.TOLERANCES)
                passed = result.passed
            except (ValueError, ZeroDivisionError):    # degenerate diagram, e.g. two points on top of each other
                passed, result = False, None
            if passed:
                row["facts_passed"] += 1
            else:
                row["failed_facts"].append(fact["type"])
                if result:
                    row["feedback"].append(feedback.describe_failure(fact, result, key["must_not_show"]))
                else:
                    row["feedback"].append(feedback.describe_fact(fact, key["must_not_show"])
                                           + ", but two of its points coincide")
    row["all_facts"] = row["points_ok"] and row["facts_passed"] == row["facts_total"]

    row["leaked"] = leaks.find_leaks(tikz, key["must_not_show"])

    if render_dir is not None:
        try:
            row["rendered"] = render.render(tikz, render_dir, name).ok
        except FileNotFoundError:
            row["rendered"] = None
    return row