# Lab 4 — pair a coding agent with an open model

**Goal:** see that the *coding agent* and the *model* are two separate choices.

Nothing to code here. This lab is a setup exercise, and the point is where the
seam is: the agent is the harness (reads files, plans, edits, runs tests); the
model is the brain you plug into it. Change one without changing the other.

## 1. Install a coding agent

[OpenCode](https://opencode.ai) is open source and has both a terminal UI and a
desktop app:

```bash
npm i -g opencode-ai@latest
# or:  brew install anomalyco/tap/opencode

opencode --version
```

## 2. Connect a provider

```bash
opencode auth login      # choose a provider, paste the key
opencode auth list       # should show at least one provider
```

Any provider from the main README works — DeepSeek, OpenRouter, Groq, or a
local Ollama server.

## 3. Point the agent at a specific open model

One-shot, non-interactive:

```bash
opencode run 'Respond with exactly: OPENCODE_SMOKE_OK' \
  --model openrouter/deepseek/deepseek-chat
```

The `--model` flag is `provider/model`. That is the seam: `opencode` stayed the
same, only the brain changed.

Interactive TUI, and switching model mid-session:

```bash
opencode                 # start
# then press  Ctrl+X M   to switch model
```

## 4. Give it a real task

```bash
opencode run 'Read labs/lab2-tool-loop/main.py and add a short docstring to every function. Do not change behaviour.'
```

Or review your own work with a different model than the one that wrote it:

```bash
opencode run 'Review this repository for secrets and unsafe file handling' \
  --model openrouter/deepseek/deepseek-chat
```

Attach files explicitly when you want a narrow context:

```bash
opencode run 'Explain what this prompt does and where it could go wrong' \
  -f labs/lab3-research-agent/main.py
```

## What to notice

- **The agent is the same binary either way.** Only `--model` changed. If a
  model is weak at tool calling, the agent will feel weak — that is the
  capability gap showing up, not a bug in the agent.
- **Local models are a real option here.** `--model ollama/qwen3:8b` keeps the
  code on your machine, which matters if the repo carries anything sensitive.
- **Do not send secrets into the context.** Attach the files you mean to
  attach; a coding agent reads what you point it at.

## Checkpoint

You are done when `opencode run` returns the smoke-test word with an
open-model id in `--model`, and you have switched model once without
reinstalling anything.
