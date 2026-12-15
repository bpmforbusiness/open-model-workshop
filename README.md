# Open Model Workshop

Hands-on training: call an open model from Python, give it tools, build a
research agent, and pair a coding agent with it.

Five labs, about two hours. No agent framework — the loop is written out in
~100 readable lines so you can see what a framework would be hiding.

---

## What you will build

| Lab | What you do | What it teaches |
|---|---|---|
| [1 — first call](labs/lab1-first-call/) | Smoke test, then a two-turn conversation | One SDK reaches any OpenAI-compatible provider; the transcript is yours to carry |
| [2 — tool loop](labs/lab2-tool-loop/) | A calculator, a clock, a word counter, and the loop that calls them | Tool calling is a `while` loop plus three message roles |
| [3 — research agent](labs/lab3-research-agent/) | Search the web, write a cited Markdown report | A model cannot know anything after its cutoff; tools fix that |
| [4 — coding agent](labs/lab4-coding-agent/) | Point a coding agent at an open model | The agent and the model are separate choices |
| [5 — evals](labs/lab5-evals/) | Six graded cases, pass rate printed | "It looked fine" is not a measurement |

## Before you start

- Python 3.10 or newer
- One API key from a provider below (free tiers exist for all of them)
- A terminal

## Setup

```bash
git clone https://github.com/bpmforbusiness/open-model-workshop.git
cd open-model-workshop

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.sample .env                # then add ONE key
```

Now edit `.env` and set your provider — that is the only decision:

```bash
OPEN_MODEL_PROVIDER=deepseek
DEEPSEEK_API_KEY=sk-...
```

Then confirm the pipes are connected:

```bash
python labs/lab1-first-call/main.py
```

If that prints `OK - the pipes are connected.` you are ready for lab 2.

## Providers

| `OPEN_MODEL_PROVIDER` | Endpoint | Key | Notes |
|---|---|---|---|
| `deepseek` | `api.deepseek.com/v1` | `DEEPSEEK_API_KEY` | Cheap, strong reasoning. Default here. |
| `openrouter` | `openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | One API for hundreds of models, including free ones. Filter for `:free` models. |
| `groq` | `api.groq.com/openai/v1` | `GROQ_API_KEY` | Fast hosted open models. |
| `ollama` | `localhost:11434/v1` | *(none)* | Local. `ollama pull qwen3:8b` first. |
| `custom` | set `OPEN_MODEL_BASE_URL` | `OPEN_MODEL_API_KEY` | vLLM, Together, your own box — anything OpenAI-compatible. |

Switching provider means changing `.env`, not changing code. If a lab fails
after a switch, it is almost always the model id or the key.

## The one idea worth carrying

Almost every open-model host speaks the **OpenAI Chat Completions API**. So you
keep one client and change `base_url`:

```python
client = OpenAI(api_key=KEY, base_url="https://api.deepseek.com/v1")
# same code, different provider
client = OpenAI(api_key=KEY, base_url="https://openrouter.ai/api/v1")
```

This is why "OpenAI-compatible" is the phrase you look for on a provider's
docs page. It is also the difference between a model you rent and a model you
can move.

## Repository layout

```
toolkit/          shared helpers the labs import
  config.py       provider profiles, env-driven settings
  client.py       build a client for any provider + smoke test
  loop.py         the agent loop (tools, tool messages, stop condition)
  search.py       web search: Tavily -> DuckDuckGo -> Wikipedia fallback
labs/
  lab1-first-call/
  lab2-tool-loop/
  lab3-research-agent/
  lab4-coding-agent/
  lab5-evals/
INSTRUCTOR.md     timings, checkpoints, the failures to expect
CREDITS.md        where this material came from
```

## Troubleshooting

| Symptom | Cause |
|---|---|
| `No API key for provider` | `.env` missing, or the key is in the wrong variable |
| `model not found` / 404 | wrong `OPEN_MODEL_NAME` — use the exact id from the provider |
| 401 | key belongs to a different provider than the `base_url` |
| 429 or empty answer on a free tier | rate limit; wait, or switch model |
| Tool never called (lab 2) | smaller models skip tools — sharpen the instruction or use a stronger model |
| Search returns nothing (lab 3) | all backends blocked; set `TAVILY_API_KEY` or rely on Wikipedia |

## Attribution

The workshop format and the open-models framing were inspired by a guest
lecture by **Sujee Maniyam** (see [CREDITS.md](CREDITS.md)). The code and
exercises here are original.
