# Lab 2 — the tool loop

Give the model three tools and run the loop yourself, with no framework.

```bash
python labs/lab2-tool-loop/main.py
python labs/lab2-tool-loop/main.py "What is 17 * 23, and what time is it in UTC?"
```

## What happens

You should see the loop narrate itself:

```
[step 1] tool calculator({"expression": "17 * 23"})
           -> 17 * 23 = 391
[step 1] tool utc_now({})
           -> 2026-12-14 18:22 UTC
[step 2] model answered in prose - done
```

## The three tools

| Tool | Why it is here |
|---|---|
| `calculator` | Arithmetic is exact, so you can tell whether the model *called it* or *guessed*. The AST whitelist is deliberate: a calculator that hands input to `eval()` is a remote-code-execution bug in a hat. |
| `utc_now` | A clock is the shortest demonstration that a model has a training cutoff and no idea what today is. |
| `word_count` | Counts are the classic off-by-a-lot task for language models. |

## The loop, in four lines

1. Send the messages **and** the tool schemas.
2. If the reply has `tool_calls`, run them yourself.
3. Append each result as a `role: "tool"` message.
4. Send again. Repeat until the model answers in prose.

Read `toolkit/loop.py` — it is about a hundred lines, and that is the whole
mechanism. A framework would give you the same thing with more to import.

## What to watch for

- **Zero tool calls.** Smaller models frequently skip tools and answer from
  memory. That is a capability signal, not a bug in your loop. Sharpen the tool
  description or switch to a stronger model, then run it again.
- **A wrong answer that used the tool.** Look at the `->` line: the tool's
  result was right and the model misread it. That is a prompt problem.
- **The model calls `calculator` for something that isn't arithmetic.** Tool
  descriptions are prompt engineering; tighten the wording.

## Checkpoint

At least one `[step n] tool …` line printed, and the final answer quotes the
tool's result exactly.
