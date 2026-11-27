"""Vaccine schedule status. Pure, deterministic; `today` is always passed in (demo date).

Rules (see `_meta.note` in data/vaccine_schedule_vn.json):
- `program == "tcmr"` (free national programme) doses with an age are required: overdue / due_soon / upcoming.
- `program == "dich_vu"` (paid) doses are optional: upcoming until their age, then `available`; never overdue.
- `age_days is None` means "when needed" (risk-based, e.g. rabies): `available`, no due date.
- `alternatives: {group: option}`: once any dose of one option in a group is done, the doses of the other
  options in that group become `not_needed` (e.g. 6-in-1 replaces free 5-in-1 + polio).
- A dose marked done is always `done`.

Each dose is identified by the stable key (`id`, `dose`), which is what the DB stores; `vaccine` is display text.
"""
import json
import re
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

SCHEDULE_PATH = Path(__file__).resolve().parents[2] / "data" / "vaccine_schedule_vn.json"
DUE_SOON_DAYS = 7
REQUIRED_PROGRAM = "tcmr"
PROGRAMS = {"tcmr", "dich_vu"}
_ID = re.compile(r"^[a-z][a-z0-9_]*$")
_REQUIRED_KEYS = {"id", "vaccine", "dose", "age_days", "program", "disease_short"}


class ScheduleError(ValueError):
    """The schedule file is malformed; raised at load so a bad edit fails at startup, not on a page."""


def validate_schedule(rows: list[dict]) -> None:
    """Check the schedule's structure. Raises ScheduleError listing every problem found."""
    errors: list[str] = []
    by_id: dict[str, list[dict]] = {}
    for i, r in enumerate(rows):
        where = f"schedule[{i}]"
        missing = _REQUIRED_KEYS - set(r)
        if missing:
            errors.append(f"{where}: thiếu trường {sorted(missing)}")
            continue
        if not isinstance(r["id"], str) or not _ID.match(r["id"]):
            errors.append(f"{where}: id {r['id']!r} phải là chữ thường/số/gạch dưới (vd. 'mmr_priorix')")
            continue
        where = f"{r['id']} mũi {r['dose']}"
        if not isinstance(r["dose"], int) or isinstance(r["dose"], bool) or r["dose"] < 1:
            errors.append(f"{where}: dose phải là số nguyên >= 1")
        age = r["age_days"]
        if age is not None and (not isinstance(age, int) or isinstance(age, bool) or age < 0):
            errors.append(f"{where}: age_days phải là số nguyên >= 0 hoặc null")
        if r["program"] not in PROGRAMS:
            errors.append(f"{where}: program {r['program']!r} không thuộc {sorted(PROGRAMS)}")
        if not str(r["disease_short"]).strip() or not str(r["vaccine"]).strip():
            errors.append(f"{where}: vaccine/disease_short không được để trống")
        alts = r.get("alternatives", {})
        if not isinstance(alts, dict) or not all(isinstance(k, str) and isinstance(v, str) and k and v for k, v in alts.items()):
            errors.append(f"{where}: alternatives phải là {{nhóm: phương án}} dạng chuỗi")
        by_id.setdefault(r["id"], []).append(r)

    names: dict[str, str] = {}
    groups: dict[str, set[str]] = {}
    for vid, doses in by_id.items():
        nums = sorted(d["dose"] for d in doses if isinstance(d["dose"], int))
        if nums != list(range(1, len(doses) + 1)):
            errors.append(f"{vid}: các mũi phải là 1..{len(doses)} không trùng, đang có {nums}")
        for field in ("vaccine", "program", "disease_short"):
            if len({str(d[field]) for d in doses}) > 1:
                errors.append(f"{vid}: mọi mũi phải cùng {field}")
        if len({json.dumps(d.get("alternatives", {}), sort_keys=True) for d in doses}) > 1:
            errors.append(f"{vid}: mọi mũi phải cùng alternatives")
        ages = [d["age_days"] for d in sorted(doses, key=lambda d: d["dose"]) if isinstance(d["dose"], int)]
        if any(a is None for a in ages) and not all(a is None for a in ages):
            errors.append(f"{vid}: age_days phải cùng là null (tiêm khi cần) hoặc cùng có giá trị")
        elif all(isinstance(a, int) for a in ages) and ages != sorted(ages):
            errors.append(f"{vid}: age_days phải tăng dần theo mũi, đang có {ages}")
        name = str(doses[0]["vaccine"])
        if name in names:
            errors.append(f"{vid}: tên {name!r} trùng với id {names[name]}")
        names[name] = vid
        for group, option in (doses[0].get("alternatives") or {}).items():
            if isinstance(option, str):
                groups.setdefault(group, set()).add(option)
    for group, options in groups.items():
        if len(options) < 2:
            errors.append(f"nhóm thay thế {group!r} chỉ có 1 phương án {sorted(options)}")
    if errors:
        raise ScheduleError("Lịch tiêm không hợp lệ:\n- " + "\n- ".join(errors))


@lru_cache(maxsize=4)
def _load(path: Path) -> tuple[dict, ...]:
    with path.open(encoding="utf-8") as f:
        rows = json.load(f)["schedule"]
    validate_schedule(rows)
    return tuple(rows)


def load_schedule(path: Path = SCHEDULE_PATH) -> list[dict]:
    """Validated schedule (read once per path, then cached; treat the rows as read-only)."""
    return list(_load(Path(path)))


def dose_exists(vaccine_id: str, dose: int, schedule: list[dict] | None = None) -> bool:
    schedule = load_schedule() if schedule is None else schedule
    return any(s["id"] == vaccine_id and s["dose"] == dose for s in schedule)


def is_optional(item: dict) -> bool:
    return item.get("program", REQUIRED_PROGRAM) != REQUIRED_PROGRAM or item["age_days"] is None


def _chosen_options(schedule: list[dict], given: set[tuple[str, int]]) -> dict[str, set[str]]:
    chosen: dict[str, set[str]] = {}
    for item in schedule:
        if (item["id"], item["dose"]) in given:
            for group, option in item.get("alternatives", {}).items():
                chosen.setdefault(group, set()).add(option)
    return chosen


def schedule_status(
    birth_date: date,
    given: set[tuple[str, int]],
    today: date,
    schedule: list[dict] | None = None,
) -> list[dict]:
    """given: {(vaccine_id, dose)}. Returns doses sorted by due date (doses without one last) with status
    done | due_soon (<=7 days, incl. today) | overdue | upcoming | available | not_needed."""
    schedule = load_schedule() if schedule is None else schedule
    chosen = _chosen_options(schedule, given)
    result = []
    for item in schedule:
        age = item["age_days"]
        due = birth_date + timedelta(days=age) if age is not None else None
        days_until = (due - today).days if due is not None else None
        optional = is_optional(item)
        if (item["id"], item["dose"]) in given:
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
        result.append({"vaccine_id": item["id"], "vaccine": item["vaccine"], "dose": item["dose"], "due_date": due,
                       "days_until": days_until, "status": status,
                       "disease_short": item.get("disease_short", item["vaccine"]),
                       "protects_against": item.get("protects_against", ""),
                       "age_days": age, "program": item.get("program", REQUIRED_PROGRAM),
                       "optional": optional, "note": item.get("note", "")})
    return sorted(result, key=lambda r: (r["due_date"] or date.max, r["vaccine_id"], r["dose"]))


def notifications(statuses: list[dict]) -> list[dict]:
    return [s for s in statuses if s["status"] in ("due_soon", "overdue")]
