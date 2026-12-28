"""Normalizer for Zhipu GLM models."""

from __future__ import annotations

import re

from adapters.base import BaseAdapter


class GLM5Adapter(BaseAdapter):
    MODEL_NAME = "glm-5"

    def preprocess(self, text: str) -> str:
        cleaned = text.strip()
        cleaned = re.sub(r"<think>.*?</think>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
        cleaned = re.sub(r"^\s*GLM[:\s-]+", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", cleaned, flags=re.IGNORECASE)
        return cleaned.strip()
