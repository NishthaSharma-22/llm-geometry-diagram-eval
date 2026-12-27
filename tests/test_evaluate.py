import json

from geostudy import config, evaluate

KEY = json.loads((config.FACTS_DIR / "G5.1.json").read_text(encoding="utf-8"))

GOOD = r"""Here is the diagram:
```latex
\begin{tikzpicture}
\coordinate (A) at (0,3);
\coordinate (B) at (0,0);
\coordinate (C) at (4,0);
\draw (A) -- (B) -- (C) -- cycle;
\node[left] at (0,1.5) {$6$};
\node[below] at (2,0) {$8$};
\end{tikzpicture}
```
"""


def test_good_reply_passes_everything():
    row = evaluate.evaluate_reply(KEY, GOOD)
    assert row["has_tikz"] and row["points_ok"] and row["all_facts"]
    assert row["facts_passed"] == row["facts_total"] == 2
    assert row["leaked"] == []
    assert row["rendered"] is None


def test_wrong_shape_fails_its_facts():
    bad = GOOD.replace("(0,3)", "(1,3)")
    row = evaluate.evaluate_reply(KEY, bad)
    assert row["points_ok"]
    assert not row["all_facts"]
    assert "angle" in row["failed_facts"]


def test_reply_without_tikz():
    row = evaluate.evaluate_reply(KEY, "Sorry, I can't draw diagrams.")
    assert not row["has_tikz"]
    assert not row["all_facts"]


def test_missing_point_is_a_parse_failure_not_a_crash():
    row = evaluate.evaluate_reply(KEY, GOOD.replace("\\coordinate (C) at (4,0);", ""))
    assert row["has_tikz"]
    assert not row["points_ok"]
    assert not row["all_facts"]


def test_coinciding_points_do_not_crash():
    row = evaluate.evaluate_reply(KEY, GOOD.replace("(0,3)", "(0,0)"))
    assert not row["all_facts"]


def test_answer_leak_is_flagged():
    leaky = GOOD.replace("\\end{tikzpicture}", "\\node at (2,2) {$AC = 10$};\n\\end{tikzpicture}")
    row = evaluate.evaluate_reply(KEY, leaky)
    assert row["leaked"] == ["10"]
    assert row["all_facts"]

def test_feedback_says_what_is_wrong():
    row = evaluate.evaluate_reply(KEY, GOOD.replace("(0,3)", "(1,3)"))
    assert any("angle ABC should be 90 degrees" in f for f in row["feedback"])
    assert evaluate.evaluate_reply(KEY, GOOD)["feedback"] == []
    assert "tikzpicture" in evaluate.evaluate_reply(KEY, "no diagram")["feedback"][0]
    missing = evaluate.evaluate_reply(KEY, GOOD.replace("\\coordinate (C) at (4,0);", ""))
    assert "C" in missing["feedback"][0]