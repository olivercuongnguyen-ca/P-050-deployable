"""E2E 3 kịch bản demo PediSafe (Playwright, skill webapp-testing). KHÔNG chạy bởi pytest.

Chạy (backend :8000 + frontend :3000, DB mới để seed ổn định):
  rm -f /tmp/pedisafe_e2e.db
  python <skill>/scripts/with_server.py \
    --server "PEDISAFE_DB_PATH=/tmp/pedisafe_e2e.db .venv/bin/uvicorn src.main:app --port 8000" --port 8000 \
    --server "npm --prefix frontend run dev" --port 3000 \
    -- python tests/e2e/e2e_scenarios.py
Cần: pip install playwright && playwright install chromium (không nằm trong requirements.txt).
"""
import os
import re
import sys
from datetime import date, timedelta

from playwright.sync_api import Page, expect, sync_playwright

BASE = os.environ.get("E2E_BASE_URL", "http://localhost:3000")
SHOTS = os.environ.get("E2E_SHOTS", "/tmp")
results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


def bell_label(page: Page) -> str:
    return page.locator('button[aria-label*="thông báo"]').get_attribute("aria-label") or ""


def wait_ready(page: Page) -> None:
    page.goto(BASE)
    page.wait_for_load_state("networkidle")
    expect(page.get_by_role("heading", name="Tiêm chủng")).to_be_visible()
    expect(page.get_by_text("Đánh dấu đã tiêm").first).to_be_visible(timeout=15000)


def pick_child(page: Page, name: str) -> None:
    page.locator("#child-select").click()
    page.get_by_role("option", name=name).click()


def scenario_1(page: Page) -> None:
    """Đổi ngày demo -> chuông báo mũi của bé sơ sinh."""
    print("\n== Kịch bản 1: bé sơ sinh, ngày demo, chuông, đánh dấu đã tiêm ==")
    wait_ready(page)
    pick_child(page, "Bé An")
    before = bell_label(page)
    check("S1 chuông có thông báo ban đầu", re.search(r"\d+ thông báo", before) and "sắp đến hạn" in before, before)
    check("S1 mũi sắp đến hạn hiện 'Còn 5 ngày'", page.get_by_text("Còn 5 ngày").count() >= 1)

    later = (date.today() + timedelta(days=3)).isoformat()
    page.fill("#demo-date", later)
    expect(page.get_by_text("Còn 2 ngày").first).to_be_visible(timeout=8000)
    check("S1 đổi ngày demo -> 'Còn 2 ngày'", True)

    page.fill("#demo-date", (date.today() + timedelta(days=20)).isoformat())
    expect(page.get_by_text(re.compile(r"Quá hạn \d+ ngày")).first).to_be_visible(timeout=8000)
    check("S1 ngày demo sau hạn -> 'Quá hạn N ngày'", True)

    page.fill("#demo-date", date.today().isoformat())
    expect(page.get_by_text("Còn 5 ngày").first).to_be_visible(timeout=8000)
    n_before = int(re.search(r"(\d+) thông báo", bell_label(page)).group(1))
    page.get_by_role("button", name=re.compile("Đánh dấu đã tiêm: Bại liệt")).click()
    expect(page.get_by_role("button", name=re.compile("Đánh dấu đã tiêm: Bại liệt"))).to_have_count(0, timeout=8000)
    try:  # chuông cập nhật sau khi gọi lại /notifications, nên chờ thay vì đọc ngay
        expect(page.locator('button[aria-label*="thông báo"]')).to_have_attribute(
            "aria-label", re.compile(rf"^{n_before - 1} thông báo|^Không có thông báo"), timeout=8000)
        check("S1 đánh dấu đã tiêm -> chuông giảm 1", True)
    except AssertionError:
        check("S1 đánh dấu đã tiêm -> chuông giảm 1", False, f"trước={n_before}, sau={bell_label(page)}")
    page.screenshot(path=f"{SHOTS}/s1_vaccines.png", full_page=True)


def scenario_2(page: Page) -> None:
    """Bé 14 tháng -> biểu đồ + cảnh báo chững cân; thêm số đo."""
    print("\n== Kịch bản 2: bé 14 tháng, biểu đồ, chững cân, thêm số đo ==")
    wait_ready(page)
    pick_child(page, "Bé Bảo")
    expect(page.get_by_text("Chững cân")).to_be_visible(timeout=8000)
    check("S2 cảnh báo chững cân", True)
    expect(page.get_by_text(re.compile(r"Bách phân vị \d+ so với trẻ cùng tuổi"))).to_be_visible()
    check("S2 dòng bách phân vị", True)
    chart = page.locator('[role="img"][aria-label*="Biểu đồ"]')
    expect(chart).to_be_visible()
    check("S2 biểu đồ có 6 đường (5 WHO + bé)", chart.locator(".recharts-line").count() == 6, str(chart.locator(".recharts-line").count()))
    check("S2 có điểm số đo của bé", chart.locator(".recharts-dot").count() >= 4)
    page.screenshot(path=f"{SHOTS}/s2_growth.png", full_page=True)

    page.fill("#weight", "abc")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text("Nhập cân nặng từ 0,4 đến 40 kg")).to_be_visible()
    check("S2 validate cân nặng sai", True)

    # Nhập lại số đo ngay trong ngày: thay số đo cũ, bảng tự mở, dòng mới được đánh dấu, điểm mới được phóng to.
    rows_before = page.locator("table tbody tr").count()
    page.fill("#weight", "9,2")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text(re.compile(r"Đã cập nhật số đo trong ngày 9\.2 kg"))).to_be_visible(timeout=8000)
    expect(page.locator("table tbody tr", has_text="Mới")).to_be_visible()
    check("S2 bảng số liệu tự mở, dòng mới có nhãn 'Mới'", True)
    check("S2 nhập lại trong ngày không tạo điểm trùng", page.locator("table tbody tr").count() == rows_before,
          f"{rows_before} -> {page.locator('table tbody tr').count()}")
    check("S2 điểm mới trên biểu đồ được phóng to", page.locator('[role="img"] circle[r="8"]').count() == 1)

    later = (date.today() + timedelta(days=30)).isoformat()
    page.fill("#demo-date", later)
    page.wait_for_load_state("networkidle")
    page.fill("#weight", "9,6")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text(re.compile(r"Đã lưu 9\.6 kg"))).to_be_visible(timeout=8000)
    check("S2 thêm số đo mới thành công", True)
    if page.locator("details").get_attribute("open") is None:  # bảng tự mở sau khi lưu; chỉ bấm khi đang đóng
        page.get_by_text("Xem bảng số liệu").click()
    expect(page.locator("table td", has_text="9.6")).to_be_visible()
    check("S2 số đo mới có trong bảng số liệu", True)


def scenario_3(page: Page) -> None:
    """Chat: cờ đỏ -> banner đỏ; hỏi liều -> thẻ chặn không có số ml."""
    print("\n== Kịch bản 3: chat cờ đỏ + chặn liều ==")
    page.goto(f"{BASE}/chat")
    page.wait_for_load_state("networkidle")
    expect(page.locator("#child-select")).to_contain_text("Bé", timeout=15000)

    def ask(text: str) -> None:
        page.fill("#chat-input", text)
        page.get_by_role("button", name="Gửi").click()

    ask("bé 2 tháng sốt 38,5 độ")
    banner = page.locator('[role="alert"]', has_text="hãy gọi 115")
    expect(banner).to_be_visible(timeout=10000)
    call = banner.get_by_role("link", name=re.compile("Gọi 115"))
    check("S3 banner đỏ + nút Gọi 115", call.get_attribute("href") == "tel:115")
    check("S3 banner không có thẻ chăm sóc/liều", "mg" not in banner.inner_text() and "ml" not in banner.inner_text())
    page.screenshot(path=f"{SHOTS}/s3_emergency.png", full_page=True)

    ask("bé uống mấy ml hapacol")
    # exact=True: tránh khớp đoạn giới thiệu "Mình không đưa liều thuốc; ..." (get_by_text không phân biệt hoa thường)
    expect(page.get_by_text("Không đưa liều thuốc", exact=True)).to_be_visible(timeout=10000)
    log_text = page.locator('[role="log"]').inner_text()
    assistant_part = log_text.split("bé uống mấy ml hapacol", 1)[1]
    check("S3 thẻ 'Không đưa liều thuốc'", "Không đưa liều thuốc" in assistant_part)
    check("S3 thẻ chặn liều kèm thẻ chăm sóc 'Sốt'", re.search(r"\bSốt\b", assistant_part) is not None, assistant_part[:120])
    check("S3 thẻ chặn liều KHÔNG có số kèm ml/mg/viên/gói/giọt",
          not re.search(r"\d+(?:[.,]\d+)?\s*(ml|mg|mcg|viên|gói|giọt)\b", assistant_part, re.I), assistant_part[:200])
    page.screenshot(path=f"{SHOTS}/s3_dosage.png", full_page=True)

    ask("bé 8 tháng sổ mũi nên làm gì?")
    expect(page.get_by_text("không thay thế tư vấn của bác sĩ")).to_be_visible(timeout=10000)
    check("S3 câu thường -> trả lời + disclaimer", True)


def no_horizontal_scroll(page: Page, path: str) -> None:
    page.goto(f"{BASE}{path}")
    page.wait_for_load_state("networkidle")
    sw, cw = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
    check(f"Không cuộn ngang ở 375px ({path or '/'})", sw <= cw, f"{sw}>{cw}")


def main() -> int:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 375, "height": 812})
        errors: list[str] = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        for fn in (scenario_1, scenario_2, scenario_3):
            try:
                fn(page)
            except Exception as exc:  # noqa: BLE001
                check(f"{fn.__name__} chạy hết", False, str(exc).splitlines()[0][:300])
                page.screenshot(path=f"{SHOTS}/{fn.__name__}_failure.png", full_page=True)
        no_horizontal_scroll(page, "/")
        no_horizontal_scroll(page, "/chat")
        check("Không có lỗi console", not errors, "; ".join(errors)[:300])
        browser.close()
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} kiểm tra đạt")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
