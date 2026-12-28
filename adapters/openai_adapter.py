"""Normalizer for OpenAI / xAI models."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class OpenAIAdapter(BaseAdapter):
    MODEL_NAME = "gpt-4o"

    def preprocess(self, text: str) -> str:
        # Some OpenAI-compatible gateways leak role prefixes.
        cleaned = re.sub(r"^(?:assistant|system)\s*:\s*", "", text.strip(), flags=re.IGNORECASE)
        return cleaned.strip()
