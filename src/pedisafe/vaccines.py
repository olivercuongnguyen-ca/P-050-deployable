"""Vaccine schedule status. Pure, deterministic; `today` is always passed in (demo date)."""
import json
from datetime import date, timedelta
from pathlib import Path

SCHEDULE_PATH = Path(__file__).resolve().parents[2] / "data" / "vaccine_schedule_vn.json"
DUE_SOON_DAYS = 7


def load_schedule(path: Path = SCHEDULE_PATH) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)["schedule"]


def schedule_status(
    birth_date: date,
    given: set[tuple[str, int]],
    today: date,
    schedule: list[dict] | None = None,
) -> list[dict]:
    """given: {(vaccine, dose)}. Returns doses sorted by due date with status
    done | due_soon (<=7 days, incl. today) | overdue | upcoming."""
    schedule = load_schedule() if schedule is None else schedule
    result = []
    for item in schedule:
        due = birth_date + timedelta(days=item["age_days"])
        days_until = (due - today).days
        if (item["vaccine"], item["dose"]) in given:
            status = "done"
        elif days_until < 0:
            status = "overdue"
        elif days_until <= DUE_SOON_DAYS:
            status = "due_soon"
        else:
            status = "upcoming"
        result.append({"vaccine": item["vaccine"], "dose": item["dose"], "due_date": due,
                       "days_until": days_until, "status": status,
                       "disease_short": item.get("disease_short", item["vaccine"]),
                       "protects_against": item.get("protects_against", ""),
                       "age_days": item["age_days"]})
    return sorted(result, key=lambda r: (r["due_date"], r["vaccine"], r["dose"]))


def notifications(statuses: list[dict]) -> list[dict]:
    return [s for s in statuses if s["status"] in ("due_soon", "overdue")]
