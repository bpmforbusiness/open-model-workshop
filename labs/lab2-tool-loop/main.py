"""Lab 2 - give the model tools and run the loop yourself.

Run:
    python labs/lab2-tool-loop/main.py
    python labs/lab2-tool-loop/main.py "What is 17 * 23, and what time is it in UTC?"

No agent framework here on purpose. The point is that a tool-calling agent is a
`while` loop plus three message roles, and you can read all of it.

Three tools, deliberately boring: the arithmetic is exact (so you can tell
whether the model called the tool or guessed), and the clock is real.
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import operator
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from toolkit import build_client, load_settings, smoke_test  # noqa: E402
from toolkit.loop import run_agent  # noqa: E402

# --------------------------------------------------------------------------
# The tools themselves. Plain Python functions - nothing magic.
# --------------------------------------------------------------------------

_ALLOWED = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


def _eval(node: ast.AST) -> float:
    """Evaluate arithmetic only. No names, no calls, no attributes.

    A calculator tool that hands input to eval() is a remote code execution bug
    wearing a hat. Walk the AST and allow a whitelist instead.
    """
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED:
        return _ALLOWED[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _eval(node.operand)
        return value if isinstance(node.op, ast.UAdd) else -value
    raise ValueError("only arithmetic is allowed in this tool")


def calculator(expression: str) -> str:
    """Calculate an arithmetic expression exactly, e.g. '17 * 23'."""
    try:
        value = _eval(ast.parse(expression, mode="eval"))
    except Exception as exc:  # noqa: BLE001
        return f"ERROR: {exc}"
    return f"{expression} = {value}"


def word_count(text: str) -> str:
    """Count words, characters and lines in a piece of text."""
    return (
        f"{len(text.split())} words, {len(text)} characters, "
        f"{len(text.splitlines())} lines"
    )


def utc_now() -> str:
    """Return the current UTC date and time."""
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


# --------------------------------------------------------------------------
# The schemas. The model never sees the Python - these JSON schemas are all it
# gets, which is why the descriptions are the prompt engineering.
# --------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": (
                "Evaluate an arithmetic expression exactly. Use this for any "
                "sum, product, division or percentage instead of doing the "
                "arithmetic yourself."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Arithmetic only, e.g. '17 * 23' or '(2 + 3) / 4'",
                    }
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "word_count",
            "description": "Count the words, characters and lines in a text.",
            "parameters": {
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "utc_now",
            "description": (
                "Return the current UTC date and time. Use this whenever the "
                "user asks about today, now, or the current time - your "
                "training data does not know what today is."
            ),
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

HANDLERS = {
    "calculator": calculator,
    "word_count": word_count,
    "utc_now": utc_now,
}

SYSTEM = (
    "You are a precise assistant. Call a tool whenever one fits instead of "
    "guessing: arithmetic goes to `calculator`, current time to `utc_now`. "
    "After using a tool, answer in one or two sentences and quote the tool's "
    "result exactly."
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "question",
        nargs="*",
        default=["What is 17 * 23, and what time is it in UTC? Use your tools."],
    )
    args = parser.parse_args()
    question = " ".join(args.question) if args.question else (
        "What is 17 * 23, and what time is it in UTC? Use your tools."
    )

    settings = load_settings()
    client = build_client(settings)
    print("\n=== smoke test ===")
    if not smoke_test(client, settings):
        raise SystemExit(1)

    print("=== agent run ===")
    print(f"Q: {question}\n")
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": question},
    ]
    answer, used = run_agent(
        client, settings, messages, tools=TOOLS, handlers=HANDLERS, max_steps=5
    )
    print(f"\nA: {answer}\n")
    print(f"[summary] {used} tool call(s) made.")

    if used == 0:
        print(
            "  The model answered without calling a tool -- that is a capability "
            "signal, not a bug in the loop: smaller models often skip tools. "
            "Try a stronger model, or make the instruction blunter."
        )


if __name__ == "__main__":
    main()
