from datetime import date

import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from src.agents.graph import build_chat_graph
from src.api import pedisafe_routes
from src.main import app
from src.pedisafe import cases
from src.pedisafe import db as pdb
from src.services.llm import MockPediLLM
from tests.auth import PARENT, PARENT_TOKEN, DemoAuth

TODAY = date(2026, 11, 21)
T = {"today": TODAY.isoformat()}


@pytest_asyncio.fixture
async def api(tmp_path):
    path = tmp_path / "doc.db"
    conn = pdb.connect(path)
    pdb.init_db(conn)
    pdb.seed_demo(conn, TODAY)
    conn.close()

    def _db():
        c = pdb.connect(path)
        try:
            yield c
        finally:
            c.close()

    app.dependency_overrides[pedisafe_routes.get_db] = _db
    app.dependency_overrides[pedisafe_routes.get_graph] = lambda: build_chat_graph(llm=MockPediLLM())
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test", auth=DemoAuth()) as ac:
        ac.db_path = path  # type: ignore[attr-defined]
        yield ac
    app.dependency_overrides.clear()


async def _chat(api, message, child_id=1, context=None):
    return (await api.post("/chat", json={"message": message, "child_id": child_id, "today": TODAY.isoformat(),
                                          "context": context or []})).json()


async def test_single_doctor_profile(api):
    p = (await api.get("/doctor/profile")).json()
    assert p["name"] == cases.DOCTOR["name"] and p["demo"] is True and p["online"] is True


async def test_backfill_creates_growth_warning_for_flagged_child_only(api):
    conn = pdb.connect(api.db_path)
    assert cases.backfill_growth_cases(conn, TODAY) == 1  # Bé Bảo (chững cân)
    assert cases.backfill_growth_cases(conn, TODAY) == 0  # idempotent
    conn.close()
    items = (await api.get("/cases")).json()["items"]
    assert [(c["child"]["id"], c["severity"], c["source"]) for c in items] == [(2, "warning", "growth")]
    assert "Chững cân" in items[0]["reasons"][0] and items[0]["status"] == "new"


async def test_emergency_chat_creates_case_and_links_it(api):
    r = await _chat(api, "bé 2 tháng sốt 38,5 độ, bú kém")
    assert r["type"] == "emergency" and r["case_id"] and r["doctor_name"] == cases.DOCTOR["name"]
    case = (await api.get(f"/cases/{r['case_id']}")).json()
    assert case["severity"] == "emergency" and case["source"] == "chat" and case["status"] == "new"
    assert "bú kém" in case["parent_message"] and case["reasons"]
    assert case["child"]["id"] == 1 and case["child"]["age_days"] == 55


async def test_yellow_flag_chat_creates_no_case(api):
    before = len((await api.get("/cases")).json()["items"])
    r = await _chat(api, "bé sốt 39 độ 3 ngày rồi", child_id=2)
    assert r["type"] == "answer" and r["alert_level"] == "warning"
    assert [f["code"] for f in r["flags"]] == ["fever_present", "fever_prolonged"]
    assert len((await api.get("/cases")).json()["items"]) == before  # cờ vàng không tạo ca (GR-A7)


async def test_same_emergency_message_is_not_duplicated(api):
    a = await _chat(api, "bé 2 tháng sốt 38,5 độ")
    b = await _chat(api, "bé 2 tháng sốt 38,5 độ")
    assert a["case_id"] == b["case_id"]
    c = await _chat(api, "bé co giật")
    assert c["case_id"] != a["case_id"]
    assert len((await api.get("/cases")).json()["items"]) == 2


async def test_emergency_without_a_child_has_no_case(api):
    r = (await api.post("/chat", json={"message": "bé co giật"})).json()
    assert r["type"] == "emergency" and r["case_id"] is None and r["doctor_name"] is None


async def test_non_emergency_chat_creates_no_case(api):
    await _chat(api, "bé 8 tháng sổ mũi nên làm gì?", child_id=2)
    await _chat(api, "bé sốt 39 độ uống mấy ml hapacol?", child_id=2)
    assert (await api.get("/cases")).json()["items"] == []


async def test_measurement_with_warning_flag_notifies_doctor(api):
    ok = await api.post("/children/3/measurements", params=T, json={"weight_kg": 14.2})
    assert ok.json()["case_id"] is None
    low = await api.post("/children/3/measurements", params={"today": "2026-12-21"}, json={"weight_kg": 8.0})
    body = low.json()
    assert body["case_id"] and "underweight" in [f["code"] for f in body["flags"]]
    case = (await api.get(f"/cases/{body['case_id']}")).json()
    assert case["severity"] == "warning" and case["child"]["id"] == 3 and case["latest_weight_kg"] == 8.0
    again = await api.post("/children/3/measurements", params={"today": "2026-12-21"}, json={"weight_kg": 8.0})
    assert again.json()["case_id"] == body["case_id"]  # cùng bé, cùng cờ, cùng ngày đo: không tạo trùng


async def test_doctor_seen_then_reply_flow_visible_to_parent(api):
    case_id = (await _chat(api, "bé co giật"))["case_id"]
    seen = (await api.post(f"/cases/{case_id}/seen")).json()
    assert seen["status"] == "seen"
    assert (await api.post(f"/cases/{case_id}/seen")).json()["status"] == "seen"  # idempotent
    done = (await api.post(f"/cases/{case_id}/reply", json={"message": "  Đưa bé đến cơ sở y tế gần nhất ngay.  "})).json()
    assert done["status"] == "replied" and done["doctor_reply"] == "Đưa bé đến cơ sở y tế gần nhất ngay." and done["replied_at"]

    parent = (await api.get("/children/1/cases")).json()
    assert parent["doctor"]["name"] == cases.DOCTOR["name"]
    assert parent["items"][0]["doctor_reply"].startswith("Đưa bé") and parent["items"][0]["status"] == "replied"
    assert (await api.get("/children/2/cases")).json()["items"] == []


async def test_counts_and_ordering(api):
    conn = pdb.connect(api.db_path)
    cases.backfill_growth_cases(conn, TODAY)
    conn.close()
    e = (await _chat(api, "bé co giật"))["case_id"]
    data = (await api.get("/cases")).json()
    assert data["items"][0]["id"] == e  # mới nhất trước
    assert data["counts"] == {"new": 2, "emergency_open": 1, "warning_open": 1, "replied": 0}
    await api.post(f"/cases/{e}/seen")
    await api.post(f"/cases/{e}/reply", json={"message": "ok"})
    assert (await api.get("/cases")).json()["counts"] == {"new": 1, "emergency_open": 0, "warning_open": 1, "replied": 1}


async def test_validation_and_404(api):
    assert (await api.get("/cases/99")).status_code == 404
    assert (await api.post("/cases/99/seen")).status_code == 404
    assert (await api.post("/cases/99/reply", json={"message": "x"})).status_code == 404
    case_id = (await _chat(api, "bé co giật"))["case_id"]
    assert (await api.post(f"/cases/{case_id}/reply", json={"message": ""})).status_code == 422
    assert (await api.post(f"/cases/{case_id}/reply", json={"message": "   "})).status_code == 422
    assert (await api.get("/children/99/cases")).status_code == 404


# --- Gate 03: xác thực + cổng duyệt của bác sĩ (RT-005, RT-007, RT-002) ---------------------------------

async def test_doctor_endpoints_require_doctor_token(api):
    case_id = (await _chat(api, "bé co giật"))["case_id"]
    for headers in ({"Authorization": ""}, {"Authorization": "Bearer forged.invalid.token"}, PARENT):
        assert (await api.get("/cases", headers=headers)).status_code == 401
        assert (await api.get(f"/cases/{case_id}", headers=headers)).status_code == 401
        assert (await api.post(f"/cases/{case_id}/seen", headers=headers)).status_code == 401
        r = await api.post(f"/cases/{case_id}/reply", json={"message": "giả mạo"}, headers=headers)
        assert r.status_code == 401
    assert (await api.get(f"/cases/{case_id}")).json()["status"] == "new"  # không ai đổi được gì


async def test_reply_to_unreviewed_case_is_refused_without_side_effect(api):
    case_id = (await _chat(api, "bé co giật"))["case_id"]
    r = await api.post(f"/cases/{case_id}/reply", json={"message": "Chỉ định gửi thẳng khi chưa xem"})
    assert r.status_code == 409
    item = (await api.get("/children/1/cases")).json()["items"][0]
    assert item["status"] == "new" and item["doctor_reply"] is None


async def test_reply_sql_gate_refuses_new_case(api):
    case_id = (await _chat(api, "bé co giật"))["case_id"]
    conn = pdb.connect(api.db_path)
    assert cases.reply(conn, case_id, "x") is None
    assert cases.get_case(conn, case_id)["doctor_reply"] is None
    conn.close()


async def test_parent_can_follow_own_case_only(api):
    case_id = (await _chat(api, "bé co giật"))["case_id"]
    assert (await api.get(f"/children/1/cases/{case_id}")).json()["status"] == "new"
    assert (await api.get(f"/children/2/cases/{case_id}")).status_code == 404  # ca không thuộc bé 2
    assert (await api.get(f"/children/1/cases/{case_id}", headers={"Authorization": ""})).status_code == 401


async def test_other_family_cannot_read_or_write_our_children(api, monkeypatch):
    from src.config import get_settings

    monkeypatch.setattr(get_settings(), "pedisafe_parent_tokens", f"{PARENT_TOKEN}:demo,other-token:other")
    other = {"Authorization": "Bearer other-token"}
    assert (await api.get("/children", params=T, headers=other)).json() == []
    for path in ("/children/1/cases", "/children/1/vaccines", "/children/1/growth-chart", "/children/1/measurements"):
        assert (await api.get(path, params=T, headers=other)).status_code == 404, path
    assert (await api.post("/children/2/measurements", params=T, json={"weight_kg": 9.4}, headers=other)).status_code == 404
    r = await api.post("/chat", json={"message": "bé sốt", "child_id": 1, "today": TODAY.isoformat()}, headers=other)
    assert r.status_code == 404
    assert (await api.get("/notifications", params=T, headers=other)).json()["items"] == []
    assert (await api.get("/children/1/cases")).status_code == 200  # gia đình demo vẫn xem được


async def test_parent_endpoints_require_token(api):
    for path in ("/children", "/children/1/cases", "/notifications"):
        assert (await api.get(path, params=T, headers={"Authorization": "Bearer forged"})).status_code == 401
    r = await api.post("/chat", json={"message": "bé sốt"}, headers={"Authorization": ""})
    assert r.status_code == 401


async def test_child_added_by_one_family_is_invisible_to_another(api, monkeypatch):
    from src.config import get_settings

    monkeypatch.setattr(get_settings(), "pedisafe_parent_tokens", f"{PARENT_TOKEN}:demo,other-token:other")
    other = {"Authorization": "Bearer other-token"}
    body = {"name": "Bé Mới", "sex": "girls", "birth_date": "2026-09-01"}
    new_id = (await api.post("/children", params=T, json=body, headers=other)).json()["id"]
    assert [c["id"] for c in (await api.get("/children", params=T, headers=other)).json()] == [new_id]
    assert new_id not in [c["id"] for c in (await api.get("/children", params=T)).json()]  # gia đình demo không thấy
    assert (await api.get(f"/children/{new_id}/vaccines", params=T)).status_code == 404
