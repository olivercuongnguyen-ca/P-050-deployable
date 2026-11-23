"""Tool đồng bộ Ma trận Nguồn Dữ liệu Y tế từ Google Sheets về repository cục bộ.

Nguồn: https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0
Đầu ra: docs/data_sources_catalog.csv
"""

from __future__ import annotations

import csv
import io
import ssl
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "docs" / "data_sources_catalog.csv"
URL = (
    "https://docs.google.com/spreadsheets/d/"
    "1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/export?format=csv&gid=0"
)
CORE_COL_INDICES = (0, 1, 3, 5)  # Chức năng, Tên nguồn, Nội dung, URL


def _trim_trailing_empty_columns(rows: list[list[str]]) -> list[list[str]]:
    """Cắt các cột rỗng thừa ở cuối bảng (thường sinh ra khi export Google Sheets)."""
    if not rows:
        return rows
    header = rows[0]
    last_non_empty = len(header)
    while last_non_empty > 0 and not header[last_non_empty - 1].strip():
        last_non_empty -= 1
    if last_non_empty == 0:
        return rows
    return [row[:last_non_empty] for row in rows]


def sync_google_sheet(url: str = URL, output_path: Path = OUTPUT_PATH) -> int:
    """Tải CSV từ Google Sheets qua HTTPS (xác thực TLS mặc định) và lưu file sạch."""
    print("Đang tải dữ liệu từ Google Sheets...")
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "PediSafe-AI-Sync/1.0"})
    with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
        data = resp.read().decode("utf-8")

    all_rows = list(csv.reader(io.StringIO(data)))
    if not all_rows:
        raise ValueError("Google Sheets trả về CSV rỗng.")

    # Giữ dòng header và các dòng có thông tin thực tế ở các cột cốt lõi
    clean_rows = [all_rows[0]]
    for row in all_rows[1:]:
        core_content = [row[i].strip() for i in CORE_COL_INDICES if i < len(row)]
        if any(core_content):
            clean_rows.append(row)

    clean_rows = _trim_trailing_empty_columns(clean_rows)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(clean_rows)

    print(
        f"Đã cập nhật thành công {len(clean_rows)} dòng "
        f"(1 tiêu đề + {len(clean_rows) - 1} nguồn dữ liệu) vào {output_path}!"
    )
    return len(clean_rows) - 1


if __name__ == "__main__":
    sync_google_sheet()
