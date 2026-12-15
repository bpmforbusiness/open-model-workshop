# Lab 1 — first call

Talk to an open model from Python, then prove the transcript is yours to carry.

```bash
python labs/lab1-first-call/main.py
python labs/lab1-first-call/main.py --prompt "Explain open weights in one sentence"
```

## What happens

1. **Smoke test** — provider, model, base_url, then a one-word round trip.
   If this fails, nothing else will work; fix it here.
2. **One question, one answer** — a single `chat.completions.create` call, plus
   the token usage the provider billed you for.
3. **A follow-up with history** — the same client, but the transcript is
   appended to the message list before sending.

## The point

The model has **no memory**. Every call sends the whole conversation. When the
follow-up loses the thread, that is not the model forgetting — it is you not
sending the earlier turns.

Try it: comment out the two `messages.append(...)` lines near the end of
`main.py`, re-run, and watch the follow-up answer a different question.

## Checkpoint

- `OK - the pipes are connected.`
- The follow-up answer visibly refers back to the first answer.
- You can point at the line where `base_url` decides which provider you are
  talking to.
