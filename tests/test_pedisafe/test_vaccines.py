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
