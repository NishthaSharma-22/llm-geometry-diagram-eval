import pytest

from geostudy import llm


class FakeResponse:
    def __init__(self, status=200, body=None):
        self.status_code = status
        self._body = body if body is not None else {}
        self.text = str(self._body)

    def json(self):
        return self._body


def make_post(response, seen):
    '''a stand-in for requests.post that records what it was given'''
    def post(url, headers=None, json=None, timeout=None):
        seen.update(url=url, headers=headers, json=json, timeout=timeout)
        return response
    return post


GOOD = FakeResponse(200, {
    "choices": [{"message": {"content": "hello tikz"}}],
    "usage": {"prompt_tokens": 12, "completion_tokens": 34},
})


def test_ask_returns_text_and_token_counts():
    reply = llm.ask("some/model", "draw a triangle", api_key="k", post=make_post(GOOD, {}))
    assert reply.text == "hello tikz"
    assert reply.prompt_tokens == 12
    assert reply.completion_tokens == 34


def test_ask_sends_model_prompt_and_key():
    seen = {}
    llm.ask("some/model", "draw a triangle", api_key="k", post=make_post(GOOD, seen))
    assert "openrouter.ai" in seen["url"]
    assert seen["headers"]["Authorization"] == "Bearer k"
    assert seen["json"]["model"] == "some/model"
    assert seen["json"]["messages"] == [{"role": "user", "content": "draw a triangle"}]
    assert seen["json"]["temperature"] == 0
    assert seen["json"]["max_tokens"] > 0


def test_ask_raises_on_http_error():
    bad = FakeResponse(429, {"error": {"message": "rate limited"}})
    with pytest.raises(llm.LLMError):
        llm.ask("m", "p", api_key="k", post=make_post(bad, {}))


def test_ask_raises_when_reply_is_empty():
    empty = FakeResponse(200, {"choices": [{"message": {"content": None}}]})
    with pytest.raises(llm.LLMError):
        llm.ask("m", "p", api_key="k", post=make_post(empty, {}))


def test_ask_raises_without_an_api_key():
    with pytest.raises(llm.LLMError):
        llm.ask("m", "p", api_key="", post=make_post(GOOD, {}))

def test_ask_sends_earlier_conversation_before_the_new_message():
    seen = {}
    history = [{"role": "user", "content": "first"}, {"role": "assistant", "content": "answer"}]
    llm.ask("m", "second", api_key="k", history=history, post=make_post(GOOD, seen))
    assert seen["json"]["messages"] == history + [{"role": "user", "content": "second"}]