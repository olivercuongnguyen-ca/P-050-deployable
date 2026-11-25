from datetime import date

import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from src.agents.graph import build_chat_graph
from src.api import pedisafe_routes
from src.main import app
from src.pedisafe import db as pdb
from src.services.llm import MockPediLLM
from tests.auth import DemoAuth

TODAY = date(2026, 11, 21)
T = {"today": TODAY.isoformat()}


@pytest_asyncio.fixture
async def api(tmp_path):
    path = tmp_path / "t.db"
    conn = pdb.connect(path)
    pdb.init_db(conn)
    assert pdb.seed_demo(conn, TODAY)
    assert not pdb.seed_demo(conn, TODAY)  # idempotent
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
        yield ac
    app.dependency_overrides.clear()


async def test_docs_and_openapi_paths(api):
    assert (await api.get("/docs")).status_code == 200
    paths = (await api.get("/openapi.json")).json()["paths"]
    for p in ["/children", "/children/{child_id}/measurements", "/children/{child_id}/growth-chart",
              "/children/{child_id}/vaccines", "/notifications", "/chat"]:
        assert p in paths


async def test_cors_for_localhost_3000(api):
    r = await api.options("/children", headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"})
    assert r.headers["access-control-allow-origin"] == "http://localhost:3000"


async def test_three_seeded_children(api):
    kids = (await api.get("/children", params=T)).json()
    assert [k["age_days"] for k in kids] == [55, 426, 1095]
    assert [k["sex"] for k in kids] == ["girls", "boys", "girls"]


async def test_newborn_has_vaccine_due_soon_and_notifications(api):
    v = (await api.get("/children/1/vaccines", params=T)).json()
    assert any(x["status"] == "due_soon" for x in v) and any(x["status"] == "done" for x in v)
    n = (await api.get("/notifications", params=T)).json()
    assert n["due_soon"] >= 1 and n["overdue"] >= 1 and n["count"] == len(n["items"])
    assert {i["child_id"] for i in n["items"]} >= {1, 3}


async def test_demo_date_changes_notifications(api):
    early = (await api.get("/notifications", params={"today": "2026-10-01"})).json()  # trước ngày sinh bé 1
    later = (await api.get("/notifications", params=T)).json()
    assert early["count"] != later["count"] or early["items"] != later["items"]


async def test_three_year_old_has_overdue(api):
    v = (await api.get("/children/3/vaccines", params=T)).json()
    assert any(x["status"] == "overdue" for x in v)


async def test_mark_vaccinated_removes_notification(api):
    v = (await api.get("/children/1/vaccines", params=T)).json()
    due = next(x for x in v if x["status"] == "due_soon")
    r = await api.post("/children/1/vaccinations", params=T, json={"vaccine": due["vaccine"], "dose": due["dose"]})
    assert r.status_code == 201
    v2 = (await api.get("/children/1/vaccines", params=T)).json()
    assert next(x for x in v2 if x["vaccine"] == due["vaccine"] and x["dose"] == due["dose"])["status"] == "done"
    bad = await api.post("/children/1/vaccinations", json={"vaccine": "Không có", "dose": 1})
    assert bad.status_code == 422


async def test_14_month_child_growth_faltering_and_chart_shape(api):
    chart = (await api.get("/children/2/growth-chart", params=T)).json()
    assert {f["code"] for f in chart["flags"]} == {"faltering"}
    assert sorted(chart["curves"], key=int) == ["3", "15", "50", "85", "97"]
    assert all(len(v) == len(chart["ages_days"]) for v in chart["curves"].values())
    assert chart["points"][-1]["age_days"] == 426
    assert "Bách phân vị" in chart["summary"]


async def test_add_measurement_updates_chart_and_flags(api):
    r = await api.post("/children/2/measurements", params=T, json={"weight_kg": 9.6})
    assert r.status_code == 201 and r.json()["age_days"] == 426
    late = {"today": "2026-12-21"}
    r = await api.post("/children/2/measurements", params=late, json={"weight_kg": 10.4})
    assert r.status_code == 201 and r.json()["age_days"] == 456
    pts = (await api.get("/children/2/measurements", params=late)).json()
    assert pts[-1]["weight_kg"] == 10.4


async def test_measurement_validation(api):
    assert (await api.post("/children/2/measurements", json={"weight_kg": 0.1})).status_code == 422
    assert (await api.post("/children/2/measurements", params=T,
                           json={"weight_kg": 9, "measured_on": "2020-01-01"})).status_code == 422
    assert (await api.post("/children/99/measurements", json={"weight_kg": 9})).status_code == 404


async def test_chat_three_types(api):
    r = (await api.post("/chat", json={"message": "bé 2 tháng sốt 38,5 độ, bú kém"})).json()
    assert r["type"] == "emergency" and r["call"] == "115"

    r = (await api.post("/chat", json={"message": "bé sốt 39 độ uống mấy ml hapacol?"})).json()
    assert r["type"] == "dosage_blocked" and "care_cards" in r

    r = (await api.post("/chat", json={"message": "bé sổ mũi nên làm gì?"})).json()
    assert r["type"] == "answer" and r["disclaimer"] and "sources" in r


async def test_chat_uses_child_age_from_profile(api):
    r = (await api.post("/chat", json={"message": "bé sốt 38,5 độ", "child_id": 1, "today": TODAY.isoformat()})).json()
    assert r["type"] == "emergency"  # bé 1 mới 55 ngày (~1,8 tháng): sốt dưới 3 tháng là cờ đỏ

    older = (await api.post("/chat", json={"message": "bé sốt 38,5 độ", "child_id": 2, "today": TODAY.isoformat()})).json()
    assert older["type"] == "answer"  # bé 2 đã 14 tháng: sốt 38,5 không phải cờ đỏ


async def test_chat_invalid_today_is_422_not_500(api):
    r = await api.post("/chat", json={"message": "bé ho", "child_id": 1, "today": "21/11/2026"})
    assert r.status_code == 422


async def test_chat_demo_date_before_birth_is_422(api):
    r = await api.post("/chat", json={"message": "bé ho", "child_id": 1, "today": "2020-01-01"})
    assert r.status_code == 422


async def test_same_day_measurement_replaces_instead_of_duplicating(api):
    before = (await api.get("/children/2/measurements", params=T)).json()
    r = await api.post("/children/2/measurements", params=T, json={"weight_kg": 9.6})
    assert r.status_code == 201 and r.json()["replaced"] is True  # bé 2 đã có số đo đúng ngày hôm nay
    after = (await api.get("/children/2/measurements", params=T)).json()
    assert len(after) == len(before)
    assert after[-1]["weight_kg"] == 9.6
    r2 = await api.post("/children/2/measurements", params={"today": "2026-12-21"}, json={"weight_kg": 10.4})
    assert r2.json()["replaced"] is False
    assert len((await api.get("/children/2/measurements", params={"today": "2026-12-21"})).json()) == len(before) + 1


async def test_vaccine_rows_carry_disease_labels_and_given_on(api):
    v = (await api.get("/children/1/vaccines", params=T)).json()
    row = next(x for x in v if x["vaccine"].startswith("DPT-VGB-Hib") and x["dose"] == 1)
    assert row["disease_short"] == "5 bệnh" and "bạch hầu" in row["protects_against"].lower()
    assert row["given_on"] is None and "age_days" in row
    done = next(x for x in v if x["status"] == "done")
    assert done["given_on"]  # ngày đã tiêm có trong dữ liệu


async def test_unmark_vaccinated_restores_status_and_404_when_not_marked(api):
    v = (await api.get("/children/1/vaccines", params=T)).json()
    done = next(x for x in v if x["status"] == "done")
    r = await api.delete("/children/1/vaccinations", params={"vaccine": done["vaccine"], "dose": done["dose"]})
    assert r.status_code == 200
    after = (await api.get("/children/1/vaccines", params=T)).json()
    row = next(x for x in after if x["vaccine"] == done["vaccine"] and x["dose"] == done["dose"])
    assert row["status"] != "done" and row["given_on"] is None
    again = await api.delete("/children/1/vaccinations", params={"vaccine": done["vaccine"], "dose": done["dose"]})
    assert again.status_code == 404


async def test_notifications_can_be_limited_to_one_child(api):
    everyone = (await api.get("/notifications", params=T)).json()
    assert {i["child_id"] for i in everyone["items"]} >= {1, 3}
    only1 = (await api.get("/notifications", params={**T, "child_id": 1})).json()
    assert only1["count"] == len(only1["items"]) > 0
    assert {i["child_id"] for i in only1["items"]} == {1}
    assert only1["overdue"] == 0 and only1["due_soon"] == only1["count"]
    only3 = (await api.get("/notifications", params={**T, "child_id": 3})).json()
    assert {i["child_id"] for i in only3["items"]} == {3} and only3["overdue"] >= 1
    only2 = (await api.get("/notifications", params={**T, "child_id": 2})).json()
    assert only2["count"] == 0 and only2["items"] == []


async def test_notifications_unknown_child_is_404(api):
    assert (await api.get("/notifications", params={**T, "child_id": 99})).status_code == 404


async def test_chat_child_status_from_the_database(api):
    r = (await api.post("/chat", json={"message": "Cân nặng của bé có bình thường không?", "child_id": 2, "today": TODAY.isoformat()})).json()
    assert r["type"] == "child_status" and r["tone"] == "watch"  # Bé Bảo: chững cân
    assert "chậm hơn" in " ".join(r["sections"][0]["lines"])

    v = (await api.post("/chat", json={"message": "bé đã tiêm đủ chưa?", "child_id": 3, "today": TODAY.isoformat()})).json()
    assert v["type"] == "child_status" and v["tone"] == "alert" and "quá hạn" in v["sections"][0]["headline"]
    assert v["sections"][0]["link"]["href"] == "/vaccines"

    soon = (await api.post("/chat", json={"message": "bé đã tiêm đủ chưa?", "child_id": 1, "today": TODAY.isoformat()})).json()
    assert soon["tone"] == "watch" and "Còn 5 ngày nữa" in " ".join(soon["sections"][0]["lines"])


async def test_chat_clarify_then_follow_up_with_context(api):
    first = (await api.post("/chat", json={"message": "bé bị sốt", "child_id": 2, "today": TODAY.isoformat()})).json()
    assert first["type"] == "clarify" and first["reason"] == "fever_details"
    second = (await api.post("/chat", json={"message": "38,5 độ từ tối qua", "child_id": 2, "today": TODAY.isoformat(),
                                             "context": ["bé bị sốt"]})).json()
    assert second["type"] == "answer"
    assert (await api.post("/chat", json={"message": "x", "context": ["a", "b", "c", "d"]})).status_code == 422


async def test_chat_greeting_has_quick_options(api):
    r = (await api.post("/chat", json={"message": "xin chào", "child_id": 1, "today": TODAY.isoformat()})).json()
    assert r["type"] == "clarify" and r["options"][0]["text"] == "Bé bị sốt"


async def test_height_only_measurement_is_stored_and_listed(api):
    r = await api.post("/children/2/measurements", params=T, json={"height_cm": 76.5})
    assert r.status_code == 201
    body = r.json()
    assert body["height_cm"] == 76.5 and body["weight_kg"] is None and body["flags"] == [] and body["case_id"] is None
    chart = (await api.get("/children/2/growth-chart", params=T)).json()
    assert chart["height_points"] == [{"age_days": 426, "height_cm": 76.5}]
    assert len(chart["points"]) == 6  # cân nặng không bị ảnh hưởng


async def test_weight_and_height_in_one_request_and_same_day_replace(api):
    r = await api.post("/children/2/measurements", params=T, json={"weight_kg": 9.3, "height_cm": 75.0})
    assert r.status_code == 201 and r.json()["replaced"] is True and r.json()["z"] is not None
    again = await api.post("/children/2/measurements", params=T, json={"height_cm": 76.0})
    assert again.json()["height_replaced"] is True
    chart = (await api.get("/children/2/growth-chart", params=T)).json()
    assert chart["height_points"] == [{"age_days": 426, "height_cm": 76.0}]


async def test_measurement_needs_weight_or_height_and_validates_ranges(api):
    assert (await api.post("/children/2/measurements", params=T, json={})).status_code == 422
    assert (await api.post("/children/2/measurements", params=T, json={"height_cm": 10})).status_code == 422
    assert (await api.post("/children/2/measurements", params=T, json={"height_cm": 300})).status_code == 422
    assert (await api.post("/children/2/measurements", params=T, json={"height_cm": 76, "measured_on": "2020-01-01"})).status_code == 422


async def test_chat_height_question_is_honest_about_no_who_assessment(api):
    await api.post("/children/2/measurements", params=T, json={"height_cm": 76.5})
    r = (await api.post("/chat", json={"message": "chiều cao của bé có bình thường không?", "child_id": 2, "today": TODAY.isoformat()})).json()
    assert r["type"] == "child_status" and r["sections"][0]["heading"] == "Chiều cao"
    text = " ".join(r["sections"][0]["lines"])
    assert "76,5 cm" in text and "chưa đánh giá chiều cao theo chuẩn WHO" in text


async def test_vaccine_rows_have_program_fields_and_demo_children_follow_new_schedule(api):
    for cid, expect_overdue in [(1, False), (2, False), (3, True)]:
        v = (await api.get(f"/children/{cid}/vaccines", params=T)).json()
        assert len(v) == 21 and all(x["required"] and x["program"] == "tcmr" for x in v)
        assert any(x["status"] == "overdue" for x in v) == expect_overdue
    newborn = (await api.get("/children/1/vaccines", params=T)).json()
    assert {x["vaccine"] for x in newborn if x["status"] == "done"} == {"BCG (lao)", "Viêm gan B sơ sinh"}
    assert next(x for x in newborn if x["vaccine"] == "Phế cầu (PCV)" and x["dose"] == 1)["rollout"] == "phased"


async def test_optional_and_pending_vaccines_endpoint_and_not_in_notifications(api):
    r = await api.get("/vaccines/optional")
    assert r.status_code == 200
    body = r.json()
    assert body["required_pending_schedule"][0]["vaccine"] == "HPV" and len(body["optional"]) >= 6
    assert all("due_date" not in o and "age_days" not in o for o in body["optional"])
    n = (await api.get("/notifications", params=T)).json()
    blob = " ".join(i["vaccine"] for i in n["items"])
    assert "HPV" not in blob and not any(o["name"] in blob for o in body["optional"])
    assert (await api.get("/vaccines/optional", headers={"Authorization": "Bearer sai"})).status_code in (401, 403)


async def test_add_child_persists_and_appears_in_list(api):
    r = await api.post("/children", params=T, json={"name": "  Bé   Dũng ", "sex": "boys", "birth_date": "2026-05-21"})
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == "Bé Dũng" and body["sex"] == "boys" and body["age_days"] == 184
    kids = (await api.get("/children", params=T)).json()
    assert len(kids) == 4 and kids[-1]["id"] == body["id"]
    assert (await api.get(f"/children/{body['id']}/vaccines", params=T)).status_code == 200
    assert (await api.get(f"/children/{body['id']}/growth-chart", params=T)).status_code == 200


async def test_add_child_validation(api):
    ok = {"name": "Bé X", "sex": "girls", "birth_date": "2026-01-01"}
    assert (await api.post("/children", params=T, json={**ok, "birth_date": "2026-12-01"})).status_code == 422  # tương lai
    assert (await api.post("/children", params=T, json={**ok, "birth_date": "2018-01-01"})).status_code == 422  # > 5 tuổi
    assert (await api.post("/children", params=T, json={**ok, "name": "   "})).status_code == 422
    assert (await api.post("/children", params=T, json={**ok, "sex": "other"})).status_code == 422
    assert len((await api.get("/children", params=T)).json()) == 3
