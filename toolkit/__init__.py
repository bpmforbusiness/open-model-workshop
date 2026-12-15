"""Shared helpers for the Open Model Workshop.

The labs stay short because everything reusable lives here:

    toolkit.config  -- which provider/model to talk to (env driven)
    toolkit.client  -- build an OpenAI-compatible client + smoke test
    toolkit.loop    -- the agent loop (no framework, ~100 lines)
    toolkit.search  -- web search with graceful fallbacks
"""

from .config import Settings, load_settings
from .client import build_client, smoke_test

__all__ = ["Settings", "load_settings", "build_client", "smoke_test"]
