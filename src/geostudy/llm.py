'''openrouter client'''

from typing import NamedTuple
import requests
from geostudy import config

URL = "https://openrouter.ai/api/v1/chat/completions"

class LLMError(Exception):
    '''what goes wrong talking to the model'''

class Reply(NamedTuple):
    text: str
    prompt_tokens: int
    completion_tokens: int

def ask(model, prompt, *, history=None, api_key=None, max_tokens=8000, temperature=config.TEMPERATURE, post=requests.post):
    key = api_key if api_key is not None else config.OPENROUTER_API_KEY
    if not key:
        raise LLMError("no api key found)")
    headers = {"Authorization": f"Bearer {key}"}
    body = {
        "model": model,
        "messages": list(history or []) + [{"role": "user", "content": prompt}],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    response = post(URL, headers=headers, json=body, timeout=120)

    if response.status_code != 200:
        raise LLMError(f"http {response.status_code}: {response.text}")

    data = response.json()
    try:
        text= data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise LLMError(f"reply has no content: {data}")
    if not text:
        raise LLMError(f"reply has no data: {data}")

    usage = data.get("usage") or {}
    return Reply(text, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0))

