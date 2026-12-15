"""A tool-calling agent loop in about a hundred lines, no framework.

What a framework hides is the only part worth understanding:

    1. send the conversation + the tool schemas
    2. if the model asks for a tool, run it yourself
    3. append the tool's result as a `tool` message
    4. send again -- repeat until the model answers in prose

That is the whole loop. Everything else in agent frameworks is ergonomics.
"""

from __future__ import annotations

import json
from typing import Any, Callable

from openai import OpenAI

from .config import Settings


def _short(text: str, limit: int = 160) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def run_agent(
    client: OpenAI,
    settings: Settings,
    messages: list[dict],
    tools: list[dict] | None = None,
    handlers: dict[str, Callable[..., Any]] | None = None,
    max_steps: int = 6,
    verbose: bool = True,
) -> tuple[str, int]:
    """Drive the loop to completion.

    Returns (final_text, tool_calls_made).
    """
    tools = tools or []
    handlers = handlers or {}
    tool_calls_made = 0
    # Remember what we already tried, so an unrecoverable tool error cannot
    # turn into an infinite retry loop.
    seen_calls: set[tuple[str, str]] = set()

    for step in range(1, max_steps + 1):
        kwargs: dict[str, Any] = {
            "model": settings.model,
            "messages": messages,
            "temperature": settings.temperature,
            "max_tokens": settings.max_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        response = client.chat.completions.create(**kwargs)
        message = response.choices[0].message

        if not message.tool_calls:
            text = (message.content or "").strip()
            if verbose:
                print(f"[step {step}] model answered in prose - done")
            return text, tool_calls_made

        # The model wants tools. Record the request so it can see its own
        # reasoning on the next turn.
        messages.append(
            {
                "role": "assistant",
                "content": message.content or "",
                "tool_calls": [
                    {
                        "id": call.id,
                        "type": "function",
                        "function": {
                            "name": call.function.name,
                            "arguments": call.function.arguments,
                        },
                    }
                    for call in message.tool_calls
                ],
            }
        )

        for call in message.tool_calls:
            name = call.function.name
            raw_args = call.function.arguments or "{}"

            handler = handlers.get(name)
            if handler is None:
                result = f"ERROR: no tool named {name!r} is available."
            else:
                try:
                    args = json.loads(raw_args)
                except json.JSONDecodeError as exc:
                    # Almost always max_tokens cutting the JSON off mid-string.
                    # Say so, because the model will otherwise retry forever.
                    args = None
                    result = (
                        "ERROR: the arguments were not valid JSON "
                        f"({exc.msg}). They were probably truncated by max_tokens - "
                        "send shorter arguments, or raise OPEN_MODEL_MAX_TOKENS."
                    )

                if args is None:
                    pass
                elif not isinstance(args, dict):
                    result = "ERROR: arguments must be a JSON object."
                else:
                    try:
                        result = handler(**args)
                    except Exception as exc:  # noqa: BLE001 - feed failures to the model
                        result = f"ERROR: {type(exc).__name__}: {exc}"

            signature = (name, raw_args.strip())
            if signature in seen_calls:
                if verbose:
                    print(f"[step {step}] repeated identical call to {name} - stopping")
                return (
                    "Stopped: the model repeated the same tool call "
                    f"({name}) with the same arguments, which had already failed. "
                    "Usually a tool error it cannot recover from - read the last "
                    "tool result, or raise OPEN_MODEL_MAX_TOKENS.",
                    tool_calls_made + 1,
                )
            seen_calls.add(signature)

            tool_calls_made += 1
            if verbose:
                print(f"[step {step}] tool {name}({_short(raw_args, 90)})")
                print(f"           -> {_short(result)}")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "name": name,
                    "content": str(result),
                }
            )

    return (
        f"Stopped after {max_steps} steps without a final answer. "
        "Raise max_steps, or tighten the instructions.",
        tool_calls_made,
    )
