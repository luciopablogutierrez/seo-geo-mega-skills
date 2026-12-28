"""LLM output normalizers (one adapter per model family)."""

from __future__ import annotations

from typing import Any

from adapters.base import BaseAdapter
from adapters.claude_adapter import ClaudeAdapter
from adapters.deepseek_adapter import DeepSeekAdapter
from adapters.gemini_adapter import GeminiAdapter
from adapters.glm5_adapter import GLM5Adapter
from adapters.mixtral_adapter import MixtralAdapter
from adapters.openai_adapter import OpenAIAdapter
from adapters.qwen3_adapter import Qwen3Adapter

ADAPTERS = {
    "openai": OpenAIAdapter,
    "anthropic": ClaudeAdapter,
    "deepseek": DeepSeekAdapter,
    "qwen": Qwen3Adapter,
    "google": GeminiAdapter,
    "mistral": MixtralAdapter,
    "zhipu": GLM5Adapter,
    "bytedance": Qwen3Adapter,
    "meta": Qwen3Adapter,
    "nvidia": Qwen3Adapter,
    "cohere": GeminiAdapter,
    "xai": OpenAIAdapter,
}


def get_adapter(model_name: str, family: str | None = None) -> BaseAdapter:
    """Return the adapter class instance appropriate for a model/family."""
    from seo_geo_mega_skills.decision import get_model_family, resolve_model

    if family is None:
        canonical = resolve_model(model_name)
        try:
            family = get_model_family(canonical)
        except ValueError:
            family = "openai"
    cls = ADAPTERS.get(family, OpenAIAdapter)
    return cls(model_name)


__all__ = [
    "BaseAdapter",
    "OpenAIAdapter",
    "ClaudeAdapter",
    "DeepSeekAdapter",
    "Qwen3Adapter",
    "GeminiAdapter",
    "MixtralAdapter",
    "GLM5Adapter",
    "get_adapter",
]
