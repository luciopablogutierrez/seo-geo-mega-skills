from seo_geo_mega_skills.decision import (
    decide_verdict,
    get_model_tier,
    get_supported_models,
    is_chinese_model,
    is_western_flagship,
    resolve_model,
)


def test_western_flagship_tiers():
    assert get_model_tier("gpt-4o") == "western_flagship"
    assert get_model_tier("claude-3-5-sonnet") == "western_flagship"


def test_chinese_tiers():
    for model in ["qwen3", "deepseek-v3", "deepseek-v4.1-flash", "doubao-1.5-pro", "glm-5"]:
        assert get_model_tier(model) == "chinese", model


def test_deepseek_flash_aliases():
    assert resolve_model("deepseek-v4.1-flash-free") == "deepseek-v4.1-flash"
    assert resolve_model("deepseek-v4.1") == "deepseek-v4.1-flash"
    assert is_chinese_model("deepseek-v4.1-flash-free")


def test_open_source_tiers():
    assert get_model_tier("llama3.1-70b") == "open_source"
    assert get_model_tier("nemotron") == "open_source"


def test_western_premium_tiers():
    assert get_model_tier("grok-2") == "western_premium"
    assert get_model_tier("gemini-1.5-pro") == "western_premium"
    assert get_model_tier("mixtral-8x22b") == "western_premium"
    assert get_model_tier("command-r-plus") == "rag_specialized"


def test_all_models_supported():
    supported = get_supported_models()["all"]
    expected = [
        "gpt-4o", "claude-3-5-sonnet", "grok-2", "gemini-1.5-pro",
        "mixtral-8x22b", "qwen3", "deepseek-v3", "deepseek-v4.1-flash",
        "doubao-1.5-pro", "glm-5", "llama3.1-70b", "nemotron", "command-r-plus",
    ]
    for model in expected:
        assert model in supported, model
    assert len(supported) == 13


def test_flagship_predicate():
    assert is_western_flagship("gpt-4o")
    assert not is_western_flagship("qwen3")


def test_verdict_low_conflict():
    assert decide_verdict(15, "gpt-4o")["verdict"] == "adoptar"
    assert decide_verdict(20, "qwen3")["verdict"] == "adoptar"
    assert decide_verdict(20, "deepseek-v4.1-flash")["verdict"] == "adoptar"


def test_verdict_mid_conflict():
    assert decide_verdict(45, "qwen3")["verdict"] == "adaptar"


def test_verdict_high_conflict():
    assert decide_verdict(85, "qwen3")["verdict"] == "descartar"
    assert decide_verdict(85, "gpt-4o")["verdict"] == "descartar"


def test_unknown_model_raises():
    import pytest

    with pytest.raises(ValueError):
        get_model_tier("modelo-inexistente")
