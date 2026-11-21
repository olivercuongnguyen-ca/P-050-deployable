import json
from types import SimpleNamespace

from src.services import llm as llm_mod
from src.services.llm import AnthropicPediLLM, MockPediLLM, get_pedisafe_llm


def _resp(text=None, stop_reason="end_turn"):
    content = [SimpleNamespace(type="thinking", thinking="")]
    if text is not None:
        content.append(SimpleNamespace(type="text", text=text))
    return SimpleNamespace(content=content, stop_reason=stop_reason)


class FakeMessages:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.calls = response, error, []

    def create(self, **kw):
        self.calls.append(kw)
        if self.error:
            raise self.error
        return self.response


def _client(response=None, error=None):
    ga, beta = FakeMessages(response, error), FakeMessages(response, error)
    return SimpleNamespace(messages=ga, beta=SimpleNamespace(messages=beta)), ga, beta


def test_mock_when_no_key(monkeypatch):
    monkeypatch.setattr(llm_mod, "get_settings", lambda: SimpleNamespace(anthropic_api_key=""))
    llm = get_pedisafe_llm()
    assert isinstance(llm, MockPediLLM) and llm.extract("x") is None and llm.answer("x", []) is None


def test_anthropic_when_key(monkeypatch):
    monkeypatch.setattr(llm_mod, "get_settings", lambda: SimpleNamespace(
        anthropic_api_key="k", anthropic_model_classify="claude-haiku-5-5", anthropic_model_generate="claude-sonnet-5-5"))
    assert isinstance(get_pedisafe_llm(), AnthropicPediLLM)


def test_extract_uses_haiku_low_effort_and_schema():
    data = {"age_months": 2, "temperature_c": 38.5, "topics": ["sot"]}
    client, ga, _ = _client(_resp(json.dumps(data)))
    assert AnthropicPediLLM(client).extract("bé 2 tháng sốt") == data
    call = ga.calls[0]
    assert call["model"] == "claude-haiku-5-5"
    assert call["output_config"]["effort"] == "low"
    assert call["output_config"]["format"]["type"] == "json_schema"
    assert "temperature" not in call and "top_p" not in call  # bị từ chối trên các model mới
    assert "<cau_hoi>" in call["messages"][0]["content"]


def test_answer_uses_sonnet_with_fallbacks_and_card_data():
    client, _, beta = _client(_resp("Trả lời"))
    cards = [{"title": "Sốt", "steps": ["a"], "when_to_see_doctor": ["b"], "source": "S", "id": "sot"}]
    assert AnthropicPediLLM(client).answer("bé sốt", cards) == "Trả lời"
    call = beta.calls[0]
    assert call["model"] == "claude-sonnet-5-5"
    assert call["fallbacks"] == "default" and "server-side-fallback-2026-07-01" in call["betas"]
    assert "<the_cham_soc>" in call["messages"][0]["content"] and '"Sốt"' in call["messages"][0]["content"]


def test_refusal_returns_none():
    client, _, _ = _client(_resp(None, stop_reason="refusal"))
    llm = AnthropicPediLLM(client)
    assert llm.extract("x") is None and llm.answer("x", []) is None


def test_api_error_returns_none_not_raise():
    client, _, _ = _client(error=RuntimeError("boom"))
    llm = AnthropicPediLLM(client)
    assert llm.extract("x") is None and llm.answer("x", []) is None


def test_bad_json_returns_none():
    client, _, _ = _client(_resp("không phải json"))
    assert AnthropicPediLLM(client).extract("x") is None


def test_sanitize_extraction_drops_bad_values():
    from src.services.llm import sanitize_extraction
    assert sanitize_extraction({"age_months": "x", "temperature_c": True, "topics": ["sot", "zzz", 3]}) == {
        "age_months": None, "temperature_c": None, "topics": ["sot"]}
    assert sanitize_extraction(None) is None and sanitize_extraction([1]) is None
    assert sanitize_extraction({"age_months": 2, "temperature_c": 38.5, "topics": []})["age_months"] == 2.0


def test_schema_uses_anyof_not_type_arrays():
    from src.services.llm import EXTRACT_SCHEMA
    assert "anyOf" in EXTRACT_SCHEMA["properties"]["age_months"]
