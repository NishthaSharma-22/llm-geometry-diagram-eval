import json

import pytest

from geostudy import config, generate, llm

PROBLEM = {"id": "G5.1", "text": "In right triangle ABC, angle B is 90 degrees, AB = 6 and BC = 8."}
MODEL_KEY = next(iter(config.MODELS))

def make_ask(calls):
    def ask(model, prompt, **kwargs):
        calls.append((model, prompt))
        return llm.Reply("REPLY", 10, 20)
    return ask


def test_generate_one_saves_reply_and_details(tmp_path):
    calls = []
    status = generate.generate_one(PROBLEM, "gpt", "plain", ask=make_ask(calls), out_dir=tmp_path)
    assert status == "done"

    folder = tmp_path / "plain" / "gpt"
    assert (folder / "G5.1.txt").read_text(encoding="utf-8") == "REPLY"
    meta = json.loads((folder / "G5.1.json").read_text(encoding="utf-8"))
    assert meta["model"] == config.MODELS["gpt"]
    assert meta["condition"] == "plain"
    assert meta["prompt_tokens"] == 10
    assert meta["completion_tokens"] == 20
    assert PROBLEM["text"] in meta["prompt"]


def test_generate_one_sends_the_real_model_id_and_the_problem(tmp_path):
    calls = []
    generate.generate_one(PROBLEM, MODEL_KEY, "library", ask=make_ask(calls), out_dir=tmp_path)
    assert len(calls) == 1
    assert calls[0][0] == config.MODELS[MODEL_KEY]
    assert PROBLEM["text"] in calls[0][1]

def test_generate_one_skips_what_is_already_saved(tmp_path):
    calls = []
    ask = make_ask(calls)
    generate.generate_one(PROBLEM, "gpt", "plain", ask=ask, out_dir=tmp_path)
    status = generate.generate_one(PROBLEM, "gpt", "plain", ask=ask, out_dir=tmp_path)
    assert status == "skipped"
    assert len(calls) == 1


def test_generate_one_failure_saves_nothing(tmp_path):
    def broken(model, prompt, **kwargs):
        raise llm.LLMError("boom")

    with pytest.raises(llm.LLMError):
        generate.generate_one(PROBLEM, "gpt", "plain", ask=broken, out_dir=tmp_path)
    assert not (tmp_path / "plain" / "gpt" / "G5.1.txt").exists()