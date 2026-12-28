"""Normalizer for DeepSeek models (V3, V4.1 Flash)."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class DeepSeekAdapter(BaseAdapter):
    MODEL_NAME = "deepseek-v3"

    def preprocess(self, text: str) -> str:
        cleaned = text.strip()
        # DeepSeek reasoning variants wrap chain-of-thought in these tags.
        cleaned = re.sub(r"<think(?:ing)?>.*?</think(?:ing)?>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        cleaned = re.sub(r"^.*?</think(?:ing)?>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        # Sometimes prefixed with "DeepSeek:" or a bare role tag.
        cleaned = re.sub(r"^\s*(?:deepseek|reasoning)\s*:\s*", "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()
