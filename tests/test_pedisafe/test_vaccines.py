from datetime import date, timedelta

import pytest

from src.pedisafe import vaccines

SCHEDULE = [
    {"id": "BCG", "vaccine": "BCG", "dose": 1, "age_days": 0},
    {"id": "5in1", "vaccine": "5in1", "dose": 1, "age_days": 60},
    {"id": "5in1", "vaccine": "5in1", "dose": 2, "age_days": 90},
]
BORN = date(2026, 1, 1)


def _by(result, vaccine, dose):
    return next(r for r in result if r["vaccine_id"] == vaccine and r["dose"] == dose)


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
    assert {(x["vaccine_id"], x["dose"]) for x in n} == {("BCG", 1), ("5in1", 1)}


def test_loads_default_schedule_file():
    sched = vaccines.load_schedule()
    assert sched and all({"vaccine", "dose", "age_days"} <= set(s) for s in sched)
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=30))
    assert len(r) == len(sched)


def test_real_schedule_passes_validation_and_ids_are_stable_keys():
    sched = vaccines.load_schedule()
    vaccines.validate_schedule(sched)  # load_schedule already validates; explicit for clarity
    assert len({(s["id"], s["dose"]) for s in sched}) == len(sched)
    assert {s["program"] for s in sched} == {"tcmr", "dich_vu"}
    # ids the demo seed and saved records depend on: renaming them orphans stored vaccinations
    assert {"bcg", "hepb_birth", "dpt_vgb_hib", "opv", "hexavalent", "mmr_priorix", "rabies"} <= {s["id"] for s in sched}


def _valid():
    return [
        {"id": "a", "vaccine": "A", "dose": 1, "age_days": 0, "program": "tcmr", "disease_short": "A", "alternatives": {"g": "x"}},
        {"id": "a", "vaccine": "A", "dose": 2, "age_days": 30, "program": "tcmr", "disease_short": "A", "alternatives": {"g": "x"}},
        {"id": "b", "vaccine": "B", "dose": 1, "age_days": 0, "program": "dich_vu", "disease_short": "B", "alternatives": {"g": "y"}},
        {"id": "c", "vaccine": "C", "dose": 1, "age_days": None, "program": "dich_vu", "disease_short": "C"},
    ]


def test_validate_accepts_a_well_formed_schedule():
    vaccines.validate_schedule(_valid())


@pytest.mark.parametrize("mutate, message", [
    (lambda r: r[0].pop("id"), "thiếu trường"),
    (lambda r: r[0].update(id="Bad Id"), "chữ thường"),
    (lambda r: r[1].update(dose=1), "1..2"),
    (lambda r: r[1].update(dose=3), "1..2"),
    (lambda r: r[1].update(age_days=-5), ">= 0"),
    (lambda r: r[1].update(age_days=None), "cùng là null"),
    (lambda r: r[1].update(age_days=0) or r[0].update(age_days=30), "tăng dần"),
    (lambda r: r[0].update(program="free"), "program"),
    (lambda r: r[1].update(vaccine="A2"), "cùng vaccine"),
    (lambda r: r[1].update(alternatives={"g": "z"}), "cùng alternatives"),
    (lambda r: r[2].update(vaccine="A"), "trùng với id"),
    (lambda r: r[2].pop("alternatives"), "chỉ có 1 phương án"),
    (lambda r: r[3].update(disease_short=" "), "trống"),
])
def test_validate_rejects_malformed_schedule(mutate, message):
    rows = _valid()
    mutate(rows)
    with pytest.raises(vaccines.ScheduleError, match=message):
        vaccines.validate_schedule(rows)


def test_load_schedule_fails_fast_on_a_bad_file(tmp_path):
    bad = tmp_path / "schedule.json"
    bad.write_text('{"schedule": [{"id": "a", "vaccine": "A", "dose": 2, "age_days": 0, "program": "tcmr", "disease_short": "A"}]}')
    with pytest.raises(vaccines.ScheduleError):
        vaccines.load_schedule(bad)

ALT = [
    {"id": "5in1", "vaccine": "5in1", "dose": 1, "age_days": 60, "program": "tcmr", "alternatives": {"6in1": "tcmr"}},
    {"id": "OPV", "vaccine": "OPV", "dose": 1, "age_days": 60, "program": "tcmr", "alternatives": {"6in1": "tcmr"}},
    {"id": "6in1", "vaccine": "6in1", "dose": 1, "age_days": 60, "program": "dich_vu", "alternatives": {"6in1": "6in1"}},
    {"id": "Rota", "vaccine": "Rota", "dose": 1, "age_days": 60, "program": "dich_vu"},
    {"id": "Dai", "vaccine": "Dai", "dose": 1, "age_days": None, "program": "dich_vu"},
]


def test_paid_doses_are_never_overdue_or_notified():
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=200), ALT)
    assert _by(r, "5in1", 1)["status"] == "overdue"
    assert _by(r, "6in1", 1)["status"] == "available" and _by(r, "Rota", 1)["status"] == "available"
    assert _by(r, "6in1", 1)["optional"] is True
    assert {(x["vaccine_id"], x["dose"]) for x in vaccines.notifications(r)} == {("5in1", 1), ("OPV", 1)}
    early = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=55), ALT)
    assert _by(early, "Rota", 1)["status"] == "upcoming" and _by(early, "5in1", 1)["status"] == "due_soon"


def test_choosing_an_alternative_makes_the_others_not_needed():
    r = vaccines.schedule_status(BORN, {("6in1", 1)}, BORN + timedelta(days=200), ALT)
    assert _by(r, "5in1", 1)["status"] == "not_needed" and _by(r, "OPV", 1)["status"] == "not_needed"
    assert vaccines.notifications(r) == []
    r2 = vaccines.schedule_status(BORN, {("5in1", 1)}, BORN + timedelta(days=200), ALT)
    assert _by(r2, "6in1", 1)["status"] == "not_needed" and _by(r2, "OPV", 1)["status"] == "overdue"


def test_dose_without_age_has_no_due_date_and_sorts_last():
    r = vaccines.schedule_status(BORN, set(), BORN, ALT)
    assert r[-1]["vaccine_id"] == "Dai" and r[-1]["due_date"] is None and r[-1]["status"] == "available"
