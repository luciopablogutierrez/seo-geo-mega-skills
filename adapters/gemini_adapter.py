"""Normalizer for Google Gemini / Cohere Command models."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class GeminiAdapter(BaseAdapter):
    MODEL_NAME = "gemini-1.5-pro"

    def preprocess(self, text: str) -> str:
        cleaned = text.strip()
        cleaned = re.sub(r"^\s*(?:gemini|model|answer)\s*:\s*", "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()
