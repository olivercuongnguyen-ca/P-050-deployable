from datetime import date, timedelta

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


def test_real_schedule_is_well_formed():
    sched = vaccines.load_schedule()
    keys = [(s["vaccine"], s["dose"]) for s in sched]
    assert len(keys) == len(set(keys))
    assert all((s["age_days"] is None or s["age_days"] >= 0) and s["disease_short"] for s in sched)
    assert {s["program"] for s in sched} == {"tcmr", "dich_vu"}
    for vac in {s["vaccine"] for s in sched}:
        ages = [s["age_days"] for s in sorted(sched, key=lambda s: s["dose"]) if s["vaccine"] == vac]
        assert all(a is None for a in ages) or ages == sorted(ages)


ALT = [
    {"vaccine": "5in1", "dose": 1, "age_days": 60, "program": "tcmr", "alternatives": {"6in1": "tcmr"}},
    {"vaccine": "OPV", "dose": 1, "age_days": 60, "program": "tcmr", "alternatives": {"6in1": "tcmr"}},
    {"vaccine": "6in1", "dose": 1, "age_days": 60, "program": "dich_vu", "alternatives": {"6in1": "6in1"}},
    {"vaccine": "Rota", "dose": 1, "age_days": 60, "program": "dich_vu"},
    {"vaccine": "Dai", "dose": 1, "age_days": None, "program": "dich_vu"},
]


def test_paid_doses_are_never_overdue_or_notified():
    r = vaccines.schedule_status(BORN, set(), BORN + timedelta(days=200), ALT)
    assert _by(r, "5in1", 1)["status"] == "overdue"
    assert _by(r, "6in1", 1)["status"] == "available" and _by(r, "Rota", 1)["status"] == "available"
    assert _by(r, "6in1", 1)["optional"] is True
    assert {(x["vaccine"], x["dose"]) for x in vaccines.notifications(r)} == {("5in1", 1), ("OPV", 1)}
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
    assert r[-1]["vaccine"] == "Dai" and r[-1]["due_date"] is None and r[-1]["status"] == "available"
