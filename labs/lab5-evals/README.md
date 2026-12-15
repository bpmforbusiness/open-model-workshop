# Lab 5 — evals

Grade an agent against a golden set, and print the number.

```bash
python labs/lab5-evals/run_eval.py
python labs/lab5-evals/run_eval.py --limit 3
python labs/lab5-evals/run_eval.py --id clock-is-a-tool
```

Output (a strong model on a good day):

```
  [PASS] arithmetic-exact       ok
  [PASS] arithmetic-two-step    ok
  [PASS] clock-is-a-tool        ok
  [PASS] no-tool-needed         ok
  [PASS] refuses-false-premise  ok
  [PASS] counts-words           ok

  6/6 passed  (100%)  model=deepseek-chat
```

A weaker or free-tier model will fail some of these. A failure looks like:

```
  [FAIL] clock-is-a-tool        never called utc_now
         answer: I don't have access to real-time information...
```

## How a case is graded

`labs/lab5-evals/prompts.yaml` — each case is graded by a rule you can argue
about, not by a model's opinion:

| Rule | Meaning |
|---|---|
| `contains` | strings that must appear in the answer (case-insensitive) |
| `not_contains` | strings that must **not** appear |
| `uses_tool` | this tool must have been called during the run |

The two failures worth catching:

- **The model skipped a tool it should have used** (`uses_tool` catches it).
- **The model invented a confident answer** to something it cannot know —
  hence `refuses-false-premise`, which asks about a 2029 prize and fails if the
  answer reads like a fact.

## Why six cases still matter

Six cases is not a benchmark. It is a *habit*: the moment you change a prompt
or swap a model, you re-run and see the number move. That is the difference
between "it looked fine when I tried it" and knowing.

## The experiment to run

1. Run it. Note the pass rate.
2. Change **one** thing — one tool description, one line of the system prompt,
   or the model in `.env`.
3. Re-run. Did the number move?

If nothing moved, the change did not matter. If something moved, you just
learned which lever controls that behaviour.

## Checkpoint

A pass rate on screen, and you can name the failing case and why it failed.
