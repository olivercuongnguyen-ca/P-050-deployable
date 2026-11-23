"""Test cascade router — model rẻ cho task rẻ, model mạnh cho task mạnh."""

import pytest

from src.config import get_settings
from src.services.llm import get_llm, has_llm_api_key, resolve_model_name


@pytest.fixture(autouse=True)
def _fresh_settings(monkeypatch):
    """Mỗi test đọc lại Settings từ env — không dính cache của test khác."""
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.setenv("MODEL_CLASSIFY", "gpt-4o-mini")
    monkeypatch.setenv("MODEL_GENERATE", "gpt-4o")
    monkeypatch.setenv("MODEL_JUDGE", "gpt-4o-mini")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_classify_uses_cheap_model():
    assert get_llm("classify").model_name == "gpt-4o-mini"


def test_generate_uses_strong_model():
    assert get_llm("generate").model_name == "gpt-4o"


def test_judge_uses_configured_model():
    assert get_llm("judge").model_name == "gpt-4o-mini"


def test_judge_same_model_as_generator_raises(monkeypatch):
    monkeypatch.setenv("MODEL_JUDGE", "gpt-4o")  # trùng MODEL_GENERATE
    get_settings.cache_clear()
    with pytest.raises(ValueError, match="self-preference"):
        get_llm("judge")


def test_classify_and_judge_run_at_low_temperature():
    settings = get_settings()
    settings.llm_temperature = 0.9  # generate có thể nóng
    assert get_llm("classify").temperature == 0.0
    assert get_llm("judge").temperature == 0.0
    assert get_llm("generate").temperature == 0.9


def test_groq_uses_provider_defaults_and_own_key(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("GROQ_API_KEY", "gsk-test")
    get_settings.cache_clear()

    gen = get_llm("generate")
    cls = get_llm("classify")
    assert gen.model_name == "llama-3.3-70b-versatile"
    assert cls.model_name == "llama-3.1-8b-instant"
    assert gen.openai_api_base == "https://api.groq.com/openai/v1"


def test_non_openai_provider_does_not_fallback_to_openai_key(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "groq")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-only")
    monkeypatch.setenv("GROQ_API_KEY", "")
    get_settings.cache_clear()

    assert has_llm_api_key() is False
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        get_llm("generate")


@pytest.mark.parametrize("provider", ["gemini", "google"])
def test_gemini_provider_defaults_and_custom_override(monkeypatch, provider):
    monkeypatch.setenv("LLM_PROVIDER", provider)
    monkeypatch.setenv("OPENAI_API_KEY", "")
    monkeypatch.setenv("GOOGLE_API_KEY", "AIza-test")
    get_settings.cache_clear()

    assert has_llm_api_key() is True
    assert resolve_model_name("generate") == "gemini-2.5-flash"
    assert resolve_model_name("judge") == "gemini-2.5-flash-lite"

    llm = get_llm("generate")
    assert llm.model_name == "gemini-2.5-flash"
    assert llm.openai_api_base == "https://generativelanguage.googleapis.com/v1beta/openai/"

    monkeypatch.setenv("MODEL_GENERATE", "gemini-2.5-pro")
    monkeypatch.setenv("MODEL_JUDGE", "gemini-2.5-pro")
    get_settings.cache_clear()
    with pytest.raises(ValueError, match="self-preference"):
        get_llm("judge")


def test_anthropic_provider_uses_chat_anthropic(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
    get_settings.cache_clear()

    llm = get_llm("generate")
    assert llm.__class__.__name__ == "ChatAnthropic"
    assert llm.model == "claude-sonnet-4-6"


def test_invalid_provider_rejected(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "unknown_provider")
    get_settings.cache_clear()
    with pytest.raises(ValueError):
        get_settings()
