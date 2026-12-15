"""Provider settings, read from the environment.

Switching models should be an edit to `.env`, never to source code. Every lab
goes through `load_settings()`, so one setting change moves the whole workshop
to a different provider.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass

from dotenv import load_dotenv

# name -> (base_url, default model, key-less?)
# `key_env` lists the env vars checked, in order, for that provider's key.
PROVIDERS: dict[str, dict[str, str]] = {
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "model": "deepseek/deepseek-chat",
        "key_env": "OPENROUTER_API_KEY",
        "note": "One API for hundreds of models, including free ones.",
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-chat",
        "key_env": "DEEPSEEK_API_KEY",
        "note": "Cheap, strong reasoning, OpenAI-compatible.",
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",
        "key_env": "GROQ_API_KEY",
        "note": "Very fast hosted open models.",
    },
    "ollama": {
        "base_url": "http://localhost:11434/v1",
        "model": "qwen3:8b",
        "key_env": "",
        "note": "Local. No API key; `ollama pull <model>` first.",
    },
    "custom": {
        "base_url": "",
        "model": "",
        "key_env": "OPEN_MODEL_API_KEY",
        "note": "Anything OpenAI-compatible (vLLM, Together, your own box).",
    },
}


@dataclass
class Settings:
    provider: str
    model: str
    base_url: str
    api_key: str
    temperature: float
    max_tokens: int

    def describe(self) -> str:
        return f"{self.provider} / {self.model} @ {self.base_url}"


def _die(message: str) -> None:
    sys.exit(f"\n[config] {message}\n")


def load_settings() -> Settings:
    load_dotenv()

    provider = os.getenv("OPEN_MODEL_PROVIDER", "deepseek").strip().lower()
    if provider not in PROVIDERS:
        _die(
            f"Unknown OPEN_MODEL_PROVIDER={provider!r}. "
            f"Choose one of: {', '.join(PROVIDERS)}"
        )

    profile = PROVIDERS[provider]

    base_url = os.getenv("OPEN_MODEL_BASE_URL", "").strip() or profile["base_url"]
    model = os.getenv("OPEN_MODEL_NAME", "").strip() or profile["model"]

    # Explicit key wins; otherwise fall back to the provider's conventional var.
    api_key = os.getenv("OPEN_MODEL_API_KEY", "").strip()
    if not api_key and profile["key_env"]:
        api_key = os.getenv(profile["key_env"], "").strip()

    if provider == "ollama":
        api_key = api_key or "ollama"  # local servers ignore the key
    if not api_key:
        wanted = profile["key_env"] or "OPEN_MODEL_API_KEY"
        _die(
            f"No API key for provider {provider!r}.\n"
            f"  cp .env.sample .env   then set {wanted}=...\n"
            f"  ({profile['note']})"
        )
    if not base_url:
        _die("OPEN_MODEL_BASE_URL is empty for provider 'custom'.")
    if not model:
        _die("OPEN_MODEL_NAME is empty for provider 'custom'.")

    return Settings(
        provider=provider,
        model=model,
        base_url=base_url,
        api_key=api_key,
        temperature=float(os.getenv("OPEN_MODEL_TEMPERATURE", "0")),
        max_tokens=int(os.getenv("OPEN_MODEL_MAX_TOKENS", "1024")),
    )
