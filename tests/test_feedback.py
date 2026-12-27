import json

import pytest

from geostudy import checks, config, feedback, leaks

KEY_FILES = sorted(config.FACTS_DIR.glob("*.json"))


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_describe_fact_examples():
    angle = {"type": "angle", "at": "B", "between": ["A", "C"], "degrees": 90}
    assert feedback.describe_fact(angle) == "angle ABC should be 90 degrees"
    ratio = {"type": "length_ratio", "seg1": ["A", "B"], "seg2": ["B", "C"], "ratio": 0.75}
    assert feedback.describe_fact(ratio) == "length AB divided by length BC should be 0.75"


def test_describe_failure_says_what_the_diagram_has():
    angle = {"type": "angle", "at": "B", "between": ["A", "C"], "degrees": 90}
    result = checks.Result(False, 80.54, 90)
    assert "80.5 degrees" in feedback.describe_failure(angle, result)


def test_retry_prompt_lists_every_problem():
    text = feedback.retry_prompt(["first problem", "second problem"])
    assert "- first problem" in text and "- second problem" in text
    assert "tikzpicture" in text


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_every_fact_can_be_described(path):
    for fact in load(path)["facts"]:
        assert "requirement is not met" not in feedback.describe_fact(fact), (path.stem, fact)


def test_a_value_that_is_the_answer_is_left_out():
    angle = {"type": "angle", "at": "O", "between": ["B", "C"], "degrees": 65}
    shown = feedback.describe_fact(angle)
    hidden = feedback.describe_fact(angle, hide=["65"])
    assert "65" in shown
    assert "65" not in hidden and "angle BOC" in hidden


@pytest.mark.parametrize("path", KEY_FILES, ids=lambda p: p.stem)
def test_feedback_never_states_a_forbidden_answer(path):
    '''whatever the checker tells the model, it must not contain a value the diagram must not show'''
    key = load(path)
    for fact in key["facts"]:
        for text in (feedback.describe_fact(fact, key["must_not_show"]),
                     feedback.describe_failure(fact, checks.Result(False, 12.3, 45.6), key["must_not_show"])):
            for word in text.replace(",", " ").split():
                assert not leaks.is_leak(word, key["must_not_show"]), (path.stem, word, text)