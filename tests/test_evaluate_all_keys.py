import json

import pytest

from geostudy import config, evaluate

KEY_FILES = sorted(config.FACTS_DIR.glob("*.json"))


def load(path):
    key = json.loads(path.read_text(encoding="utf-8"))
    ref = json.loads((config.DATA_DIR / "reference" / path.name).read_text(encoding="utf-8"))
    return key, ref["points"]


def make_reply(points, label_texts):
    lines = ["\\begin{tikzpicture}"]
    lines += [f"\\coordinate ({n}) at ({x},{y});" for n, (x, y) in points.items()]
    lines += [f"\\node at (0,0) {{${t}$}};" for t in label_texts]
    lines.append("\\end{tikzpicture}")
    return "Here you go:\n" + "\n".join(lines)


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_reference_diagram_with_its_given_labels_is_clean(path):
    key, points = load(path)
    reply = make_reply(points, [label["text"] for label in key["labels"]])
    row = evaluate.evaluate_reply(key, reply)
    assert row["all_facts"], (path.stem, row)
    assert row["leaked"] == [], (path.stem, row)


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_showing_a_forbidden_value_is_caught(path):
    key, points = load(path)
    forbidden = key["must_not_show"][0]
    reply = make_reply(points, [label["text"] for label in key["labels"]] + [forbidden])
    row = evaluate.evaluate_reply(key, reply)
    assert forbidden in row["leaked"], (path.stem, forbidden, row)