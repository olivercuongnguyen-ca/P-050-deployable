"""API PediSafe: /children, measurements, growth-chart, vaccines, notifications, /chat.

Mọi endpoint ở đây cần token phụ huynh (src/api/auth.py) và chỉ thấy các bé thuộc gia đình của token.
"""
import re
import sqlite3
from datetime import date
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator

from src.agents.graph import get_chat_graph, run_chat
from src.api.auth import require_parent
from src.config import get_settings
from src.models.pedisafe import ChatResult, PediChatRequest
from src.pedisafe import cases, growth, vaccines
from src.pedisafe import db as pdb
from src.pedisafe.red_flags import normalize

router = APIRouter(tags=["pedisafe"])

_DAYS_PER_MONTH = 30.4375
CURVE_STEP_DAYS = 30
FLAG_TEXT = cases.GROWTH_FLAG_TEXT


def get_db():
    conn = pdb.connect(get_settings().pedisafe_db_path)
    try:
        yield conn
    finally:
        conn.close()


def get_graph():
    return get_chat_graph()


def _child(conn: sqlite3.Connection, child_id: int, family: str) -> sqlite3.Row:
    """Bé của gia đình `family`. Bé không tồn tại hoặc thuộc gia đình khác => 404 như nhau (chống IDOR)."""
    row = conn.execute("SELECT * FROM children WHERE id = ? AND family = ?", (child_id, family)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail=f"Không có bé id={child_id}")
    return row


def _child_out(row: sqlite3.Row, today: date) -> dict:
    age_days = (today - date.fromisoformat(row["birth_date"])).days
    return {"id": row["id"], "name": row["name"], "sex": row["sex"], "birth_date": row["birth_date"],
            "age_days": age_days, "age_months": round(age_days / _DAYS_PER_MONTH, 1)}


def _points(conn: sqlite3.Connection, child: sqlite3.Row, today: date) -> list[tuple[int, float]]:
    birth = date.fromisoformat(child["birth_date"])
    rows = conn.execute(
        "SELECT measured_on, weight_kg FROM measurements WHERE child_id = ? AND measured_on <= ? ORDER BY measured_on",
        (child["id"], today.isoformat()),
    ).fetchall()
    return [((date.fromisoformat(r["measured_on"]) - birth).days, r["weight_kg"]) for r in rows]


def _heights(conn: sqlite3.Connection, child: sqlite3.Row, today: date) -> list[dict]:
    birth = date.fromisoformat(child["birth_date"])
    rows = conn.execute(
        "SELECT measured_on, height_cm FROM height_measurements WHERE child_id = ? AND measured_on <= ? ORDER BY measured_on",
        (child["id"], today.isoformat()),
    ).fetchall()
    return [{"age_days": (date.fromisoformat(r["measured_on"]) - birth).days, "height_cm": r["height_cm"]} for r in rows]


def _flags(result: dict) -> list[dict]:
    return [{"code": c, "message": FLAG_TEXT[c]} for c in result["flags"]]


def _given(conn: sqlite3.Connection, child_id: int) -> set[tuple[str, int]]:
    rows = conn.execute("SELECT vaccine, dose FROM vaccinations WHERE child_id = ?", (child_id,)).fetchall()
    return {(r["vaccine"], r["dose"]) for r in rows}


def _vaccine_status(conn: sqlite3.Connection, child: sqlite3.Row, today: date) -> list[dict]:
    birth = date.fromisoformat(child["birth_date"])
    given_on = {
        (r["vaccine"], r["dose"]): r["given_on"]
        for r in conn.execute("SELECT vaccine, dose, given_on FROM vaccinations WHERE child_id = ?", (child["id"],))
    }
    return [
        {**s, "due_date": s["due_date"].isoformat(), "given_on": given_on.get((s["vaccine"], s["dose"]))}
        for s in vaccines.schedule_status(birth, set(given_on), today)
    ]


@router.get("/children")
def list_children(today: date | None = None, conn: sqlite3.Connection = Depends(get_db),
                  family: str = Depends(require_parent)):
    today = today or date.today()
    return [_child_out(r, today) for r in conn.execute("SELECT * FROM children WHERE family = ? ORDER BY id", (family,))]


class ChildIn(BaseModel):
    """Hồ sơ bé mới: tên, giới tính (theo bảng WHO), ngày sinh."""

    name: str = Field(min_length=1, max_length=60)
    sex: Literal["boys", "girls"]
    birth_date: date

    @model_validator(mode="after")
    def _clean(self) -> "ChildIn":
        self.name = " ".join(self.name.split())
        if not self.name:
            raise ValueError("Tên không được để trống")
        return self


@router.post("/children", status_code=201)
def add_child(body: ChildIn, today: date | None = None, conn: sqlite3.Connection = Depends(get_db),
              family: str = Depends(require_parent)):
    today = today or date.today()
    age_days = (today - body.birth_date).days
    if age_days < 0:
        raise HTTPException(status_code=422, detail="Ngày sinh không được ở tương lai")
    if age_days > growth.MAX_AGE_DAYS:
        raise HTTPException(status_code=422, detail="PediSafe hiện hỗ trợ bé từ 0 đến 5 tuổi")
    # Bé mới thuộc gia đình của token gọi API (chống IDOR: gia đình khác không thấy được).
    cur = conn.execute("INSERT INTO children (name, sex, birth_date, family) VALUES (?, ?, ?, ?)",
                       (body.name, body.sex, body.birth_date.isoformat(), family))
    conn.commit()
    return _child_out(_child(conn, cur.lastrowid, family), today)


class MeasurementIn(BaseModel):
    """Một lần đo: cân nặng và/hoặc chiều cao (cần ít nhất một)."""

    weight_kg: float | None = Field(default=None, gt=0.3, le=40)
    height_cm: float | None = Field(default=None, ge=30, le=140)
    measured_on: date | None = Field(default=None, description="Mặc định là 'ngày demo' (today)")

    @model_validator(mode="after")
    def _at_least_one(self) -> "MeasurementIn":
        if self.weight_kg is None and self.height_cm is None:
            raise ValueError("Cần nhập cân nặng hoặc chiều cao")
        return self


@router.post("/children/{child_id}/measurements", status_code=201)
def add_measurement(child_id: int, body: MeasurementIn, today: date | None = None,
                    conn: sqlite3.Connection = Depends(get_db), family: str = Depends(require_parent)):
    child = _child(conn, child_id, family)
    today = today or date.today()
    measured_on = body.measured_on or today
    age_days = (measured_on - date.fromisoformat(child["birth_date"])).days
    if not 0 <= age_days <= growth.MAX_AGE_DAYS:
        raise HTTPException(status_code=422, detail=f"Tuổi khi đo phải trong 0..{growth.MAX_AGE_DAYS} ngày (đang là {age_days})")
    out: dict = {"child_id": child_id, "measured_on": measured_on.isoformat(), "age_days": age_days,
                 "weight_kg": body.weight_kg, "height_cm": body.height_cm, "replaced": False,
                 "z": None, "percentile": None, "flags": [], "case_id": None}
    # Mỗi bé một số đo mỗi ngày: nhập lại trong cùng ngày là SỬA số đo, không tạo điểm trùng.
    if body.weight_kg is not None:
        out["replaced"] = conn.execute("DELETE FROM measurements WHERE child_id = ? AND measured_on = ?",
                                       (child_id, measured_on.isoformat())).rowcount > 0
        conn.execute("INSERT INTO measurements (child_id, measured_on, weight_kg) VALUES (?, ?, ?)",
                     (child_id, measured_on.isoformat(), body.weight_kg))
    if body.height_cm is not None:
        out["height_replaced"] = conn.execute("DELETE FROM height_measurements WHERE child_id = ? AND measured_on = ?",
                                              (child_id, measured_on.isoformat())).rowcount > 0
        conn.execute("INSERT INTO height_measurements (child_id, measured_on, height_cm) VALUES (?, ?, ?)",
                     (child_id, measured_on.isoformat(), body.height_cm))
    conn.commit()
    if body.weight_kg is not None:
        pts = _points(conn, child, max(today, measured_on))
        result = growth.assess(child["sex"], pts)
        last = result["points"][-1]
        warned = cases.growth_case_for(conn, child, pts, today, measured_on)  # cờ cảnh báo => tự báo bác sĩ
        out.update(z=round(last["z"], 2), percentile=round(last["percentile"], 1), flags=_flags(result),
                   case_id=warned[0]["id"] if warned else None)
    return out


@router.get("/children/{child_id}/measurements")
def list_measurements(child_id: int, today: date | None = None, conn: sqlite3.Connection = Depends(get_db),
                      family: str = Depends(require_parent)):
    child = _child(conn, child_id, family)
    result = growth.assess(child["sex"], _points(conn, child, today or date.today()))
    return [{"age_days": p["age_days"], "weight_kg": p["weight_kg"], "z": round(p["z"], 2),
             "percentile": round(p["percentile"], 1)} for p in result["points"]]


@router.get("/children/{child_id}/growth-chart")
def growth_chart(child_id: int, today: date | None = None, conn: sqlite3.Connection = Depends(get_db),
                 family: str = Depends(require_parent)):
    child = _child(conn, child_id, family)
    today = today or date.today()
    result = growth.assess(child["sex"], _points(conn, child, today))
    ages = list(range(0, growth.MAX_AGE_DAYS + 1, CURVE_STEP_DAYS))
    points = [{"age_days": p["age_days"], "weight_kg": p["weight_kg"], "z": round(p["z"], 2),
               "percentile": round(p["percentile"], 1)} for p in result["points"]]
    summary = None
    if points:
        summary = f"Bách phân vị {points[-1]['percentile']:.0f} so với trẻ cùng tuổi"
    return {"child": _child_out(child, today), "ages_days": ages,
            "curves": {str(p): v for p, v in growth.percentile_curves(child["sex"], ages).items()},
            "points": points, "flags": _flags(result), "summary": summary,
            "height_points": _heights(conn, child, today)}


@router.get("/children/{child_id}/vaccines")
def child_vaccines(child_id: int, today: date | None = None, conn: sqlite3.Connection = Depends(get_db),
                   family: str = Depends(require_parent)):
    return _vaccine_status(conn, _child(conn, child_id, family), today or date.today())


@router.get("/vaccines/optional")
def optional_vaccines(family: str = Depends(require_parent)):
    """Danh mục tham khảo NGOÀI lịch có ngày: vắc xin tự nguyện (dịch vụ, có phí) và bệnh bắt buộc chưa có lịch cụ thể
    (HPV). Không có ngày đến hạn, không bao giờ quá hạn, không vào /notifications."""
    return {"optional": vaccines.load_optional(),
            "required_pending_schedule": vaccines.load_required_pending()}


class VaccinationIn(BaseModel):
    vaccine: str
    dose: int = Field(..., ge=1)
    given_on: date | None = None


@router.post("/children/{child_id}/vaccinations", status_code=201)
def mark_vaccinated(child_id: int, body: VaccinationIn, today: date | None = None,
                    conn: sqlite3.Connection = Depends(get_db), family: str = Depends(require_parent)):
    _child(conn, child_id, family)
    if not any(s["vaccine"] == body.vaccine and s["dose"] == body.dose for s in vaccines.load_schedule()):
        raise HTTPException(status_code=422, detail="Mũi tiêm không có trong lịch")
    given_on = body.given_on or today or date.today()
    conn.execute("INSERT OR REPLACE INTO vaccinations (child_id, vaccine, dose, given_on) VALUES (?, ?, ?, ?)",
                 (child_id, body.vaccine, body.dose, given_on.isoformat()))
    conn.commit()
    return {"child_id": child_id, "vaccine": body.vaccine, "dose": body.dose, "given_on": given_on.isoformat()}


@router.delete("/children/{child_id}/vaccinations")
def unmark_vaccinated(child_id: int, vaccine: str, dose: int, conn: sqlite3.Connection = Depends(get_db),
                      family: str = Depends(require_parent)):
    """Bỏ đánh dấu đã tiêm (khi bấm nhầm)."""
    _child(conn, child_id, family)
    cur = conn.execute("DELETE FROM vaccinations WHERE child_id = ? AND vaccine = ? AND dose = ?", (child_id, vaccine, dose))
    conn.commit()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Mũi này chưa được đánh dấu đã tiêm")
    return {"child_id": child_id, "vaccine": vaccine, "dose": dose, "removed": True}


@router.get("/notifications")
def notifications(today: date | None = None, child_id: int | None = None, conn: sqlite3.Connection = Depends(get_db),
                  family: str = Depends(require_parent)):
    """Nhắc lịch tiêm. Có `child_id` thì chỉ của bé đó (app dùng cách này: chỉ nhắc cho bé đang xem)."""
    today = today or date.today()
    items = []
    children = ([_child(conn, child_id, family)] if child_id is not None else
                conn.execute("SELECT * FROM children WHERE family = ? ORDER BY id", (family,)).fetchall())
    for child in children:
        for s in vaccines.notifications(_vaccine_status(conn, child, today)):
            items.append({"child_id": child["id"], "child_name": child["name"], **s})
    return {"today": today.isoformat(), "count": len(items),
            "due_soon": sum(i["status"] == "due_soon" for i in items),
            "overdue": sum(i["status"] == "overdue" for i in items), "items": items}


def _child_context(conn: sqlite3.Connection, child: sqlite3.Row, today: date) -> dict:
    """Dữ liệu của bé dùng để trả lời "số liệu của bé có bình thường không" (tất định, không gửi cho LLM)."""
    return {
        "name": re.sub(r"\s*\(.*?\)", "", child["name"]).strip(),
        "sex": child["sex"],
        "birth_date": child["birth_date"],
        "today": today.isoformat(),
        "growth": growth.assess(child["sex"], _points(conn, child, today)),
        "heights": _heights(conn, child, today),
        "vaccines": _vaccine_status(conn, child, today),
    }


@router.post("/chat", response_model=ChatResult)
async def chat(body: PediChatRequest, conn: sqlite3.Connection = Depends(get_db), graph=Depends(get_graph),
               family: str = Depends(require_parent)):
    age_months = None
    child_ctx = None
    if body.child_id is not None:
        child = _child(conn, body.child_id, family)
        today = body.today or date.today()
        age_days = (today - date.fromisoformat(child["birth_date"])).days
        if age_days < 0:
            raise HTTPException(status_code=422, detail="Ngày demo đang trước ngày sinh của bé")
        age_months = age_days / _DAYS_PER_MONTH
        child_ctx = _child_context(conn, child, today)
    result = await run_chat(body.message, age_months, graph=graph, context=body.context, child_ctx=child_ctx)
    if result["type"] == "emergency" and body.child_id is not None:
        # Dấu hiệu nguy hiểm: tự báo cho bác sĩ (cùng một câu trong 10 phút chỉ tạo một ca).
        said = " / ".join([*body.context, body.message])
        case, _ = cases.create_case(
            conn,
            child_id=body.child_id,
            severity="emergency",
            source="chat",
            title="Dấu hiệu nguy hiểm trong tin nhắn",
            summary=f"Phụ huynh nhắn: “{said}”",
            reasons=[r["reason"] for r in result["reasons"]],
            parent_message=said,
            on_date=today.isoformat(),
            dedupe_key=f"{body.child_id}|emergency|{normalize(said)}",
            window_minutes=10,
        )
        result["case_id"], result["child_id"], result["doctor_name"] = case["id"], body.child_id, cases.DOCTOR["name"]
    return result
