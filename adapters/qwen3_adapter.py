"""Normalizer for Qwen3 and other reasoning models with <thinking> blocks."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class Qwen3Adapter(BaseAdapter):
    MODEL_NAME = "qwen3"

    def preprocess(self, text: str) -> str:
        cleaned = text.strip()
        cleaned = re.sub(r"<think(?:ing)?>.*?</think(?:ing)?>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        # If only a closing tag leaked (some gateways strip the opening one), drop the reasoning prefix.
        cleaned = re.sub(r"^.*?</think(?:ing)?>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        return cleaned.strip()
