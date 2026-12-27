import json

from geostudy import config, llm, retry

BAD = "\\begin{tikzpicture}\n\\coordinate (A) at (1,3);\n\\coordinate (B) at (0,0);\n\\coordinate (C) at (4,0);\n\\end{tikzpicture}"
GOOD = BAD.replace("(1,3)", "(0,3)")


def put_library_reply(raw, text, model="gpt"):
    folder = raw / "library" / model
    folder.mkdir(parents=True)
    (folder / "G5.1.txt").write_text(text, encoding="utf-8")
    (folder / "G5.1.json").write_text(json.dumps({"prompt": "THE ORIGINAL PROMPT"}), encoding="utf-8")


def make_ask(calls, replies):
    def ask(model, prompt, **kwargs):
        calls.append({"model": model, "prompt": prompt, "history": list(kwargs.get("history") or [])})
        return llm.Reply(replies[min(len(calls) - 1, len(replies) - 1)], 5, 7)
    return ask


def read_meta(raw, model="gpt"):
    return json.loads((raw / "library_verify" / model / "G5.1.json").read_text(encoding="utf-8"))


def test_failing_diagram_is_sent_back_once_and_fixed(tmp_path):
    put_library_reply(tmp_path, BAD)
    calls = []
    status = retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=make_ask(calls, [GOOD]))
    assert status == "done"
    assert len(calls) == 1
    assert calls[0]["model"] == config.MODELS["gpt"]
    assert "angle ABC should be 90 degrees" in calls[0]["prompt"]
    assert calls[0]["history"][0]["content"] == "THE ORIGINAL PROMPT"
    assert calls[0]["history"][1]["content"] == BAD
    meta = read_meta(tmp_path)
    assert meta["retries"] == 1 and meta["clean_at_end"]
    assert meta["prompt_tokens"] == 5 and meta["completion_tokens"] == 7
    final = (tmp_path / "library_verify" / "gpt" / "G5.1.txt").read_text(encoding="utf-8")
    assert final == GOOD


def test_correct_diagram_costs_no_new_call(tmp_path):
    put_library_reply(tmp_path, GOOD)
    calls = []
    retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=make_ask(calls, [BAD]))
    assert calls == []
    meta = read_meta(tmp_path)
    assert meta["retries"] == 0 and meta["clean_at_end"]
    assert (tmp_path / "library_verify" / "gpt" / "G5.1.txt").read_text(encoding="utf-8") == GOOD


def test_gives_up_after_max_retries(tmp_path):
    put_library_reply(tmp_path, BAD)
    calls = []
    retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=make_ask(calls, [BAD]), max_retries=2)
    assert len(calls) == 2
    meta = read_meta(tmp_path)
    assert meta["retries"] == 2 and not meta["clean_at_end"]
    assert len(meta["attempts"]) == 3


def test_second_attempt_sees_the_whole_conversation(tmp_path):
    put_library_reply(tmp_path, BAD)
    calls = []
    retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=make_ask(calls, [BAD, GOOD]))
    assert len(calls) == 2
    assert len(calls[0]["history"]) == 2
    assert len(calls[1]["history"]) == 4


def test_already_done_is_skipped_and_missing_base_is_reported(tmp_path):
    put_library_reply(tmp_path, BAD)
    calls = []
    retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=make_ask(calls, [GOOD]))
    assert retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=make_ask(calls, [GOOD])) == "skipped"
    assert retry.retry_one("G5.1", "haiku", raw_dir=tmp_path, ask=make_ask(calls, [GOOD])) == "no_base"
    assert len(calls) == 1


def test_a_failed_call_saves_nothing(tmp_path):
    put_library_reply(tmp_path, BAD)

    def broken(model, prompt, **kwargs):
        raise llm.LLMError("boom")

    try:
        retry.retry_one("G5.1", "gpt", raw_dir=tmp_path, ask=broken)
    except llm.LLMError:
        pass
    assert not (tmp_path / "library_verify" / "gpt" / "G5.1.txt").exists()