"""Lab 5 - a small eval harness: grade an agent against a golden set.

Run:
    python labs/lab5-evals/run_eval.py
    python labs/lab5-evals/run_eval.py --limit 3
    python labs/lab5-evals/run_eval.py --id clock-is-a-tool

Why bother: "it looked fine when I tried it" is not a measurement. Six cases
with hard rules already catch the two failures that matter most - the model
skipping a tool it should have called, and the model inventing a confident
answer to a question it cannot know.

This lab reuses the tools from lab 2 - the same three, unmodified.
"""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from toolkit import build_client, load_settings, smoke_test  # noqa: E402
from toolkit.loop import run_agent  # noqa: E402


def _load_lab2_tools():
    """Import TOOLS/HANDLERS from lab 2 so the evals test the same tools."""
    path = REPO / "labs" / "lab2-tool-loop" / "main.py"
    spec = importlib.util.spec_from_file_location("lab2_main", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module.TOOLS, module.HANDLERS, module.SYSTEM


def grade(case: dict, answer: str, used_tools: set[str]) -> tuple[bool, str]:
    lowered = answer.lower()

    for needle in case.get("contains", []):
        if str(needle).lower() not in lowered:
            return False, f"missing {needle!r}"

    for needle in case.get("not_contains", []):
        if str(needle).lower() in lowered:
            return False, f"must not contain {needle!r}"

    wanted = case.get("uses_tool")
    if wanted and wanted not in used_tools:
        return False, f"never called {wanted}"

    return True, "ok"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0, help="run only the first N cases")
    parser.add_argument("--id", default="", help="run a single case by id")
    args = parser.parse_args()

    cases = yaml.safe_load(Path(__file__).with_name("prompts.yaml").read_text())["cases"]
    if args.id:
        cases = [c for c in cases if c["id"] == args.id]
    if args.limit:
        cases = cases[: args.limit]

    tools, handlers, system = _load_lab2_tools()
    settings = load_settings()
    client = build_client(settings)

    print("\n=== smoke test ===")
    if not smoke_test(client, settings):
        raise SystemExit(1)

    results = []
    for case in cases:
        called: set[str] = set()

        def record(name, fn):
            def wrapped(**kwargs):
                called.add(name)
                return fn(**kwargs)

            return wrapped

        tracked = {name: record(name, fn) for name, fn in handlers.items()}
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": case["prompt"]},
        ]
        answer, _ = run_agent(
            client, settings, messages, tools=tools, handlers=tracked,
            max_steps=4, verbose=False,
        )
        passed, reason = grade(case, answer, called)
        results.append((case["id"], passed, reason, answer))

    width = max(len(r[0]) for r in results) if results else 10
    print("\n=== results ===")
    for case_id, passed, reason, answer in results:
        mark = "PASS" if passed else "FAIL"
        print(f"  [{mark}] {case_id:<{width}}  {reason}")
        if not passed:
            print(f"         answer: {' '.join(answer.split())[:160]}")

    total = len(results)
    good = sum(1 for r in results if r[1])
    rate = (good / total * 100) if total else 0.0
    print(f"\n  {good}/{total} passed  ({rate:.0f}%)  model={settings.model}\n")

    if good < total:
        print("Next step: pick one failing case, change ONE thing (the tool "
              "description, the system prompt, or the model), re-run, and see "
              "whether that single change moved the number.\n")


if __name__ == "__main__":
    main()
