import pytest

from src.agents.graph import build_chat_graph, run_chat
from src.pedisafe import dosage_guard, status
from src.pedisafe.intents import smalltalk, stats_intents
from src.services.llm import MockPediLLM


@pytest.mark.parametrize("text,expected", [
    ("xin chào", "greeting"), ("Chào bạn!", "greeting"), ("hello", "greeting"), ("cảm ơn", "thanks"), ("Cảm ơn bạn nhiều", "thanks"),
    ("chào bác sĩ, bé nhà em bị sốt", None), ("bé sốt", None),
])
def test_smalltalk(text, expected):
    assert smalltalk(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("Cân nặng của bé có bình thường không?", {"growth"}),
    ("bé tăng cân như vậy có ổn không", {"growth"}),
    ("bé phát triển thế nào rồi", {"growth"}),
    ("bé đã tiêm đủ chưa?", {"vaccine"}),
    ("mũi tiêm tiếp theo là khi nào", {"vaccine"}),
    ("bé có quá hạn mũi nào không", {"vaccine"}),
    ("mọi thứ của bé có ổn không?", {"growth", "height_if_any", "vaccine"}),
    ("bé cao bao nhiêu thì bình thường?", {"height"}),
    ("chiều cao của bé có ổn không", {"height"}),
    ("bé bị sốt", set()), ("bé ho nhiều", set()), ("xin chào", set()),
])
def test_stats_intents(text, expected):
    assert stats_intents(text) == expected


def _ctx(points, flags, vaccines, today="2026-11-21", birth="2025-09-21"):
    return {"name": "Bé Bảo", "sex": "boys", "birth_date": birth, "today": today,
            "growth": {"points": points, "flags": flags}, "vaccines": vaccines}


def _vac(status_, dose=1, disease="Sởi", days=10, due="2026-12-01"):
    return {"vaccine": "x", "dose": dose, "status": status_, "disease_short": disease, "days_until": days, "due_date": due}


def test_growth_ok_and_no_percentile_jargon():
    ctx = _ctx([{"age_days": 400, "weight_kg": 9.5, "z": 0.1, "percentile": 54}], [], [])
    sec = status.growth_section(ctx)
    text = " ".join(sec["lines"])
    assert sec["tone"] == "ok" and "9,5 kg" in text and "bình thường" in sec["headline"]
    assert "bách phân vị" not in text.lower() and "trong 100" not in text
    assert "Mới có 1 số đo" in text


def test_growth_faltering_and_alert_tones():
    pts = [{"age_days": 330, "weight_kg": 8.9, "z": -0.5, "percentile": 30}, {"age_days": 426, "weight_kg": 8.9, "z": -1.4, "percentile": 8}]
    assert status.growth_section(_ctx(pts, ["faltering"], []))["tone"] == "watch"
    alert = status.growth_section(_ctx(pts, ["underweight", "faltering"], []))
    assert alert["tone"] == "alert" and "bác sĩ nhi" in " ".join(alert["lines"])


def test_growth_empty_and_stale():
    empty = status.growth_section(_ctx([], [], []))
    assert empty["tone"] == "info" and "Chưa có số đo" in empty["lines"][0]
    stale = status.growth_section(_ctx([{"age_days": 100, "weight_kg": 6.0, "z": 0, "percentile": 50}], [], []))
    assert "Nên cân lại" in " ".join(stale["lines"])


def test_vaccine_sections():
    overdue = status.vaccine_section(_ctx([], [], [_vac("overdue", days=-30), _vac("done", disease="Lao")]))
    assert overdue["tone"] == "alert" and "quá hạn 1 mũi" in overdue["headline"] and "1/2" in " ".join(overdue["lines"])
    soon = status.vaccine_section(_ctx([], [], [_vac("due_soon", days=3, due="2026-11-24")]))
    assert soon["tone"] == "watch" and "Còn 3 ngày nữa (24/11)" in " ".join(soon["lines"])
    fine = status.vaccine_section(_ctx([], [], [_vac("done"), _vac("upcoming", days=90)]))
    assert fine["tone"] == "ok" and "chỉ gồm một số mũi chính" in " ".join(fine["lines"])


def _graph():
    return build_chat_graph(llm=MockPediLLM(), cards=())


async def test_pipeline_child_status_uses_childs_own_data():
    pts = [{"age_days": 330, "weight_kg": 8.9, "z": -0.5, "percentile": 30}, {"age_days": 426, "weight_kg": 8.9, "z": -1.4, "percentile": 8}]
    ctx = _ctx(pts, ["faltering"], [_vac("overdue", days=-20)])
    r = await run_chat("Cân nặng của bé có bình thường không?", 14, graph=_graph(), child_ctx=ctx)
    assert r["type"] == "child_status" and r["tone"] == "watch"
    assert [s["heading"] for s in r["sections"]] == ["Cân nặng"] and r["sections"][0]["link"]["href"] == "/growth"
    both = await run_chat("mọi thứ của bé ổn không?", 14, graph=_graph(), child_ctx=ctx)
    assert [s["heading"] for s in both["sections"]] == ["Cân nặng", "Tiêm chủng"] and both["tone"] == "alert"
    assert r["disclaimer"]
    blob = " ".join(line for s in both["sections"] for line in s["lines"])
    assert not dosage_guard.contains_dose(blob)


async def test_status_question_without_a_selected_child_asks_which_child():
    r = await run_chat("bé đã tiêm đủ chưa?", graph=_graph())
    assert r["type"] == "clarify" and r["reason"] == "need_child"


async def test_symptom_with_vaccine_word_is_a_symptom_question_not_status():
    r = await run_chat("bé sốt 39 độ sau khi tiêm, làm gì?", 14, graph=_graph(), child_ctx=_ctx([], [], []))
    assert r["type"] == "answer"


async def test_greeting_and_thanks():
    hi = await run_chat("xin chào", graph=_graph())
    assert hi["type"] == "clarify" and hi["reason"] == "greeting" and len(hi["options"]) >= 5
    thanks = await run_chat("cảm ơn", graph=_graph())
    assert thanks["reason"] == "thanks" and thanks["options"] == []


async def test_red_flag_beats_status_and_clarify():
    r = await run_chat("bé 2 tháng sốt 38,5 độ, cân nặng có bình thường không?", graph=_graph(), child_ctx=_ctx([], [], []))
    assert r["type"] == "emergency"


def test_height_section_never_claims_normal_or_abnormal():
    none = status.height_section({"name": "Bé Bảo", "birth_date": "2025-09-21", "heights": []})
    assert none["tone"] == "info" and "Chưa có số đo chiều cao" in none["lines"][0]
    two = status.height_section({"name": "Bé Bảo", "birth_date": "2025-09-21",
                                 "heights": [{"age_days": 300, "height_cm": 70.0}, {"age_days": 420, "height_cm": 76.5}]})
    text = " ".join(two["lines"])
    assert "76,5 cm" in text and "Cao thêm 6,5 cm" in text and "chưa đánh giá chiều cao theo chuẩn WHO" in text
    assert "bình thường" not in text.lower() and two["tone"] == "info"


async def test_pipeline_height_question_and_everything_question():
    ctx = _ctx([{"age_days": 400, "weight_kg": 9.5, "z": 0.1, "percentile": 54}], [], [_vac("done")])
    ctx["heights"] = []
    r = await run_chat("chiều cao của bé có bình thường không?", 14, graph=_graph(), child_ctx=ctx)
    assert [s["heading"] for s in r["sections"]] == ["Chiều cao"]
    every = await run_chat("mọi thứ của bé ổn không?", 14, graph=_graph(), child_ctx=ctx)
    assert [s["heading"] for s in every["sections"]] == ["Cân nặng", "Tiêm chủng"]  # chưa có chiều cao: không thêm mục trống
    ctx["heights"] = [{"age_days": 420, "height_cm": 76.5}]
    every2 = await run_chat("mọi thứ của bé ổn không?", 14, graph=_graph(), child_ctx=ctx)
    assert [s["heading"] for s in every2["sections"]] == ["Cân nặng", "Chiều cao", "Tiêm chủng"]
