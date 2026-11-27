"""Vaccine schedule status. Pure, deterministic; `today` is always passed in (demo date).

Rules (see `_meta.note` in data/vaccine_schedule_vn.json):
- `program == "tcmr"` (free national programme) doses with an age are required: overdue / due_soon / upcoming.
- `program == "dich_vu"` (paid) doses are optional: upcoming until their age, then `available`; never overdue.
- `age_days is None` means "when needed" (risk-based, e.g. rabies): `available`, no due date.
- `alternatives: {group: option}`: once any dose of one option in a group is done, the doses of the other
  options in that group become `not_needed` (e.g. 6-in-1 replaces free 5-in-1 + polio).
- A dose marked done is always `done`.
"""
import json
from datetime import date, timedelta
from pathlib import Path

SCHEDULE_PATH = Path(__file__).resolve().parents[2] / "data" / "vaccine_schedule_vn.json"
DUE_SOON_DAYS = 7
REQUIRED_PROGRAM = "tcmr"


def load_schedule(path: Path = SCHEDULE_PATH) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)["schedule"]


def is_optional(item: dict) -> bool:
    return item.get("program", REQUIRED_PROGRAM) != REQUIRED_PROGRAM or item["age_days"] is None


def _chosen_options(schedule: list[dict], given: set[tuple[str, int]]) -> dict[str, set[str]]:
    chosen: dict[str, set[str]] = {}
    for item in schedule:
        if (item["vaccine"], item["dose"]) in given:
            for group, option in item.get("alternatives", {}).items():
                chosen.setdefault(group, set()).add(option)
    return chosen


def schedule_status(
    birth_date: date,
    given: set[tuple[str, int]],
    today: date,
    schedule: list[dict] | None = None,
) -> list[dict]:
    """given: {(vaccine, dose)}. Returns doses sorted by due date (doses without one last) with status
    done | due_soon (<=7 days, incl. today) | overdue | upcoming | available | not_needed."""
    schedule = load_schedule() if schedule is None else schedule
    chosen = _chosen_options(schedule, given)
    result = []
    for item in schedule:
        age = item["age_days"]
        due = birth_date + timedelta(days=age) if age is not None else None
        days_until = (due - today).days if due is not None else None
        optional = is_optional(item)
        if (item["vaccine"], item["dose"]) in given:
            status = "done"
        elif any(chosen.get(g) and opt not in chosen[g] for g, opt in item.get("alternatives", {}).items()):
            status = "not_needed"
        elif days_until is None:
            status = "available"
        elif optional:
            status = "upcoming" if days_until > 0 else "available"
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
                       "age_days": age, "program": item.get("program", REQUIRED_PROGRAM),
                       "optional": optional, "note": item.get("note", "")})
    return sorted(result, key=lambda r: (r["due_date"] or date.max, r["vaccine"], r["dose"]))


def notifications(statuses: list[dict]) -> list[dict]:
    return [s for s in statuses if s["status"] in ("due_soon", "overdue")]
