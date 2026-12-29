"""Thin clients for the three model providers. Each takes a system prompt and a
user message and returns plain text. Keys come from environment variables."""

import json
import os
import urllib.request


class ProviderError(RuntimeError):
    pass


def _post(url: str, headers: dict, body: dict, timeout: int = 60) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raise ProviderError(f"{e.code}: {e.read().decode(errors='ignore')[:300]}") from e
    except urllib.error.URLError as e:
        raise ProviderError(f"Network error: {e.reason}") from e


def _key(name: str) -> str:
    key = os.environ.get(name)
    if not key:
        raise ProviderError(f"Set the {name} environment variable first.")
    return key


def claude(system: str, user: str, model: str = "claude-sonnet-5-5") -> str:
    data = _post(
        "https://api.anthropic.com/v1/messages",
        {"x-api-key": _key("ANTHROPIC_API_KEY"), "anthropic-version": "2023-06-01",
         "content-type": "application/json"},
        {"model": model, "max_tokens": 1500, "system": system,
         "messages": [{"role": "user", "content": user}]},
    )
    return "".join(b.get("text", "") for b in data.get("content", []))


def openai(system: str, user: str, model: str = "gpt-4o-mini") -> str:
    data = _post(
        "https://api.openai.com/v1/chat/completions",
        {"Authorization": f"Bearer {_key('OPENAI_API_KEY')}", "Content-Type": "application/json"},
        {"model": model, "messages": [{"role": "system", "content": system},
                                      {"role": "user", "content": user}]},
    )
    return data["choices"][0]["message"]["content"]


def gemini(system: str, user: str, model: str = "gemini-2.0-flash") -> str:
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
           f"?key={_key('GEMINI_API_KEY')}")
    data = _post(
        url, {"Content-Type": "application/json"},
        {"system_instruction": {"parts": [{"text": system}]},
         "contents": [{"role": "user", "parts": [{"text": user}]}]},
    )
    return data["candidates"][0]["content"]["parts"][0]["text"]


PROVIDERS = {"claude": claude, "openai": openai, "gemini": gemini}
