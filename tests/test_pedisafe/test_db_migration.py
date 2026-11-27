"""Old DBs stored the vaccine display name; init_db moves them to the stable vaccine_id."""
from src.pedisafe import db as pdb

OLD_SCHEMA = """
CREATE TABLE children (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, sex TEXT NOT NULL, birth_date TEXT NOT NULL);
CREATE TABLE vaccinations (child_id INTEGER NOT NULL REFERENCES children(id), vaccine TEXT NOT NULL,
    dose INTEGER NOT NULL, given_on TEXT NOT NULL, PRIMARY KEY (child_id, vaccine, dose));
"""


def test_init_db_migrates_names_to_ids_and_keeps_unknown_rows():
    conn = pdb.connect(":memory:")
    conn.executescript(OLD_SCHEMA)
    conn.execute("INSERT INTO children (name, sex, birth_date) VALUES ('Bé', 'girls', '2026-01-01')")
    conn.executemany("INSERT INTO vaccinations VALUES (1, ?, ?, '2026-01-01')",
                     [("BCG (lao)", 1), ("Bại liệt uống (OPV)", 2), ("Tên cũ đã bỏ", 1)])
    conn.commit()

    pdb.init_db(conn)
    pdb.init_db(conn)  # idempotent

    cols = {r["name"] for r in conn.execute("PRAGMA table_info(vaccinations)")}
    assert "vaccine_id" in cols and "vaccine" not in cols
    rows = {(r["vaccine_id"], r["dose"]) for r in conn.execute("SELECT vaccine_id, dose FROM vaccinations")}
    assert rows == {("bcg", 1), ("opv", 2), ("Tên cũ đã bỏ", 1)}


def test_fresh_db_uses_vaccine_id():
    conn = pdb.connect(":memory:")
    pdb.init_db(conn)
    cols = {r["name"] for r in conn.execute("PRAGMA table_info(vaccinations)")}
    assert "vaccine_id" in cols and "vaccine" not in cols
