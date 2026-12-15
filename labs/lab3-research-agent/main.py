"""Lab 3 - a research agent: search the web, then write a cited report.

Run:
    python labs/lab3-research-agent/main.py
    python labs/lab3-research-agent/main.py "open-weight model licences in 2026"

The report is written to `labs/lab3-research-agent/output/`.

Why this lab exists: a model cannot know anything after its training cutoff,
so "what is the state of X today" is a question only a tool can answer. Watch
the loop from lab 2 do real work.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from toolkit import build_client, load_settings, smoke_test  # noqa: E402
from toolkit.loop import run_agent  # noqa: E402
from toolkit.search import search_as_text  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
MAX_SEARCHES = 3
_searches = {"count": 0}


def web_search(query: str, max_results: int = 4) -> str:
    """Search the web and return numbered results (title, url, snippet)."""
    if _searches["count"] >= MAX_SEARCHES:
        return (
            f"Search limit reached ({MAX_SEARCHES}). "
            "Write the report with what you already have, and say what is missing."
        )
    _searches["count"] += 1
    return search_as_text(query, max_results=max_results)


def save_report(filename: str, markdown: str) -> str:
    """Save the final Markdown report into the output folder."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    safe = re.sub(r"[^A-Za-z0-9._-]+", "-", filename).strip("-") or "report.md"
    if not safe.endswith((".md", ".markdown")):
        safe += ".md"
    path = OUTPUT_DIR / safe
    path.write_text(markdown, encoding="utf-8")
    return f"Saved {len(markdown)} characters to {path}"


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Search the web. Returns numbered results with title, url and "
                "snippet. Search at most three times; broad queries work better "
                "than many narrow ones."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "max_results": {"type": "integer", "minimum": 1, "maximum": 6},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "save_report",
            "description": "Save the finished Markdown report to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "File name, e.g. 'open-models-2026.md'",
                    },
                    "markdown": {
                        "type": "string",
                        "description": "The complete report in Markdown",
                    },
                },
                "required": ["filename", "markdown"],
            },
        },
    },
]

HANDLERS = {"web_search": web_search, "save_report": save_report}

SYSTEM = f"""You are a research assistant writing a short, accurate brief.
Today's date is {dt.date.today().isoformat()}.

Workflow:
1. Search the web (at most {MAX_SEARCHES} searches) with broad queries.
2. Write the report and save it with save_report.
3. Reply with 3-5 bullet points of what you found, plus the saved path.

Report rules:
- Title, then a two-sentence summary, then sections with headings.
- Keep the whole report under about 500 words so it fits in one tool call.
- Keep numbers with their units and years. Separate current facts from forecasts.
- End with a "Sources" section: one line per source as "[1] Title - URL".
- Use only what the search results actually say. If something is unknown or the
  results disagree, say so plainly. Never invent a number or a URL.
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "topic",
        nargs="*",
        default=["open-weight language models: who releases them and under what licences"],
    )
    args = parser.parse_args()
    topic = " ".join(args.topic) if args.topic else (
        "open-weight language models: who releases them and under what licences"
    )

    settings = load_settings()
    # A report is a large tool argument. The default token budget truncates the
    # JSON mid-string, which looks like a tool bug but is really a budget bug.
    settings.max_tokens = max(settings.max_tokens, 4000)
    client = build_client(settings)
    print("\n=== smoke test ===")
    if not smoke_test(client, settings):
        raise SystemExit(1)

    print(f"=== research: {topic} ===\n")
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Research this and write the report: {topic}"},
    ]
    answer, used = run_agent(
        client, settings, messages, tools=TOOLS, handlers=HANDLERS, max_steps=8
    )

    print(f"\n=== summary ===\n{answer}\n")
    print(f"[stats] {used} tool call(s), {_searches['count']} search(es), "
          f"{len(messages)} messages in the transcript")

    files = sorted(OUTPUT_DIR.glob("*.md")) if OUTPUT_DIR.exists() else []
    if files:
        latest = max(files, key=lambda p: p.stat().st_mtime)
        print(f"\n=== report: {latest} ===\n")
        print(latest.read_text(encoding="utf-8")[:2000])
    else:
        print(
            "\nNo report file was written. The model may have skipped save_report - "
            "lower temperature, sharpen the instruction, or try a stronger model."
        )


if __name__ == "__main__":
    main()
