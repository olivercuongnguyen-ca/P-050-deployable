from datetime import date, timedelta

import yaml

from src.pedisafe import vaccines

SCHEDULE = [
    {"vaccine": "BCG", "dose": 1, "age_days": 0},
    {"vaccine": "5in1", "dose": 1, "age_days": 60},
    {"vaccine": "5in1", "dose": 2, "age_days": 90},
]
BORN = date(2026, 1, 1)


def _by(result, vaccine, dose):
    return next(r for r in result if r["vaccine"] == vaccine and r["dose"] == dose)


def test_done_takes_priority():
    r = vaccines.schedule_status(BORN, {("BCG", 1)}, BORN + timedelta(days=500), SCHEDULE)
    assert _by(r, "BCG", 1)["status"] == "done"


def test_overdue_after_due_date():
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=1), SCHEDULE)
    assert _by(r, "BCG", 1)["status"] == "overdue"


def test_due_today_is_due_soon():
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=60), SCHEDULE)
    d = _by(r, "5in1", 1)
    assert d["status"] == "due_soon" and d["days_until"] == 0


def test_due_soon_within_7_days_inclusive():
    r = vaccines.schedule_status(BORN, {("BCG", 1)}, BORN + timedelta(days=53), SCHEDULE)
    d = _by(r, "5in1", 1)
    assert d["status"] == "due_soon" and d["days_until"] == 7


def test_upcoming_beyond_7_days():
    r = vaccines.schedule_status(BORN, {("BCG", 1)}, BORN + timedelta(days=52), SCHEDULE)
    d = _by(r, "5in1", 1)
    assert d["status"] == "upcoming" and d["days_until"] == 8


def test_due_date_and_order():
    r = vaccines.schedule_status(BORN, set(), BORN, SCHEDULE)
    assert [x["due_date"] for x in r] == sorted(x["due_date"] for x in r)
    assert _by(r, "5in1", 2)["due_date"] == BORN + timedelta(days=90)


def test_notifications_only_due_soon_and_overdue():
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=55), SCHEDULE)
    n = vaccines.notifications(r)
    assert {x["status"] for x in n} <= {"due_soon", "overdue"}
    assert {(x["vaccine"], x["dose"]) for x in n} == {("BCG", 1), ("5in1", 1)}


def test_loads_default_schedule_file():
    sched = vaccines.load_schedule()
    assert sched and all({"vaccine", "dose", "age_days"} <= set(s) for s in sched)
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=30))
    assert len(r) == len(sched)


# --- Lịch theo TT 52/2025/TT-BYT Điều 1 (WS3) ---

def _sched():
    return {(s["vaccine"], s["dose"]): s for s in vaccines.load_schedule()}


def test_schedule_covers_12_tcmr_diseases_all_required():
    sched = vaccines.load_schedule()
    assert len(sched) == 21 and len({(s["vaccine"], s["dose"]) for s in sched}) == 21
    assert all(s["program"] == "tcmr" and s["required"] is True and s["verified"] is False for s in sched)
    assert all(s["source"].startswith("TT 52/2025/TT-BYT") for s in sched)
    protects = " ".join(s["protects_against"].lower() for s in sched)
    for disease in ["lao", "viêm gan b", "bạch hầu", "ho gà", "uốn ván", "bại liệt", "hib", "sởi", "rubella",
                    "viêm não nhật bản", "rota", "phế cầu"]:
        assert disease in protects, disease


def test_key_ages_from_tt52():
    s = _sched()
    assert s["Bại liệt tiêm (IPV)", 1]["age_days"] == 150 and s["Bại liệt tiêm (IPV)", 2]["age_days"] == 270
    assert s["Viêm não Nhật Bản", 1]["age_days"] == 365 and s["Viêm não Nhật Bản", 3]["age_days"] == 730
    assert [s["Bại liệt uống (OPV)", d]["age_days"] for d in (1, 2, 3)] == [60, 90, 120]
    assert [s["Rota (uống)", d]["age_days"] for d in (1, 2)] == [60, 90]
    assert [s["Phế cầu (PCV)", d]["age_days"] for d in (1, 2)] == [60, 120]
    assert s["Sởi – Rubella (MR)", 1]["age_days"] == 547
    assert s["DPT nhắc lại (bạch hầu - ho gà - uốn ván)", 1]["age_days"] == 547
    assert s["Td nhắc lại (bạch hầu - uốn ván)", 2]["age_days"] == 2555
    assert s["Phế cầu (PCV)", 1]["rollout"] == "phased"


def test_legacy_vaccine_keys_unchanged():
    """Bảng vaccinations lưu theo (tên, mũi): đổi tên/tuổi các mũi cũ sẽ làm mồ côi dữ liệu."""
    s = _sched()
    legacy = {("BCG (lao)", 1): 0, ("Viêm gan B sơ sinh", 1): 0, ("DPT-VGB-Hib (5 trong 1)", 1): 60,
              ("DPT-VGB-Hib (5 trong 1)", 2): 90, ("DPT-VGB-Hib (5 trong 1)", 3): 120,
              ("Bại liệt uống (OPV)", 1): 60, ("Sởi", 1): 270}
    for key, age in legacy.items():
        assert s[key]["age_days"] == age, key


def test_hpv_required_but_has_no_schedule_and_never_notifies():
    pending = vaccines.load_required_pending()
    assert [p["vaccine"] for p in pending] == ["HPV"] and pending[0]["required"] is True
    assert "age_days" not in pending[0] and "TT 13/2026" in pending[0]["source"]
    assert all("HPV" not in s["vaccine"] for s in vaccines.load_schedule())
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=4000))
    assert all("HPV" not in x["vaccine"] for x in vaccines.notifications(r))


def test_optional_vaccines_are_reference_only():
    opt = vaccines.load_optional()
    assert {o["name"] for o in opt} >= {"Vắc xin 6 trong 1", "Sởi – Quai bị – Rubella (MMR)", "Thủy đậu", "Cúm mùa",
                                        "Não mô cầu", "Viêm gan A"}
    assert all(o["program"] == "dich_vu" and o["required"] is False and "age_days" not in o for o in opt)
    assert all("Tự nguyện, có phí" in o["note"] for o in opt)
    kb_ids = {c["chunk_id"] for c in yaml.safe_load((vaccines.SCHEDULE_PATH.parent / "vaccine_kb.yaml").read_text("utf-8"))["chunks"]}
    assert all(o["kb_chunk_id"] in kb_ids for o in opt)
    # Không lọt vào lịch có ngày → không bao giờ quá hạn / thông báo.
    names = {s["vaccine"] for s in vaccines.load_schedule()}
    assert not names & {o["name"] for o in opt}
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=5000))
    assert {x["vaccine"] for x in r} == names


def test_past_catch_up_flag():
    def row(days, vaccine="BCG (lao)", dose=1, given=()):
        r = vaccines.schedule_status(BORN, set(given), BORN + timedelta(days=days))
        return next(x for x in r if x["vaccine"] == vaccine and x["dose"] == dose)

    assert row(300)["status"] == "overdue" and row(300)["past_catch_up"] is False
    assert row(365)["past_catch_up"] is True  # đã đủ 12 tháng
    assert row(500, given={("BCG (lao)", 1)})["past_catch_up"] is False  # đã tiêm
    assert row(120, "Rota (uống)", 2)["past_catch_up"] is False and row(190, "Rota (uống)", 2)["past_catch_up"] is True
    assert row(600, "Sởi", 1)["status"] == "overdue" and row(600, "Sởi", 1)["past_catch_up"] is False  # không có mốc
    assert row(10, "Viêm gan B sơ sinh", 1)["past_catch_up"] is False and row(40, "Viêm gan B sơ sinh", 1)["past_catch_up"] is True


def test_status_rows_carry_program_fields():
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=100))
    pcv = next(x for x in r if x["vaccine"] == "Phế cầu (PCV)" and x["dose"] == 1)
    assert pcv["program"] == "tcmr" and pcv["required"] is True and pcv["rollout"] == "phased"
    assert pcv["catch_up_before_age_days"] == 1825 and pcv["note"]
