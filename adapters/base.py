"""Base adapter: extracts structured JSON from noisy LLM responses."""

from __future__ import annotations

import json
import re
from typing import Any


class BaseAdapter:
    MODEL_NAME = "generic"

    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or self.MODEL_NAME

    # -- hooks ---------------------------------------------------------
    def preprocess(self, text: str) -> str:
        """Strip model-specific noise before JSON extraction."""
        return text.strip()

    # -- public API ----------------------------------------------------
    def normalize(self, raw_response: str) -> dict[str, Any]:
        if not raw_response or not raw_response.strip():
            return {}
        cleaned = self.preprocess(raw_response.strip())

        parsed = self._try_parse(cleaned)
        if parsed is not None:
            return parsed

        # ```json fenced block
        for match in re.finditer(r"```(?:json)?\s*(.*?)\s*```", cleaned, re.DOTALL | re.IGNORECASE):
            parsed = self._try_parse(match.group(1).strip())
            if parsed is not None:
                return parsed

        # First balanced top-level { ... }
        obj = self._extract_braced_object(cleaned)
        if obj is not None:
            parsed = self._try_parse(obj)
            if parsed is not None:
                return parsed

        return self._heuristic_fallback(cleaned)

    # -- helpers -------------------------------------------------------
    def _try_parse(self, candidate: str) -> dict[str, Any] | None:
        try:
            value = json.loads(candidate)
        except (json.JSONDecodeError, TypeError):
            return None
        if isinstance(value, dict):
            return value
        if isinstance(value, list) and value and isinstance(value[0], dict):
            return value[0]
        return None

    @staticmethod
    def _extract_braced_object(text: str) -> str | None:
        start = text.find("{")
        if start < 0:
            return None
        depth = 0
        in_string = False
        escape = False
        for i in range(start, len(text)):
            ch = text[i]
            if in_string:
                if escape:
                    escape = False
                elif ch == "\\":
                    escape = True
                elif ch == '"':
                    in_string = False
                continue
            if ch == '"':
                in_string = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]
        return None

    def _heuristic_fallback(self, text: str) -> dict[str, Any]:
        result: dict[str, Any] = {
            "raw_length": len(text),
            "heuristic": True,
            "model": self.model_name,
        }
        lower = text.lower()
        if any(w in lower for w in ["adoptar", "usar directamente", "adopt"]):
            result["verdict"] = "adoptar"
        elif any(w in lower for w in ["adaptar", "modificar", "adapt"]):
            result["verdict"] = "adaptar"
        elif any(w in lower for w in ["descartar", "rechazar", "discard", "reject"]):
            result["verdict"] = "descartar"
        else:
            result["verdict"] = "comment-only"

        score_match = re.search(r'"?score"?\s*[:=]\s*(\d+)', lower)
        if not score_match:
            score_match = re.search(r"(\d{1,3})\s*/\s*100", lower)
        result["score"] = int(score_match.group(1)) if score_match else 50
        return result
