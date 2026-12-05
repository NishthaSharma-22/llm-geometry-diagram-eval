'''run one pasted model reply through the pipeline'''

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from geostudy import checks, config, extract, render

def main(pid, reply_file):
    reply = Path(reply_file).read_text(encoding="utf-8")
    tikz = extract.get_tikz(reply)
    if tikz is None:
        print("NO TIKZ FOUND in the reply")
        return

    key = json.loads((config.FACTS_DIR / f"{pid}.json").read_text())
    pts = extract.extract_pts(tikz)
    print("points found:", pts)

    missing = [p for p in key["points"] if p not in pts]
    if missing:
        print("PARSE FAILURE, missing points: ", missing)
    else:
        for fact in key["facts"]:
            r = checks.run_fact(pts, fact, config.TOLERANCES)
            print("PASS" if r.passed else "FAIL", fact["type"],
                  f"measured={r.measured:.3f} expected={r.expected}")

    texts = re.findall(r"\{([^{}]*)\}", tikz) + re.findall(r'"([^"]*)"', tikz)
    for bad in key["must_not_show"]:
        if any(bad in t for t in texts):
            print("POSSIBLE ANSWER LEAK:", repr(bad))

    try:
        result = render.render(tikz, config.OUTPUT_DIR / "pilot", f"{pid}_{Path(reply_file).stem}")
        print("render:", "OK -> " + str(result.svg_path) if result.ok else "FAILED\n" + result.log)
    except FileNotFoundError as e:
        print("render skipped, program not found:", e)


if __name__=="__main__":
    main(sys.argv[1], sys.argv[2])

            