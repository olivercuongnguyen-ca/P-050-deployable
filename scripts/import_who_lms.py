"""Import WHO weight-for-age LMS (daily, 0-5 years) -> data/who_lms/wfa_{boys,girls}.csv

Source: WHO Child Growth Standards, weight-for-age "expanded tables" (z-score xlsx),
downloaded to data/raw/who/. Values are copied verbatim (only float noise is
normalised); nothing is invented or interpolated.

Usage: python scripts/import_who_lms.py
Stdlib only (no openpyxl).
"""
import csv
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "who"
OUT = ROOT / "data" / "who_lms"
SEXES = ("boys", "girls")
MAX_DAY = 1856  # WHO standard covers 0..1856 days (~61 months)


def _col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_sheet(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
                      for si in root.findall("m:si", NS)]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iterfind(".//m:row", NS):
        cells = {}
        for c in row.findall("m:c", NS):
            v = c.find("m:v", NS)
            if v is not None:
                cells[_col(c.get("r"))] = shared[int(v.text)] if c.get("t") == "s" else v.text
        if cells:
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
    return rows


def convert(sex: str) -> Path:
    src = RAW / f"wfa-{sex}-zscore-expanded-tables.xlsx"
    if not src.exists():
        raise SystemExit(f"missing raw file: {src}")
    rows = read_sheet(src)
    header = rows[0]
    try:
        idx = [header.index(h) for h in ("Day", "L", "M", "S")]
    except ValueError:
        raise SystemExit(f"{src.name}: expected columns Day, L, M, S; got {header}")
    out_rows = [[str(int(float(r[idx[0]])))] + [repr(float(r[i])) for i in idx[1:]] for r in rows[1:]]
    days = [int(r[0]) for r in out_rows]
    if days != list(range(MAX_DAY + 1)):
        raise SystemExit(f"{src.name}: days are not a contiguous 0..{MAX_DAY}")
    OUT.mkdir(parents=True, exist_ok=True)
    dst = OUT / f"wfa_{sex}.csv"
    with dst.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["age_days", "L", "M", "S"])
        w.writerows(out_rows)
    print(f"{dst.relative_to(ROOT)}: {len(out_rows)} rows (age_days 0..{MAX_DAY})")
    return dst


if __name__ == "__main__":
    for s in SEXES:
        convert(s)
    sys.exit(0)
