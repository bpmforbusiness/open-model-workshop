"""Lab 1 - talk to an open model from Python.

Run:
    python labs/lab1-first-call/main.py
    python labs/lab1-first-call/main.py --prompt "Explain open weights in one sentence"

What this shows:
  * one SDK (the OpenAI one) reaches any OpenAI-compatible provider
  * the base_url + model name are the only things that change
  * a smoke test before you build anything on top
  * conversation state is yours to carry: the model has no memory of its own
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Labs run from the repo root, so make the toolkit importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from toolkit import build_client, load_settings, smoke_test  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--prompt",
        default="In one sentence: what is the difference between open-weights "
        "and open-source models?",
    )
    args = parser.parse_args()

    settings = load_settings()
    print("\n=== 1. smoke test ===")
    client = build_client(settings)
    if not smoke_test(client, settings):
        raise SystemExit(1)

    print("=== 2. one question, one answer ===")
    messages = [{"role": "user", "content": args.prompt}]
    response = client.chat.completions.create(
        model=settings.model,
        messages=messages,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
    )
    answer = (response.choices[0].message.content or "").strip()
    print(f"\nQ: {args.prompt}\n\nA: {answer}\n")
    if response.usage:
        print(
            f"[usage] {response.usage.prompt_tokens} in / "
            f"{response.usage.completion_tokens} out"
        )

    print("\n=== 3. the model has no memory - you carry the transcript ===")
    # Append both sides to the list. If you send only the follow-up, the model
    # starts from scratch -- that is the whole difference.
    messages.append({"role": "assistant", "content": answer})
    messages.append({"role": "user", "content": "Good. Now give one concrete example."})

    response = client.chat.completions.create(
        model=settings.model,
        messages=messages,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
    )
    follow_up = (response.choices[0].message.content or "").strip()
    print(f"\nFollow-up with history ({len(messages)} messages sent):\n{follow_up}")
    print(
        "\nTry it: comment out the two messages.append() lines above, re-run, and "
        "watch the follow-up lose the thread.\n"
    )


if __name__ == "__main__":
    main()
