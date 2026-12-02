"""Vaccine schedule status. Pure, deterministic; `today` is always passed in (demo date).

Lịch theo TT 52/2025/TT-BYT Điều 1 (chương trình TCMR: bắt buộc, miễn phí) trong `data/vaccine_schedule_vn.json`.
Ba nhóm dữ liệu trong file đó:
- `schedule`: các mũi có ngày đến hạn → tính done / due_soon / overdue / upcoming và thông báo.
- `required_pending_schedule`: bắt buộc nhưng CHƯA có lịch cụ thể (vd. HPV) → không có ngày, không tính quá hạn.
- `optional`: vắc xin tự nguyện (dịch vụ, có phí) → chỉ tham khảo, không bao giờ quá hạn, không vào thông báo.
"""
import json
from datetime import date, timedelta
from pathlib import Path

SCHEDULE_PATH = Path(__file__).resolve().parents[2] / "data" / "vaccine_schedule_vn.json"
DUE_SOON_DAYS = 7


def _load(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def load_schedule(path: Path = SCHEDULE_PATH) -> list[dict]:
    return _load(path)["schedule"]


def load_optional(path: Path = SCHEDULE_PATH) -> list[dict]:
    """Vắc xin tự nguyện (dịch vụ): chỉ để tham khảo, không có ngày đến hạn."""
    return _load(path).get("optional", [])


def load_required_pending(path: Path = SCHEDULE_PATH) -> list[dict]:
    """Bệnh bắt buộc trong TCMR nhưng chưa có độ tuổi/lịch cụ thể (vd. HPV): không có ngày, không tính quá hạn."""
    return _load(path).get("required_pending_schedule", [])


def schedule_status(
    birth_date: date,
    given: set[tuple[str, int]],
    today: date,
    schedule: list[dict] | None = None,
) -> list[dict]:
    """given: {(vaccine, dose)}. Returns doses sorted by due date with status
    done | due_soon (<=7 days, incl. today) | overdue | upcoming.

    `past_catch_up` = True khi mũi quá hạn VÀ bé đã đủ/quá tuổi `catch_up_before_age_days` (mốc tiêm bù trong TT 52):
    UI chỉ nhắc "hỏi bác sĩ", KHÔNG tự lập lịch bù."""
    schedule = load_schedule() if schedule is None else schedule
    age_days = (today - birth_date).days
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
        catch_up = item.get("catch_up_before_age_days")
        result.append({"vaccine": item["vaccine"], "dose": item["dose"], "due_date": due,
                       "days_until": days_until, "status": status,
                       "disease_short": item.get("disease_short", item["vaccine"]),
                       "protects_against": item.get("protects_against", ""),
                       "age_days": item["age_days"],
                       "program": item.get("program", "tcmr"),
                       "required": item.get("required", True),
                       "rollout": item.get("rollout"),
                       "catch_up_before_age_days": catch_up,
                       "past_catch_up": status == "overdue" and catch_up is not None and age_days >= catch_up,
                       "age_note": item.get("age_note"),
                       "note": item.get("note")})
    return sorted(result, key=lambda r: (r["due_date"], r["vaccine"], r["dose"]))


def notifications(statuses: list[dict]) -> list[dict]:
    return [s for s in statuses if s["status"] in ("due_soon", "overdue")]
