"""Cờ VÀNG (warning) vs ĐỎ (emergency): trích thời lượng, luật data/symptom_flags.yaml, tích hợp graph."""
import pytest

from src.agents.graph import build_chat_graph, run_chat
from src.pedisafe import dosage_guard, symptom_flags
from src.pedisafe.duration import extract_duration_hours
from src.pedisafe.extract import extract
from src.services.llm import MockPediLLM

CARDS = (
    {"id": "sot", "title": "Sốt", "steps": ["Cho bé uống nhiều nước."],
     "when_to_see_doctor": ["Li bì, khó đánh thức."], "source": "NGUON-SOT", "verified": True},
)


def rule(rid="fever_prolonged", severity="warning", **when):
    return {"id": rid, "severity": severity, "when": {"topic": "sot", **when}, "reason": f"lý do {rid}",
            "advice": "Nên đưa bé đi khám trong ngày.", "source": f"NGUON-{rid}"}


def graph(rules=None, cards=CARDS):
    rules = symptom_flags.load_rules() if rules is None else rules
    return build_chat_graph(llm=MockPediLLM(), cards=cards, symptom_rules=rules)


def codes(result):
    return [f["code"] for f in result.get("flags", [])]


# --- trích thời lượng -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text,hours", [
    ("bé sốt 39 độ 3 ngày rồi", 72),
    ("sốt 2 hôm nay", 48),
    ("sốt 48 tiếng rồi", 48),
    ("sốt 36 giờ", 36),
    ("sốt từ 12h", 12),
    ("sốt hai ngày nay", 48),
    ("sốt 1 tuần", 168),
    ("bé sốt từ hôm qua", 24),
    ("bé sốt từ tối qua", 24),
    ("sốt từ hôm kia", 48),
    ("con 3 ngày nay sốt", 72),
    ("sốt 3 ngày, ho 1 tuần", 168),  # nhiều khoảng => lấy lớn nhất (thận trọng)
])
def test_duration_extracted(text, hours):
    assert extract_duration_hours(text) == hours


@pytest.mark.parametrize("text", [
    "bé sốt mấy ngày nay", "sốt vài hôm", "sốt nhiều ngày rồi", "bé sốt 38,5 độ",
    "bé không sốt 3 ngày nay", "hết sốt 2 ngày rồi", "bé 2 ngày tuổi sốt", "bé 3 tuần tuổi",
    "tiêm cách đây 2 ngày", "tiêm 2 ngày trước giờ mới sốt", "tiêm sau 2 ngày", "lúc 3 giờ sáng bé sốt",
    "bây giờ bé sốt", "bé sốt sau ngày tiêm", "sốt 0 ngày",
])
def test_duration_not_guessed(text):
    assert extract_duration_hours(text) is None


def test_extract_includes_duration():
    assert extract("bé sốt 39 độ 3 ngày")["duration_hours"] == 72


# --- luật (thuần) -----------------------------------------------------------------------------------------------

def test_real_rules_are_unverified_sourced_and_dose_free():
    rules = symptom_flags.load_rules()
    assert {r["id"] for r in rules} >= {"fever_present", "fever_prolonged"}
    for r in rules:
        assert r["severity"] in ("warning", "emergency") and r["source"] and r["reason"]
        assert not dosage_guard.contains_dose(r["advice"] + r["reason"])
    prolonged = next(r for r in rules if r["id"] == "fever_prolonged")
    assert prolonged["when"]["min_duration_hours"] == 48 and "ĐỀ XUẤT" in prolonged["source"]


def test_fever_flags_by_duration():
    flags = symptom_flags.check("bé sốt 38,5 độ", ["sot"], None, 38.5, 24)
    assert [f.code for f in flags] == ["fever_present"]
    flags = symptom_flags.check("bé sốt 39 độ 3 ngày", ["sot"], 72, 39, 24)
    assert [f.code for f in flags] == ["fever_present", "fever_prolonged"]
    assert [f.code for f in symptom_flags.check("bé sốt 47 giờ", ["sot"], 47, None, 24)] == ["fever_present"]
    assert "fever_prolonged" in [f.code for f in symptom_flags.check("bé sốt 48 giờ", ["sot"], 48, None, 24)]


@pytest.mark.parametrize("text", ["bé không sốt", "bé hết sốt 2 ngày rồi", "bé không sốt, chỉ ho", "chưa sốt"])
def test_negated_or_absent_fever_has_no_flag(text):
    assert symptom_flags.check(text, ["sot"], 48, None, 24) == []


def test_drug_name_alone_is_not_a_fever_flag():
    assert symptom_flags.check("bé 2 tuổi uống hapacol bao nhiêu", ["sot"], None, None, 24) == []


def test_under_3_months_is_left_to_red_flags_and_unknown_duration_never_guessed():
    assert symptom_flags.check("bé 2 tháng sốt", ["sot"], 72, None, 2) == []
    assert [f.code for f in symptom_flags.check("bé sốt", ["sot"], None, None, None)] == ["fever_present"]


def test_rule_with_unmet_or_unknown_dependency_is_off():
    r = (rule(min_temperature_c=39),)
    assert symptom_flags.check("bé sốt", ["sot"], None, None, 24, r) == []
    assert symptom_flags.check("bé sốt 38", ["sot"], None, 38, 24, r) == []
    assert len(symptom_flags.check("bé sốt 39", ["sot"], None, 39, 24, r)) == 1


def test_invalid_severity_is_ignored():
    assert symptom_flags.check("bé sốt", ["sot"], 99, None, 24, (rule(severity="critical"),)) == []


# --- graph ------------------------------------------------------------------------------------------------------

async def test_fever_gives_yellow_flag_and_still_answers():
    r = await run_chat("Bé 2 tuổi sốt 38,5 độ", graph=graph())
    assert r["type"] == "answer" and r["alert_level"] == "warning" and codes(r) == ["fever_present"]
    assert "Cho bé uống nhiều nước." in r["message"]
    assert {"NGUON-SOT"} <= set(r["sources"]) and len(r["sources"]) == 2


async def test_prolonged_fever_adds_second_yellow_flag():
    r = await run_chat("Bé 2 tuổi sốt 39 độ 3 ngày rồi", graph=graph())
    assert r["type"] == "answer" and r["alert_level"] == "warning"
    assert codes(r) == ["fever_present", "fever_prolonged"]
    assert any("khám" in f["advice"] for f in r["flags"])


async def test_under_3_months_is_still_emergency_not_warning():
    r = await run_chat("Bé 2 tháng sốt 38 độ", graph=graph())
    assert r["type"] == "emergency" and [x["code"] for x in r["reasons"]] == ["fever_under_3m"]
    assert "flags" not in r and "alert_level" not in r


async def test_red_beats_yellow():
    r = await run_chat("Bé 2 tuổi sốt 3 ngày, giờ co giật", graph=graph())
    assert r["type"] == "emergency" and "seizure" in [x["code"] for x in r["reasons"]]
    assert "fever_prolonged" not in [x["code"] for x in r["reasons"]]


@pytest.mark.parametrize("text", ["Bé 2 tuổi hết sốt 2 ngày rồi, giờ ho nhiều", "Bé 2 tuổi không sốt, chỉ sổ mũi"])
async def test_no_fever_no_flag(text):
    r = await run_chat(text, graph=graph())
    assert r["type"] == "answer" and r["alert_level"] == "none" and r["flags"] == []


async def test_expert_can_make_prolonged_fever_an_emergency_via_data_only():
    rules = (rule("fever_present"), rule("fever_prolonged", severity="emergency", min_duration_hours=48))
    r = await run_chat("Bé 2 tuổi sốt 39 độ 3 ngày rồi", graph=graph(rules))
    assert r["type"] == "emergency" and [x["code"] for x in r["reasons"]] == ["fever_prolonged"]
    assert r["call"] == "115"
    # chưa đủ thời lượng => vẫn chỉ là cờ vàng
    r = await run_chat("Bé 2 tuổi sốt 39 độ 1 ngày", graph=graph(rules))
    assert r["type"] == "answer" and codes(r) == ["fever_present"]


async def test_emergency_rule_runs_before_dosage_guard():
    rules = (rule("fever_prolonged", severity="emergency", min_duration_hours=48),)
    r = await run_chat("Bé 2 tuổi sốt 3 ngày rồi, uống mấy ml hapacol?", graph=graph(rules))
    assert r["type"] == "emergency"


async def test_dosage_blocked_keeps_yellow_flags():
    r = await run_chat("Bé 2 tuổi sốt 39 độ uống mấy ml hapacol?", graph=graph())
    assert r["type"] == "dosage_blocked" and r["alert_level"] == "warning" and codes(r) == ["fever_present"]
    assert [c["id"] for c in r["care_cards"]] == ["sot"]


async def test_no_dose_leaks_through_flag_text():
    rules = (rule("fever_present") | {"advice": "Cho bé uống 5 ml mỗi 6 giờ.", "reason": "Sốt 2 viên"},)
    r = await run_chat("Bé 2 tuổi sốt 38,5 độ", graph=graph(rules))
    blob = " ".join(f["advice"] + f["reason"] for f in r["flags"])
    assert r["alert_level"] == "warning" and not dosage_guard.contains_dose(blob)
    assert dosage_guard.PLACEHOLDER in blob


async def test_yellow_flag_from_follow_up_context():
    r = await run_chat("38,5 độ, sốt 3 ngày rồi", child_age_months=24, graph=graph(), context=["bé bị sốt"])
    assert r["type"] == "answer" and codes(r) == ["fever_present", "fever_prolonged"]


async def test_clarify_has_no_flags():
    r = await run_chat("bé bị sốt, nên làm gì?", graph=graph())
    assert r["type"] == "clarify" and "flags" not in r


async def test_works_without_llm_key_and_with_empty_rules():
    r = await run_chat("Bé 2 tuổi sốt 39 độ 3 ngày", graph=graph(rules=()))
    assert r["type"] == "answer" and r["alert_level"] == "none"
