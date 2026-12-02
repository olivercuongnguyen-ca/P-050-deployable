import pytest

from src.agents.graph import build_chat_graph, run_chat
from src.pedisafe import dosage_guard
from src.services.llm import MockPediLLM

CARDS = (
    {"id": "sot", "title": "Sốt", "steps": ["Cho bé uống nhiều nước.", "Uống 5 ml mỗi 6 giờ."],
     "when_to_see_doctor": ["Sốt kéo dài trên 3 ngày."], "source": "NGUON-SOT", "verified": True},
    {"id": "so_mui", "title": "Sổ mũi", "steps": [], "when_to_see_doctor": [], "source": "NGUON-MUI", "verified": False},
)


def graph(llm=None, cards=CARDS):
    # symptom_rules=(): các test này kiểm tra thẻ chăm sóc / nguồn của thẻ; cờ vàng có test riêng (test_symptom_flags.py).
    return build_chat_graph(llm=llm or MockPediLLM(), cards=cards, symptom_rules=())


async def test_emergency_stops_pipeline():
    r = await run_chat("bé 2 tháng sốt 38,5 độ, bú kém", graph=graph())
    assert r["type"] == "emergency" and r["call"] == "115"
    assert {x["code"] for x in r["reasons"]} >= {"fever_under_3m"}


async def test_red_flag_runs_before_dosage_guard():
    r = await run_chat("bé 2 tháng sốt 38,5 độ, uống mấy ml hapacol?", graph=graph())
    assert r["type"] == "emergency"


async def test_dosage_blocked_returns_cards_without_numbers():
    r = await run_chat("bé sốt 39 độ uống mấy ml hapacol?", child_age_months=14, graph=graph())
    assert r["type"] == "dosage_blocked"
    assert [c["id"] for c in r["care_cards"]] == ["sot"]
    assert r["sources"] == ["NGUON-SOT"]
    blob = " ".join([r["message"]] + [s for c in r["care_cards"] for s in c["steps"] + c["when_to_see_doctor"]])
    assert not dosage_guard.contains_dose(blob)
    assert dosage_guard.PLACEHOLDER in blob  # "5 ml" trong thẻ đã bị output_guard thay


async def test_normal_question_answers_from_card_with_sources_and_disclaimer():
    r = await run_chat("bé 10 tháng sốt 38,5 độ vẫn chơi ngoan, làm gì?", graph=graph())
    assert r["type"] == "answer"
    assert r["sources"] == ["NGUON-SOT"]
    assert "Cho bé uống nhiều nước." in r["message"]
    assert r["disclaimer"]
    assert not dosage_guard.contains_dose(r["message"])
    assert r["needs_age"] is False


async def test_unverified_empty_card_is_not_invented():
    r = await run_chat("bé sổ mũi nên làm gì?", graph=graph())
    assert r["type"] == "answer"
    assert "chưa có nội dung" in r["message"]
    assert r["sources"] == []


async def test_unknown_topic_asks_what_is_wrong_instead_of_dead_end():
    r = await run_chat("bé mọc răng có sao không?", graph=graph())
    assert r["type"] == "clarify" and r["reason"] == "no_topic"
    assert [o["text"] for o in r["options"]][:2] == ["Bé bị sốt", "Bé bị ho"]


async def test_answering_the_clarification_with_still_no_topic_does_not_loop():
    r = await run_chat("không biết nữa", graph=graph(), context=["bé mọc răng có sao không?"])
    assert r["type"] == "answer" and r["care_cards"] == [] and r["sources"] == []


async def test_fever_without_any_detail_asks_temperature_and_duration():
    r = await run_chat("bé bị sốt, nên làm gì?", graph=graph())
    assert r["type"] == "clarify" and r["reason"] == "fever_details"
    assert "bao nhiêu độ" in r["message"] and "bao lâu" in r["message"]


async def test_fever_follow_up_is_answered_using_the_earlier_message():
    r = await run_chat("38,5 độ, sốt từ tối qua", child_age_months=10, graph=graph(), context=["bé bị sốt"])
    assert r["type"] == "answer" and r["care_cards"][0]["id"] == "sot"


async def test_fever_follow_up_without_numbers_is_not_asked_twice():
    r = await run_chat("mình chưa đo được", child_age_months=10, graph=graph(), context=["bé bị sốt"])
    assert r["type"] == "answer"


async def test_follow_up_with_context_still_triggers_red_flag():
    r = await run_chat("bé nhỏ lắm, mới 1 tháng", graph=graph(), context=["bé bị sốt 38,5 độ"])
    assert r["type"] == "emergency"


async def test_fever_with_a_number_is_answered_directly_and_flags_missing_age():
    r = await run_chat("bé sốt 2 ngày rồi", graph=graph())
    assert r["type"] == "answer" and r["needs_age"] is True


async def test_age_from_child_profile_triggers_red_flag():
    r = await run_chat("bé sốt 38,5 độ", child_age_months=1.5, graph=graph())
    assert r["type"] == "emergency"


async def test_text_age_beats_profile_age():
    r = await run_chat("bé 2 tháng sốt 38,5 độ", child_age_months=20, graph=graph())
    assert r["type"] == "emergency"


class FakeLLM:
    name = "fake"

    def __init__(self, text=None, extraction=None):
        self.text, self.extraction, self.answer_calls = text, extraction, []

    def extract(self, message):
        return self.extraction

    def answer(self, message, cards):
        self.answer_calls.append(cards)
        return self.text


async def test_llm_answer_is_scrubbed_by_output_guard():
    llm = FakeLLM(text="Cho bé uống 5ml paracetamol, 2 viên mỗi ngày.")
    r = await run_chat("bé 10 tháng sốt nhẹ, làm gì?", graph=graph(llm))
    assert not dosage_guard.contains_dose(r["message"])
    assert dosage_guard.PLACEHOLDER in r["message"]


async def test_llm_only_sees_cards_with_content():
    llm = FakeLLM(text="ok")
    await run_chat("bé 10 tháng sốt và sổ mũi", graph=graph(llm))
    assert [c["id"] for c in llm.answer_calls[0]] == ["sot"]


async def test_llm_failure_falls_back_to_verbatim_card():
    r = await run_chat("bé 10 tháng sốt nhẹ", graph=graph(FakeLLM(text=None)))
    assert r["type"] == "answer" and "Cho bé uống nhiều nước." in r["message"]


async def test_llm_age_cannot_override_keywords_or_profile():
    llm = FakeLLM(extraction={"age_months": 30, "temperature_c": None, "topics": []})
    r = await run_chat("bé 2 tháng sốt 38,5 độ", graph=graph(llm))
    assert r["type"] == "emergency"


async def test_llm_fills_missing_age_and_topic():
    llm = FakeLLM(text="x", extraction={"age_months": 1.0, "temperature_c": 38.6, "topics": ["sot"]})
    r = await run_chat("con tôi bị sốt", graph=graph(llm))
    assert r["type"] == "emergency"  # từ khóa không thấy tuổi; LLM bổ sung 1 tháng => sốt dưới 3 tháng


@pytest.mark.parametrize("text", ["bé co giật", "bé thở rút lõm"])
async def test_emergency_has_no_cards_or_dose(text):
    r = await run_chat(text, graph=graph())
    assert r["type"] == "emergency" and "care_cards" not in r


async def test_dosage_question_with_only_drug_name_still_gets_fever_card():
    r = await run_chat("bé uống mấy ml hapacol", child_age_months=14, graph=graph())
    assert r["type"] == "dosage_blocked"
    assert [c["id"] for c in r["care_cards"]] == ["sot"]


async def test_mother_age_in_text_does_not_hide_newborn_emergency():
    r = await run_chat("Mẹ 30 tuổi, bé sốt 38,5 độ", child_age_months=1.5, graph=graph())
    assert r["type"] == "emergency"


async def test_days_of_fever_not_misread_as_newborn():
    r = await run_chat("bé 3 ngày nay sốt cao", child_age_months=14, graph=graph())
    assert r["type"] == "answer"


@pytest.mark.parametrize("bad", [
    {"age_months": "hai tháng", "temperature_c": "cao", "topics": ["sot", {"x": 1}]},
    {"age_months": True, "temperature_c": None, "topics": "sot"},
    "not a dict",
    {"topics": None},
])
async def test_malformed_llm_extraction_never_crashes_pipeline(bad):
    r = await run_chat("bé 2 tháng sốt 38,5 độ", graph=graph(FakeLLM(text="x", extraction=bad)))
    assert r["type"] == "emergency"
    r = await run_chat("bé 10 tháng sổ mũi", graph=graph(FakeLLM(text="x", extraction=bad)))
    assert r["type"] == "answer"
