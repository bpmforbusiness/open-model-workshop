# Instructor notes

Two hours, five labs, one room. Everything here is written to be driven from
the front — run the labs live, let them break, then fix the failure in front of
the room. The failures are the curriculum.

## Run of show

| Min | Segment | What you do |
|---|---|---|
| 0–10 | Why open models | The openness spectrum: open weights → open source → fully open. Rent vs own. |
| 10–25 | Setup | Everyone clones, installs, sets `.env`. **Get a green smoke test before moving on.** |
| 25–40 | Lab 1 | One call, then the two-turn conversation. Show what happens with no history. |
| 40–60 | Lab 2 | The tool loop. Do not explain it in the abstract — watch the `[step n] tool ...` lines print. |
| 60–80 | Lab 3 | Research agent. Point at the Sources section of the report. |
| 80–95 | Lab 4 | Coding agent + open model. Agent and model are separate choices. |
| 95–115 | Lab 5 | Evals. Print the pass rate. Then change ONE thing and re-run. |
| 115–120 | Close | When to use local vs API; what to do next. |

## Checkpoints

Students are ready to move on when they can see:

1. **Lab 1** — `OK - the pipes are connected.` and the follow-up answer actually references the first answer.
2. **Lab 2** — at least one `[step n] tool ...` line printed. If zero tool calls, the loop never proved anything.
3. **Lab 3** — a `.md` file exists in `output/` with a Sources section listing real URLs.
4. **Lab 5** — a pass rate printed, and they can name the failing case.

## The failures, and what they actually mean

| Failure | Say this |
|---|---|
| `No API key for provider` | "This is a config error, not a model error. `.env` isn't loaded or the key is in the wrong variable." |
| 404 model not found | "The display name and the model id are different things. Copy the exact id." |
| 401 | "Your key is from a different provider than your base_url." |
| 429 / empty answer | "Free tiers are rate limited. That's the price of free — switch model." |
| 0 tool calls in lab 2 | "Smaller models skip tools. Sharpen the description or use a stronger model. This is a capability difference, and it's worth measuring." |
| Search returns nothing | "Every search backend is blocked on this network. Set TAVILY_API_KEY, or accept the Wikipedia fallback." |

## Design notes worth saying out loud

- **`base_url` is the whole lesson.** One client, many providers. If students
  remember nothing else, remember the `OpenAI(api_key=..., base_url=...)` line.
- **The loop is deliberately not a framework.** A framework would work, but
  reading `toolkit/loop.py` end to end teaches more than importing an agent.
  Say so, then let them go use a framework with their eyes open.
- **The system prompt is where the reliability lives.** The tools are dumb on
  purpose — the calculator is exact, so you can tell whether the model called
  it or guessed. That is a *test*, not a feature.
- **Lab 5 exists because "it looked fine" is not a number.** Six cases is not
  a benchmark; it's a habit.

## Discussion questions

1. When does running locally beat an API? (Answer: when the constraint is the
   *data*, not the model. Sensitive documents that cannot leave the network.)
2. Why does a model need a tool for "what time is it"? (Training cutoff; no
   clock.)
3. Where would you draw the line on what an agent may do without asking? (This
   is the same question as lab 5's false-premise case, wearing a different hat.)

## Extension exercises

1. **Lab 2** — add a tool that reads a text file, and a case that forces the
   model to use it before answering.
2. **Lab 3** — cap the report at 400 words and check it still cites sources.
3. **Lab 5** — add the three cases you think would catch the model being
   confidently wrong. Run them against two models and compare.
4. **Any lab** — switch `OPEN_MODEL_PROVIDER` to `ollama` and time the same
   task locally. Compare latency and answer quality against the API.
