"""API cho trang bác sĩ (demo, một hồ sơ bác sĩ) và cho phụ huynh xem trạng thái ca.

- /cases*: cần mã truy cập bác sĩ (src/api/auth.py).
- Cổng duyệt (human-in-the-loop): bác sĩ phải MỞ XEM ca (status 'seen') rồi mới gửi được lời nhắn cho
  phụ huynh; gọi thẳng /reply lên ca 'new' => 409, không ghi gì.
- /children/{id}/cases*: cần token phụ huynh, chỉ bé thuộc gia đình của token.
"""
import sqlite3
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from src.api.auth import require_doctor, require_parent
from src.api.pedisafe_routes import _child, _child_out, _points, _vaccine_status, get_db
from src.pedisafe import cases, growth

router = APIRouter(tags=["doctor"])
doctor_only = [Depends(require_doctor)]


def _enrich(conn: sqlite3.Connection, case: dict) -> dict:
    """Thêm thông tin bé vào ca để bác sĩ nắm nhanh: tuổi, cân nặng mới nhất, số mũi quá hạn."""
    child = conn.execute("SELECT * FROM children WHERE id = ?", (case["child_id"],)).fetchone()
    on_date = date.fromisoformat(case["on_date"])
    pts = _points(conn, child, on_date)
    last = growth.assess(child["sex"], pts)["points"][-1] if pts else None
    overdue = sum(v["status"] == "overdue" for v in _vaccine_status(conn, child, on_date))
    return {**case, "child": _child_out(child, on_date), "latest_weight_kg": last["weight_kg"] if last else None,
            "latest_weight_age_days": last["age_days"] if last else None, "overdue_vaccines": overdue}


def _get_or_404(conn: sqlite3.Connection, case_id: int) -> dict:
    case = cases.get_case(conn, case_id)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Không có ca id={case_id}")
    return case


@router.get("/doctor/profile")
def doctor_profile():
    return {**cases.DOCTOR, "online": True, "demo": True}


@router.get("/cases", dependencies=doctor_only)
def list_all_cases(conn: sqlite3.Connection = Depends(get_db)):
    items = [_enrich(conn, c) for c in cases.list_cases(conn)]
    counts = {
        "new": sum(c["status"] == "new" for c in items),
        "emergency_open": sum(c["severity"] == "emergency" and c["status"] != "replied" for c in items),
        "warning_open": sum(c["severity"] == "warning" and c["status"] != "replied" for c in items),
        "replied": sum(c["status"] == "replied" for c in items),
    }
    return {"doctor": cases.DOCTOR, "counts": counts, "items": items}


@router.get("/cases/{case_id}", dependencies=doctor_only)
def get_case(case_id: int, conn: sqlite3.Connection = Depends(get_db)):
    return _enrich(conn, _get_or_404(conn, case_id))


@router.post("/cases/{case_id}/seen", dependencies=doctor_only)
def mark_case_seen(case_id: int, conn: sqlite3.Connection = Depends(get_db)):
    _get_or_404(conn, case_id)
    return _enrich(conn, cases.mark_seen(conn, case_id))


class ReplyIn(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)


@router.post("/cases/{case_id}/reply", dependencies=doctor_only)
def reply_to_case(case_id: int, body: ReplyIn, conn: sqlite3.Connection = Depends(get_db)):
    case = _get_or_404(conn, case_id)
    if not body.message.strip():
        raise HTTPException(status_code=422, detail="Lời nhắn không được để trống")
    if case["status"] == "new":
        raise HTTPException(status_code=409, detail="Hãy mở xem ca (đánh dấu đã xem) trước khi nhắn cho phụ huynh")
    updated = cases.reply(conn, case_id, body.message)
    if updated is None:  # ca bị đổi trạng thái giữa chừng
        raise HTTPException(status_code=409, detail="Ca chưa được bác sĩ xem")
    return _enrich(conn, updated)


@router.get("/children/{child_id}/cases")
def child_cases(child_id: int, conn: sqlite3.Connection = Depends(get_db), family: str = Depends(require_parent)):
    """Phụ huynh xem các ca đã báo cho bác sĩ của bé và lời nhắn của bác sĩ."""
    _child(conn, child_id, family)
    return {"doctor": cases.DOCTOR, "items": cases.list_cases(conn, child_id)}


@router.get("/children/{child_id}/cases/{case_id}")
def child_case(child_id: int, case_id: int, conn: sqlite3.Connection = Depends(get_db),
               family: str = Depends(require_parent)):
    """Phụ huynh theo dõi MỘT ca (đang chờ / bác sĩ đã xem / đã nhắn lại) — chỉ ca của bé mình."""
    _child(conn, child_id, family)
    case = cases.get_case(conn, case_id)
    if case is None or case["child_id"] != child_id:
        raise HTTPException(status_code=404, detail=f"Không có ca id={case_id} của bé này")
    return case
