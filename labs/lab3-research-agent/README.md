# Lab 3 — research agent

Search the web, then write a cited Markdown report to disk.

```bash
python labs/lab3-research-agent/main.py
python labs/lab3-research-agent/main.py "open-weight model licences in 2026"
```

Output lands in `labs/lab3-research-agent/output/`.

## Why we search

Ask a model "what is the current state of X" with no tool and you get either a
confident answer from its training data or an honest refusal. Neither is
research. The search tool is what makes the question answerable *today*.

## Two tools, one job each

| Tool | Job |
|---|---|
| `web_search` | Returns numbered results: title, url, snippet. Capped at 3 searches so the agent has to choose queries rather than flail. |
| `save_report` | Writes the finished Markdown to `output/`. Keeps the report out of the terminal where it cannot be read later. |

## Where the search results come from

`toolkit/search.py` tries backends in order and uses the first that answers:

1. **Tavily** — best quality, needs `TAVILY_API_KEY` (free tier).
2. **DuckDuckGo** (`ddgs` package) — no key. Some networks block it; some
   versions return redirect links that do not resolve, so unusable results are
   dropped rather than cited.
3. **Wikipedia** — no key, never blocked. Weaker, but it means the lab never
   dead-ends, which matters in a room you cannot debug.

This is the pattern worth copying: **a tool should degrade rather than fail.**

## What good output looks like

- A title and a two-sentence summary
- Sections with headings, numbers carrying their units and years
- A **Sources** section, one line per source with a real URL
- Uncertainties stated plainly instead of papered over

## What to check

- Does the Sources list contain URLs that actually appeared in the search
  results? (The prompt forbids invention; eyeball it anyway.)
- Does the report say something the model could *not* have known from training
  data — a 2026 release, a licence change, a price?
- If no file was written, the model skipped `save_report`. Lower the
  temperature, make the instruction blunter, or use a stronger model.

## Checkpoint

A `.md` file exists in `output/` with a Sources section listing real URLs, and
the terminal summary lists 3–5 findings.
