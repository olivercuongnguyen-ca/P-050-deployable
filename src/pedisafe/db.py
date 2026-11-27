"""SQLite (stdlib sqlite3): bé, số đo, mũi đã tiêm + seed 3 bé demo."""
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from . import growth, vaccines

SCHEMA = """
CREATE TABLE IF NOT EXISTS children (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sex TEXT NOT NULL CHECK (sex IN ('boys', 'girls')),
    birth_date TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS measurements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    child_id INTEGER NOT NULL REFERENCES children(id),
    measured_on TEXT NOT NULL,
    weight_kg REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS height_measurements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    child_id INTEGER NOT NULL REFERENCES children(id),
    measured_on TEXT NOT NULL,
    height_cm REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS cases (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    child_id INTEGER NOT NULL REFERENCES children(id),
    severity TEXT NOT NULL CHECK (severity IN ('emergency', 'warning')),
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    reasons TEXT NOT NULL DEFAULT '[]',
    parent_message TEXT NOT NULL DEFAULT '',
    on_date TEXT NOT NULL,
    created_at TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'seen', 'replied')),
    seen_at TEXT,
    doctor_reply TEXT,
    replied_at TEXT,
    dedupe_key TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS vaccinations (
    child_id INTEGER NOT NULL REFERENCES children(id),
    vaccine_id TEXT NOT NULL,  -- id ổn định trong data/vaccine_schedule_vn.json (không phải tên hiển thị)
    dose INTEGER NOT NULL,
    given_on TEXT NOT NULL,
    PRIMARY KEY (child_id, vaccine_id, dose)
);
"""


def connect(path: str | Path) -> sqlite3.Connection:
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    """Tạo bảng, chuyển dữ liệu cũ, và kiểm tra lịch tiêm (file lỗi => dừng khi khởi động)."""
    schedule = vaccines.load_schedule()
    _migrate_vaccinations_to_ids(conn, schedule)
    conn.executescript(SCHEMA)
    conn.commit()


def _migrate_vaccinations_to_ids(conn: sqlite3.Connection, schedule: list[dict]) -> None:
    """DB cũ lưu tên vắc xin (cột `vaccine`); chuyển sang `vaccine_id`. Tên khớp lịch hiện tại được đổi sang id;
    tên không khớp được giữ nguyên (không xóa dữ liệu) và đơn giản là không khớp mũi nào trong lịch."""
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(vaccinations)")}
    if "vaccine" not in cols or "vaccine_id" in cols:
        return
    name_to_id = {s["vaccine"]: s["id"] for s in schedule}
    rows = conn.execute("SELECT child_id, vaccine, dose, given_on FROM vaccinations").fetchall()
    conn.execute("ALTER TABLE vaccinations RENAME TO vaccinations_old")
    conn.executescript(SCHEMA)
    conn.executemany(
        "INSERT OR IGNORE INTO vaccinations (child_id, vaccine_id, dose, given_on) VALUES (?, ?, ?, ?)",
        [(r["child_id"], name_to_id.get(r["vaccine"], r["vaccine"]), r["dose"], r["given_on"]) for r in rows],
    )
    conn.execute("DROP TABLE vaccinations_old")
    conn.commit()


def _round_weight(sex: str, age_days: int, z: float) -> float:
    return round(growth.weight_at_z(z, *growth.get_lms(sex, age_days)), 1)


def seed_demo(conn: sqlite3.Connection, today: date, schedule: list[dict] | None = None) -> bool:
    """Seed 3 bé demo nếu DB còn trống. Trả True nếu đã seed.

    Số đo demo là dữ liệu GIẢ LẬP (sinh từ đường WHO theo z mục tiêu) chỉ để demo; lịch tiêm lấy
    từ data/vaccine_schedule_vn.json (chọn mũi đã tiêm theo quy tắc, không hard-code tên vắc-xin).
    """
    if conn.execute("SELECT COUNT(*) FROM children").fetchone()[0]:
        return False
    schedule = vaccines.load_schedule() if schedule is None else schedule

    demos = [
        # (tên, giới, tuổi ngày, [(tuổi ngày, z mục tiêu)], kiểu tiêm)
        ("Bé An", "girls", 55, [(0, 0.0), (30, 0.2), (55, 0.2)], "newborn"),
        ("Bé Bảo", "boys", 426, [(0, 0.1), (90, 0.0), (180, -0.1), (270, -0.3), (330, -0.5), (426, -1.4)], "all_due"),
        ("Bé Chi", "girls", 1095, [(0, 0.0), (365, 0.2), (730, 0.1), (1095, 0.2)], "skip_last"),
    ]
    for name, sex, age_days, points, vaccine_mode in demos:
        birth = today - timedelta(days=age_days)
        cur = conn.execute("INSERT INTO children (name, sex, birth_date) VALUES (?, ?, ?)", (name, sex, birth.isoformat()))
        child_id = cur.lastrowid
        for pt_age, z in points:
            conn.execute(
                "INSERT INTO measurements (child_id, measured_on, weight_kg) VALUES (?, ?, ?)",
                (child_id, (birth + timedelta(days=pt_age)).isoformat(), _round_weight(sex, pt_age, z)),
            )
        # Demo chỉ ghi các mũi miễn phí (TCMR) có mốc tuổi; mũi dịch vụ để phụ huynh tự đánh dấu.
        free = [s for s in schedule if not vaccines.is_optional(s)]
        due = sorted((s for s in free if s["age_days"] <= age_days), key=lambda s: s["age_days"])
        if vaccine_mode == "newborn":
            given = [s for s in free if s["age_days"] == 0]
        elif vaccine_mode == "skip_last":
            given = due[:-1]  # bỏ lỡ mũi gần nhất => quá hạn
        else:
            given = due
        for s in given:
            conn.execute(
                "INSERT OR IGNORE INTO vaccinations (child_id, vaccine_id, dose, given_on) VALUES (?, ?, ?, ?)",
                (child_id, s["id"], s["dose"], (birth + timedelta(days=s["age_days"])).isoformat()),
            )
    conn.commit()
    return True
