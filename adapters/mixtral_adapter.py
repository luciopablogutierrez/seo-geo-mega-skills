"""Normalizer for Mistral / Mixtral models."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class MixtralAdapter(BaseAdapter):
    MODEL_NAME = "mixtral-8x22b"

    def preprocess(self, text: str) -> str:
        cleaned = text.strip()
        cleaned = re.sub(r"\[/?INST\]", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"<<SYS>>.*?<</SYS>>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        # Mistral sometimes ends with </s>.
        cleaned = re.sub(r"</s>\s*$", "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()
