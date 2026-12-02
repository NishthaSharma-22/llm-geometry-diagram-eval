import pytest
from geostudy import prompts

PROBLEM = "Right triangle ABC has a right angle at B. AB = 6 and BC = 8. Find AC."

def test_problem_text_is_inserted():
    out = prompts.build_prompt("plain", PROBLEM)
    assert PROBLEM in out
    assert "{PROBLEM}" not in out

def test_plain_and_library_prompts_differ():
    assert prompts.build_prompt("plain", PROBLEM) != prompts.build_prompt("library", PROBLEM)


def test_verify_starts_from_library_prompt():
    assert prompts.build_prompt("library_verify", PROBLEM) == prompts.build_prompt("library", PROBLEM)

def test_unknown_condition_raises():
    with pytest.raises(KeyError):
        prompts.build_prompt("nope", PROBLEM)

def test_tikz_braces_survive():
    assert "\\begin{tikzpicture}" in prompts.build_prompt("plain", PROBLEM)