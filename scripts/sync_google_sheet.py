"""Tool đồng bộ Ma trận Nguồn Dữ liệu Y tế từ Google Sheets về repository cục bộ.

Nguồn: https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0
Đầu ra: docs/data_sources_catalog.csv
"""

import csv
import io
import ssl
import urllib.request

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

URL = "https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/export?format=csv&gid=0"

print("Đang tải dữ liệu từ Google Sheets...")
req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
    data = resp.read().decode("utf-8")

reader = csv.reader(io.StringIO(data))
all_rows = list(reader)

# Giữ dòng header và các dòng có thông tin thực tế (tên nguồn, chức năng hoặc URL)
clean_rows = [all_rows[0]]
for row in all_rows[1:]:
    # Kiểm tra các cột cốt lõi: Chức năng (0), Tên nguồn (1), Nội dung (3), URL (5)
    core_content = [row[i].strip() for i in [0, 1, 3, 5] if i < len(row)]
    if any(core_content):
        clean_rows.append(row)

output_path = "docs/data_sources_catalog.csv"
with open(output_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerows(clean_rows)

print(f"Đã cập nhật thành công {len(clean_rows)} dòng (1 tiêu đề + {len(clean_rows)-1} nguồn dữ liệu) vào {output_path}!")
