"""Tier-based decision engine for model-agnostic SEO/GEO verdicts."""

from __future__ import annotations

from typing import Any

# Canonical model -> metadata. Aliases resolve to the canonical name.
MODELS: dict[str, dict[str, Any]] = {
    # Western flagship
    "gpt-4o": {"tier": "western_flagship", "family": "openai", "token_limit": 128000},
    "claude-3-5-sonnet": {"tier": "western_flagship", "family": "anthropic", "token_limit": 200000},
    # Western premium
    "grok-2": {"tier": "western_premium", "family": "xai", "token_limit": 131072},
    "gemini-1.5-pro": {"tier": "western_premium", "family": "google", "token_limit": 1000000},
    "mixtral-8x22b": {"tier": "western_premium", "family": "mistral", "token_limit": 65536},
    # Chinese
    "qwen3": {"tier": "chinese", "family": "qwen", "token_limit": 131072},
    "deepseek-v3": {"tier": "chinese", "family": "deepseek", "token_limit": 131072},
    "deepseek-v4.1-flash": {"tier": "chinese", "family": "deepseek", "token_limit": 131072},
    "doubao-1.5-pro": {"tier": "chinese", "family": "bytedance", "token_limit": 131072},
    "glm-5": {"tier": "chinese", "family": "zhipu", "token_limit": 131072},
    # Open source
    "llama3.1-70b": {"tier": "open_source", "family": "meta", "token_limit": 128000},
    "nemotron": {"tier": "open_source", "family": "nvidia", "token_limit": 131072},
    # RAG specialized
    "command-r-plus": {"tier": "rag_specialized", "family": "cohere", "token_limit": 128000},
}

ALIASES: dict[str, str] = {
    "gpt4o": "gpt-4o",
    "gpt-4o-mini": "gpt-4o",
    "claude-3.5-sonnet": "claude-3-5-sonnet",
    "claude-3-5": "claude-3-5-sonnet",
    "gemini-1.5": "gemini-1.5-pro",
    "gemini-1.5-flash": "gemini-1.5-pro",
    "grok2": "grok-2",
    "mixtral": "mixtral-8x22b",
    "deepseek": "deepseek-v3",
    "deepseek-v3.1": "deepseek-v3",
    "deepseek-v4.1": "deepseek-v4.1-flash",
    "deepseek-v4.1-flash-free": "deepseek-v4.1-flash",
    "deepseek-v4.1-flash-1214-free": "deepseek-v4.1-flash",
    "qwen-3": "qwen3",
    "doubao": "doubao-1.5-pro",
    "glm5": "glm-5",
    "glm-4": "glm-5",
    "llama-3.1-70b": "llama3.1-70b",
    "llama3": "llama3.1-70b",
}

# Conflict-score thresholds per tier: <= adopt_max -> adoptar; >= discard_min -> descartar; else adaptar.
THRESHOLDS: dict[str, dict[str, int]] = {
    "western_flagship": {"adopt_max": 25, "discard_min": 70},
    "western_premium": {"adopt_max": 25, "discard_min": 70},
    "chinese": {"adopt_max": 30, "discard_min": 75},
    "open_source": {"adopt_max": 20, "discard_min": 65},
    "rag_specialized": {"adopt_max": 25, "discard_min": 70},
}


def resolve_model(model_name: str) -> str:
    """Resolve aliases to the canonical model name (case-insensitive)."""
    key = (model_name or "").strip().lower()
    if key in MODELS:
        return key
    if key in ALIASES:
        return ALIASES[key]
    return key


def is_supported(model_name: str) -> bool:
    return resolve_model(model_name) in MODELS


def get_model_tier(model_name: str) -> str:
    canonical = resolve_model(model_name)
    if canonical not in MODELS:
        raise ValueError(f"Modelo no soportado: {model_name}")
    return MODELS[canonical]["tier"]


def get_model_family(model_name: str) -> str:
    canonical = resolve_model(model_name)
    if canonical not in MODELS:
        raise ValueError(f"Modelo no soportado: {model_name}")
    return MODELS[canonical]["family"]


def is_chinese_model(model_name: str) -> bool:
    return get_model_tier(model_name) == "chinese"


def is_western_flagship(model_name: str) -> bool:
    return get_model_tier(model_name) == "western_flagship"


def get_supported_models() -> dict[str, Any]:
    by_tier: dict[str, list[str]] = {}
    by_family: dict[str, list[str]] = {}
    for name, meta in MODELS.items():
        by_tier.setdefault(meta["tier"], []).append(name)
        by_family.setdefault(meta["family"], []).append(name)
    return {
        "all": list(MODELS.keys()),
        "by_tier": by_tier,
        "by_family": by_family,
    }


def decide_verdict(
    conflict_score: float,
    model_name: str,
    overlapping_files_count: int = 0,
    cjk_files_count: int = 0,
) -> dict[str, Any]:
    """Return an adopt/adapt/discard verdict tailored to the model tier."""
    canonical = resolve_model(model_name)
    tier = get_model_tier(canonical)
    thr = THRESHOLDS[tier]
    score = max(0, min(100, int(round(conflict_score))))

    if score <= thr["adopt_max"]:
        verdict = "adoptar"
        action = "create-pr"
        risk = "bajo"
        note = "Conflicto mínimo, compatibilidad excelente con el modelo."
    elif score >= thr["discard_min"]:
        verdict = "descartar"
        action = "close"
        risk = "alto"
        note = "Conflicto alto, no conviene integrar sin rediseño."
    else:
        verdict = "adaptar"
        action = "request-changes"
        risk = "medio"
        note = "Conflicto moderado, requiere adaptación antes de integrar."

    if tier == "chinese":
        note += " Los modelos chinos destacan en estructura de salida y detección CJK."

    return {
        "verdict": verdict,
        "reason": (
            f"Score de conflicto: {score}/100 | Modelo: {canonical} ({tier}) | "
            f"Archivos overlap: {overlapping_files_count} | Nivel de riesgo: {risk} | {note}"
        ),
        "action": action,
        "conflict_score": score,
        "overlapping_files_count": overlapping_files_count,
        "cjk_files_count": cjk_files_count,
        "model_tier": tier,
        "model_name": canonical,
    }
