"""Build an OpenAI-compatible client for any provider, and prove it works.

The trick the whole workshop rests on: almost every open-model host speaks the
OpenAI API, so you keep one SDK and only change `base_url`.
"""

from __future__ import annotations

import time

from openai import OpenAI

from .config import Settings


def build_client(settings: Settings) -> OpenAI:
    """One client object for any OpenAI-compatible endpoint."""
    headers: dict[str, str] = {}
    if settings.provider == "openrouter":
        # OpenRouter shows these on your account; optional but polite.
        headers = {
            "HTTP-Referer": "https://bpmforbusiness.com",
            "X-Title": "Open Model Workshop",
        }
    return OpenAI(
        api_key=settings.api_key,
        base_url=settings.base_url,
        default_headers=headers or None,
    )


def chat(client: OpenAI, settings: Settings, messages: list[dict]) -> str:
    """One completion, no tools. Returns the assistant's text."""
    response = client.chat.completions.create(
        model=settings.model,
        messages=messages,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
    )
    return (response.choices[0].message.content or "").strip()


def smoke_test(client: OpenAI, settings: Settings) -> bool:
    """Confirm model + provider + key + client can actually talk to each other.

    Do this before building anything on top. Every workshop failure we have
    seen in the wild was really a config failure: wrong model name, wrong
    base_url, expired key, or an empty balance.
    """
    print(f"  provider : {settings.provider}")
    print(f"  model    : {settings.model}")
    print(f"  base_url : {settings.base_url}")
    print("  asking : 'reply with the single word: ready' ...")

    started = time.time()
    try:
        response = client.chat.completions.create(
            model=settings.model,
            messages=[{"role": "user", "content": "Reply with the single word: ready"}],
            temperature=0,
            max_tokens=16,
        )
    except Exception as exc:  # noqa: BLE001 - show the real error to the student
        print(f"\n  FAILED: {type(exc).__name__}: {exc}")
        print(
            "\n  Usual causes:\n"
            "   - wrong OPEN_MODEL_NAME (check the exact id, not the display name)\n"
            "   - wrong base_url, or a key from a different provider\n"
            "   - free-tier rate limit or empty balance\n"
        )
        return False

    elapsed = time.time() - started
    answer = (response.choices[0].message.content or "").strip()
    usage = response.usage
    print(f"  answer   : {answer!r}  ({elapsed:.1f}s)")
    if usage:
        print(f"  tokens   : {usage.prompt_tokens} in / {usage.completion_tokens} out")
    print("  OK - the pipes are connected.\n")
    return True
