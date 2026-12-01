"""Ca cần bác sĩ: tự tạo khi phát hiện dấu hiệu nguy hiểm (chat) hoặc cảnh báo tăng trưởng.

Demo: chỉ có MỘT hồ sơ bác sĩ (cố định, hư cấu), vào bằng một mã truy cập (src/api/auth.py). Bác sĩ xem ca, đánh dấu đã xem và gửi lời nhắn
cho phụ huynh. Đây là công cụ trình diễn, không thay thế quy trình y tế thật.
"""
import json
import sqlite3
from datetime import date, datetime, timedelta

from . import growth

DOCTOR = {"name": "BS. Nguyễn Minh Anh", "specialty": "Nhi khoa", "place": "Phòng khám Nhi (demo)"}

GROWTH_FLAG_TEXT = {
    "underweight": "Cân nặng thấp so với chuẩn WHO (Z < −2)",
    "overweight": "Cân nặng cao so với chuẩn WHO (Z > +2)",
    "faltering": "Chững cân: chỉ số Z giảm hơn 0,67 so với lần đo trước",
}


def _case(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["reasons"] = json.loads(d["reasons"] or "[]")
    d.pop("dedupe_key", None)
    return d


def create_case(
    conn: sqlite3.Connection,
    *,
    child_id: int,
    severity: str,
    source: str,
    title: str,
    summary: str,
    reasons: list[str],
    parent_message: str,
    on_date: str,
    dedupe_key: str,
    window_minutes: int | None = None,
    now: datetime | None = None,
) -> tuple[dict, bool]:
    """Tạo ca mới; nếu đã có ca cùng `dedupe_key` (trong `window_minutes`, hoặc mãi mãi nếu None) thì dùng lại."""
    now = now or datetime.now()
    row = conn.execute("SELECT * FROM cases WHERE dedupe_key = ? ORDER BY id DESC LIMIT 1", (dedupe_key,)).fetchone()
    if row is not None and (
        window_minutes is None or datetime.fromisoformat(row["created_at"]) > now - timedelta(minutes=window_minutes)
    ):
        return _case(row), False
    cur = conn.execute(
        """INSERT INTO cases (child_id, severity, source, title, summary, reasons, parent_message, on_date, created_at, dedupe_key)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (child_id, severity, source, title, summary, json.dumps(reasons, ensure_ascii=False), parent_message,
         on_date, now.isoformat(timespec="seconds"), dedupe_key),
    )
    conn.commit()
    return _case(conn.execute("SELECT * FROM cases WHERE id = ?", (cur.lastrowid,)).fetchone()), True


def get_case(conn: sqlite3.Connection, case_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    return _case(row) if row else None


def list_cases(conn: sqlite3.Connection, child_id: int | None = None) -> list[dict]:
    if child_id is None:
        rows = conn.execute("SELECT * FROM cases ORDER BY id DESC").fetchall()
    else:
        rows = conn.execute("SELECT * FROM cases WHERE child_id = ? ORDER BY id DESC", (child_id,)).fetchall()
    return [_case(r) for r in rows]


def mark_seen(conn: sqlite3.Connection, case_id: int, now: datetime | None = None) -> dict | None:
    now = now or datetime.now()
    conn.execute(
        "UPDATE cases SET status = 'seen', seen_at = ? WHERE id = ? AND status = 'new'",
        (now.isoformat(timespec="seconds"), case_id),
    )
    conn.commit()
    return get_case(conn, case_id)


def reply(conn: sqlite3.Connection, case_id: int, message: str, now: datetime | None = None) -> dict | None:
    """Gửi lời nhắn cho phụ huynh. Chỉ khi bác sĩ ĐÃ XEM ca (status khác 'new'); nếu không trả None, không ghi gì."""
    now = now or datetime.now()
    stamp = now.isoformat(timespec="seconds")
    cur = conn.execute(
        "UPDATE cases SET status = 'replied', doctor_reply = ?, replied_at = ? WHERE id = ? AND status != 'new'",
        (message.strip(), stamp, case_id),
    )
    conn.commit()
    return get_case(conn, case_id) if cur.rowcount else None


def growth_case_for(
    conn: sqlite3.Connection, child: sqlite3.Row, points: list[tuple[int, float]], today: date, measured_on: date
) -> tuple[dict, bool] | None:
    """Nếu số đo của bé có cờ cảnh báo thì tạo ca 'warning' (mỗi bé, mỗi bộ cờ, mỗi ngày đo một ca)."""
    result = growth.assess(child["sex"], points)
    flags = result["flags"]
    if not flags:
        return None
    last = result["points"][-1]
    lines = [GROWTH_FLAG_TEXT[c] for c in flags]
    return create_case(
        conn,
        child_id=child["id"],
        severity="warning",
        source="growth",
        title="Cảnh báo tăng trưởng",
        summary=f"Cân nặng mới nhất {last['weight_kg']:g} kg. " + "; ".join(lines) + ".",
        reasons=lines,
        parent_message="",
        on_date=today.isoformat(),
        dedupe_key=f"{child['id']}|growth|{','.join(flags)}|{measured_on.isoformat()}",
    )


def backfill_growth_cases(conn: sqlite3.Connection, today: date) -> int:
    """Tạo ca cảnh báo tăng trưởng cho các bé hiện đang có cờ (idempotent). Dùng khi khởi động để trang bác sĩ có dữ liệu."""
    created = 0
    for child in conn.execute("SELECT * FROM children ORDER BY id").fetchall():
        birth = date.fromisoformat(child["birth_date"])
        rows = conn.execute(
            "SELECT measured_on, weight_kg FROM measurements WHERE child_id = ? AND measured_on <= ? ORDER BY measured_on",
            (child["id"], today.isoformat()),
        ).fetchall()
        points = [((date.fromisoformat(r["measured_on"]) - birth).days, r["weight_kg"]) for r in rows]
        if not points:
            continue
        out = growth_case_for(conn, child, points, today, date.fromisoformat(rows[-1]["measured_on"]))
        created += bool(out and out[1])
    return created
