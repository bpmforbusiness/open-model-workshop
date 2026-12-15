"""Web search with graceful fallbacks.

A workshop tool should never dead-end at a network the venue does not allow.
Backends are tried in order and the first one that returns results wins:

    1. Tavily      -- best quality, needs TAVILY_API_KEY (free tier)
    2. ddgs        -- DuckDuckGo, no key, `pip install ddgs`
    3. Wikipedia   -- no key, never blocked, weaker but always available

Every backend is normalised to the same shape:
    [{"title": str, "url": str, "snippet": str}, ...]
"""

from __future__ import annotations

import os

import httpx

USER_AGENT = "open-model-workshop/1.0 (training; https://bpmforbusiness.com)"
TIMEOUT = 25.0


def _from_tavily(query: str, max_results: int) -> list[dict]:
    key = os.getenv("TAVILY_API_KEY", "").strip()
    if not key:
        return []
    response = httpx.post(
        "https://api.tavily.com/search",
        json={
            "api_key": key,
            "query": query,
            "max_results": max_results,
            "search_depth": "basic",
        },
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    return [
        {
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "snippet": item.get("content", ""),
        }
        for item in response.json().get("results", [])
    ]


def _from_ddgs(query: str, max_results: int) -> list[dict]:
    try:
        from ddgs import DDGS  # type: ignore
    except Exception:
        return []

    results: list[dict] = []
    for item in DDGS().text(query, max_results=max_results) or []:
        url = item.get("href", "") or item.get("url", "")
        # Some ddgs versions hand back relative redirect links that do not
        # resolve. Drop those rather than cite something unusable.
        if not url.startswith("http"):
            continue
        results.append(
            {
                "title": item.get("title", ""),
                "url": url,
                "snippet": item.get("body", ""),
            }
        )
    return results


def _from_wikipedia(query: str, max_results: int) -> list[dict]:
    """Wikipedia search, shortening the query if it is too specific to match.

    A long, precise query often returns nothing at all. Wikipedia's index
    rewards the first few keywords, so try the full query, then progressively
    shorter versions of it.
    """
    words = query.split()
    attempts = [query]
    if len(words) > 6:
        attempts.append(" ".join(words[:6]))
    if len(words) > 3:
        attempts.append(" ".join(words[:3]))

    for attempt in attempts:
        response = httpx.get(
            "https://en.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": attempt,
                "gsrlimit": max_results,
                "prop": "extracts",
                "exintro": 1,
                "explaintext": 1,
                "exlimit": max_results,
            },
            headers={"User-Agent": USER_AGENT},
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        pages = response.json().get("query", {}).get("pages", {})
        if not pages:
            continue
        out = []
        for page in pages.values():
            title = page.get("title", "")
            out.append(
                {
                    "title": title,
                    "url": "https://en.wikipedia.org/wiki/" + title.replace(" ", "_"),
                    "snippet": (page.get("extract", "") or "")[:600],
                }
            )
        return out
    return []


BACKENDS = (
    ("tavily", _from_tavily),
    ("ddgs", _from_ddgs),
    ("wikipedia", _from_wikipedia),
)


def search_web(query: str, max_results: int = 4) -> list[dict]:
    """Try each backend in order; return the first non-empty result set."""
    for name, fn in BACKENDS:
        try:
            results = fn(query, max_results)
        except Exception:  # noqa: BLE001 - a dead backend must not kill the lab
            continue
        if results:
            print(f"  [search] {len(results)} result(s) via {name}")
            return results[:max_results]
    print("  [search] every backend came back empty")
    return []


def search_as_text(query: str, max_results: int = 4) -> str:
    """Render results as text, which is what we hand to the model."""
    results = search_web(query, max_results=max_results)
    if not results:
        return "No results found."
    return "\n\n".join(
        f"[{i}] {item['title']}\n{item['url']}\n{item['snippet']}".strip()
        for i, item in enumerate(results, start=1)
    )
