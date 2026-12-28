"""Normalizer for Anthropic Claude models."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class ClaudeAdapter(BaseAdapter):
    MODEL_NAME = "claude-3-5-sonnet"

    def preprocess(self, text: str) -> str:
        cleaned = text.strip()
        # Claude may emit XML-ish wrappers in some tooling setups.
        cleaned = re.sub(r"</?(?:thinking|scratchpad|analysis)>", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"^<answer>\s*|\s*</answer>$", "", cleaned, flags=re.IGNORECASE | re.DOTALL)
        return cleaned.strip()
