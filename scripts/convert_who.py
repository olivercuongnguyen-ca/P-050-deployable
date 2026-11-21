"""Convert WHO weight-for-age z-score xlsx (data/raw/who) to clean CSV (data/processed/who).

Stdlib only (no openpyxl). Re-run any time: python scripts/convert_who.py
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
OUT = ROOT / "data" / "processed" / "who"
SEXES = {"boys": "wfa_boys", "girls": "wfa_girls"}


def col_index(ref: str) -> int:
    letters = re.match(r"[A-Z]+", ref).group()
    n = 0
    for ch in letters:
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_sheet(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            shared = ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")) for si in root.findall("m:si", NS)]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iterfind(".//m:row", NS):
        cells = {}
        for c in row.findall("m:c", NS):
            v = c.find("m:v", NS)
            if v is None:
                continue
            cells[col_index(c.get("r"))] = shared[int(v.text)] if c.get("t") == "s" else v.text
        if cells:
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for sex, prefix in SEXES.items():
        src = next(RAW.glob(f"{prefix}_0-to-5-years_zscores.xlsx"), None)
        if src is None:
            print(f"missing raw file for {sex} in {RAW}", file=sys.stderr)
            return 1
        rows = read_sheet(src)
        header = ["month" if h == "Month" else h for h in rows[0]]
        body = [[repr(float(v)) if i else str(int(float(v))) for i, v in enumerate(r)] for r in rows[1:]]
        dst = OUT / f"{prefix}.csv"
        with dst.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(body)
        print(f"{dst.relative_to(ROOT)}: {len(body)} rows, columns={header}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
