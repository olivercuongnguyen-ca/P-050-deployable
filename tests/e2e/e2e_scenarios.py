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


def bell_count(page: Page) -> int:
    m = re.match(r"(\d+) thông báo", bell_label(page))
    return int(m.group(1)) if m else 0


def open_page(page: Page, path: str, ready_text: str) -> None:
    page.goto(f"{BASE}{path}")
    page.wait_for_load_state("networkidle")
    expect(page.get_by_text(ready_text).filter(visible=True).first).to_be_visible(timeout=15000)


def pick_child(page: Page, name: str) -> None:
    """Đổi bé qua ảnh đại diện góc phải: chạm -> chọn trong danh sách."""
    page.get_by_role("button", name=re.compile("Hồ sơ bé")).click()
    page.get_by_role("radio", name=re.compile(name)).click()
    expect(page.get_by_role("button", name=re.compile(f"Hồ sơ bé: {name}"))).to_be_visible()


def go_nav(page: Page, label: str) -> None:
    """Bấm mục điều hướng đang hiển thị (thanh dưới trên điện thoại, thanh trên trên máy tính)."""
    page.locator('nav[aria-label="Điều hướng chính"]:visible').get_by_role("link", name=label).click()


def set_demo_date(page: Page, iso: str) -> None:
    page.get_by_role("button", name=re.compile("Chế độ demo")).click()
    page.fill("#demo-date", iso)
    page.keyboard.press("Escape")


def cell(page: Page, disease: str, dose: int):
    return page.get_by_role("button", name=re.compile(rf"^{disease}, mũi {dose}:"))


def scenario_1(page: Page) -> None:
    """Bé sơ sinh: lưới theo bệnh, đổi ngày demo -> chuông, ghi nhận/bỏ ghi nhận mũi tiêm."""
    print("\n== Kịch bản 1: bé sơ sinh, sổ tiêm chủng, ngày demo, chuông ==")
    open_page(page, "/vaccines", "Các mốc tiêm theo tuổi")
    pick_child(page, "Bé An")
    before = bell_label(page)
    check("S1 chuông có thông báo ban đầu, ghi rõ là của Bé An", re.search(r"\d+ thông báo tiêm chủng cho Bé An", before) and "sắp đến hạn" in before, before)
    check("S1 header KHÔNG còn nút Gọi 115", page.locator("header a[href='tel:115']").count() == 0)
    check("S1 header không còn mục Hỏi đáp trong điều hướng", page.locator('nav[aria-label="Điều hướng chính"] a', has_text="Hỏi đáp").count() == 0)
    avatar = page.get_by_role("button", name=re.compile("Hồ sơ bé: Bé An"))
    abox = avatar.bounding_box()
    check("S1 ảnh đại diện bé nằm góc phải trên", abox["x"] > page.viewport_size["width"] * 0.7 and abox["y"] < 80, f"x={abox['x']:.0f} y={abox['y']:.0f}")
    page.get_by_role("button", name=re.compile("Hồ sơ bé")).click()
    check("S1 menu hồ sơ liệt kê 3 bé để chọn", page.get_by_role("radio").count() == 3)
    page.keyboard.press("Escape")
    bottom = page.locator('nav[aria-label="Điều hướng chính"]:visible')
    check("S1 điện thoại: chỉ có thanh điều hướng DƯỚI (cố định), thanh trên ẩn",
          bottom.count() == 1 and bottom.evaluate("e => getComputedStyle(e).position") == "fixed")
    labels = [t.strip() for t in bottom.locator("a, button").all_inner_texts()]
    check("S1 thanh dưới có 5 mục, nút 'Hỏi AI' nổi ở giữa", labels == ["Trang chủ", "Tiêm chủng", "Hỏi AI", "Tăng trưởng", "Hồ sơ"], str(labels))
    fab = bottom.get_by_role("button", name="Mở Hỏi AI").bounding_box()
    check("S1 nút 'Hỏi AI' nằm đúng giữa màn hình", abs((fab["x"] + fab["width"] / 2) - page.viewport_size["width"] / 2) < 6)
    check("S1 điện thoại: bong bóng chat nổi ẩn (đã có nút giữa thanh dưới)", page.locator('button[title="Hỏi AI"]').count() == 1 and not page.locator('button[title="Hỏi AI"]').is_visible())
    logo = page.get_by_role("link", name=re.compile("PediSafe, về trang chủ"))
    box, vw = logo.bounding_box(), page.viewport_size["width"]
    check("S1 PediSafe nằm giữa phần đầu trang", abs((box["x"] + box["width"] / 2) - vw / 2) < 12, f"x={box['x']:.0f} w={box['width']:.0f}")
    check("S1 có dòng thời gian với nhãn 'Bé ở đây'", page.get_by_text("Bé ở đây").is_visible())
    rows = page.locator("tbody tr").count()
    check("S1 lưới theo vắc xin: 11 hàng miễn phí + 22 hàng dịch vụ", rows == 33 and page.get_by_role("rowheader", name=re.compile("^Lao")).count() == 1, str(rows))
    expect(cell(page, "5 trong 1", 1)).to_contain_text("Còn 5 ngày")
    check("S1 ô 5 trong 1 mũi 1 'Còn 5 ngày'", True)
    expect(cell(page, "Sởi", 1)).to_contain_text("Sắp tới")
    check("S1 mũi kế tiếp của một bệnh có nhãn xanh 'Sắp tới'", True)
    expect(cell(page, "Lao", 1)).to_contain_text(re.compile(r"Đã tiêm\s*\d\d/\d\d/\d\d"))
    check("S1 ô đã tiêm ghi ngày tiêm", True)
    check("S1 mũi không có hiện dấu '—'", page.locator("td", has_text="—").count() >= 6)

    # Bấm PediSafe giữa đầu trang -> về trang chủ: câu "Việc cần làm"
    logo.click()
    expect(page).to_have_url(re.compile(rf"^{re.escape(BASE)}/?$"))
    expect(page.get_by_role("heading", name="Xin chào ba mẹ của Bé An")).to_be_visible(timeout=8000)
    check("S1 trang chủ có thẻ chào theo bé đang xem", True)
    expect(page.get_by_text(re.compile(r"Cần chú ý · \d+ mục"))).to_be_visible(timeout=8000)
    check("S1 trang chủ có thẻ 'Cần chú ý · N mục'", True)
    expect(page.locator('section[aria-label="Cần chú ý"]').get_by_text(re.compile(r"Còn 5 ngày nữa \(\d\d/\d\d\) đến lịch tiêm"))).to_be_visible(timeout=8000)
    check("S1 trang chủ có câu 'Việc cần làm' dễ hiểu", True)
    page.get_by_role("link", name=re.compile("Xem chi tiết")).click()
    expect(page.get_by_text("Các mốc tiêm theo tuổi")).to_be_visible()

    set_demo_date(page, (date.today() + timedelta(days=3)).isoformat())
    expect(cell(page, "5 trong 1", 1)).to_contain_text("Còn 2 ngày", timeout=8000)
    check("S1 đổi ngày demo -> 'Còn 2 ngày'", True)
    set_demo_date(page, (date.today() + timedelta(days=20)).isoformat())
    expect(cell(page, "5 trong 1", 1)).to_contain_text("Quá hạn", timeout=8000)
    check("S1 ngày demo sau hạn -> 'Quá hạn'", True)
    set_demo_date(page, date.today().isoformat())
    expect(cell(page, "5 trong 1", 1)).to_contain_text("Còn 5 ngày", timeout=8000)

    n_before = bell_count(page)
    cell(page, "Bại liệt uống", 1).click()
    expect(page.get_by_role("dialog")).to_contain_text("Phòng bệnh")
    page.get_by_role("button", name="Bé đã tiêm mũi này rồi").click()
    expect(page.get_by_role("dialog")).to_have_count(0, timeout=8000)
    expect(cell(page, "Bại liệt uống", 1)).to_contain_text("Đã tiêm", timeout=8000)
    expect(page.locator('button[aria-label*="thông báo"]')).to_have_attribute(
        "aria-label", re.compile(rf"^{n_before - 1} thông báo|chưa có thông báo"), timeout=8000)
    check("S1 chạm ô -> ghi nhận đã tiêm -> ô xanh + chuông giảm 1", True)

    cell(page, "Bại liệt uống", 1).click()  # bấm nhầm? bỏ đánh dấu được
    page.get_by_role("button", name=re.compile("Bỏ đánh dấu")).click()
    expect(page.get_by_role("dialog")).to_have_count(0, timeout=8000)
    expect(cell(page, "Bại liệt uống", 1)).to_contain_text("Còn 5 ngày", timeout=8000)
    check("S1 bỏ đánh dấu (bấm nhầm) trả lại trạng thái cũ", True)
    page.screenshot(path=f"{SHOTS}/s1_vaccines.png", full_page=True)

    # Bé đã qua xa mốc cuối: đường thời gian kéo dài bằng đoạn nét đứt, ghi rõ đã qua bao lâu.
    pick_child(page, "Bé Chi")
    expect(page.get_by_test_id("timeline-past")).to_contain_text("Đã qua", timeout=8000)
    here_x = page.get_by_test_id("timeline-here").bounding_box()["x"]
    last_x = page.locator('ol[aria-label="Mốc tiêm theo tuổi"] li').last.bounding_box()["x"]
    check("S1 chuông chỉ nhắc cho bé đang xem (Bé Chi: 1 quá hạn)", re.match(r"1 thông báo tiêm chủng cho Bé Chi: 1 quá hạn, 0 sắp đến hạn", bell_label(page)) is not None, bell_label(page))
    check("S1 bé 3 tuổi: 'Bé ở đây' nằm sau mốc cuối + ghi 'Đã qua N tháng/năm'", here_x > last_x, f"here={here_x:.0f} last={last_x:.0f}")
    open_page(page, "/", "Xin chào ba mẹ")
    check("S1 tuổi hiển thị tự nhiên (không 'tháng ... ngày' khi trên 1 tuổi)", not re.search(r"\d+ tháng \d+ ngày", page.get_by_text(re.compile("^nữ · ")).first.inner_text()))


def scenario_2(page: Page) -> None:
    """Bé 14 tháng: tóm tắt bằng lời, biểu đồ vùng, cảnh báo chững cân, thêm số đo."""
    print("\n== Kịch bản 2: bé 14 tháng, tăng trưởng, chững cân, thêm số đo ==")
    open_page(page, "/growth", "Vùng xanh là mức thường gặp")
    pick_child(page, "Bé Bảo")
    check("S2 Bé Bảo không có nhắc tiêm nào: chuông ghi 'chưa có thông báo'", "Bé Bảo chưa có thông báo" in bell_label(page), bell_label(page))
    expect(page.get_by_text("Cần theo dõi thêm")).to_be_visible(timeout=8000)
    expect(page.get_by_text(re.compile(r"Đo ngày \d\d/\d\d \(hôm nay\) · .* so với lần đo ngày \d\d/\d\d \(\d+ (ngày|tháng) trước\)"))).to_be_visible()
    check("S2 dòng cân nặng nói rõ 'lần đo trước' là ngày nào, bao lâu trước", True)
    expect(page.get_by_text("Bé tăng cân chậm hơn so với lần đo trước")).to_be_visible()
    check("S2 cảnh báo chững cân bằng lời thường", True)
    check("S2 không còn câu 'nặng hơn khoảng N trong 100 bé'", page.get_by_text(re.compile("nặng hơn khoảng")).count() == 0)
    check("S2 không hiện Z/P3..P97 ở phần tóm tắt", page.get_by_text(re.compile(r"Z = |\bP97\b")).count() == 0)
    chart = page.locator('[role="img"][aria-label*="Biểu đồ"]')
    expect(chart).to_be_visible()
    check("S2 biểu đồ có 3 vùng màu (xanh/vàng/đỏ) + đường giữa + đường của bé, không có chú giải riêng",
          chart.locator(".recharts-area").count() == 3 and page.locator('[aria-label="Chú giải biểu đồ"]').count() == 0 and chart.locator(".recharts-line").count() == 2,
          f"areas={chart.locator('.recharts-area').count()} lines={chart.locator('.recharts-line').count()}")
    check("S2 có điểm số đo của bé", chart.locator(".recharts-dot").count() >= 4)
    page.screenshot(path=f"{SHOTS}/s2_growth.png", full_page=True)

    check("S2 trang Tăng trưởng không còn form nhập số đo (đã tách thành trang riêng)", page.locator("#weight").count() == 0)
    expect(page.get_by_role("link", name="+ Thêm chỉ số")).to_be_visible()
    rows_start = page.locator("table tbody tr").count()

    # --- Trang "Thêm chỉ số" riêng: vào từ nút trên trang Tăng trưởng ---
    page.get_by_role("link", name="+ Thêm chỉ số").click()
    expect(page.get_by_role("heading", name="Thêm chỉ số")).to_be_visible(timeout=8000)
    expect(page).to_have_url(re.compile("/indices$"))
    check("S2 nút '+ Thêm chỉ số' ở trang Tăng trưởng mở trang riêng /indices", True)
    expect(page.get_by_text(re.compile(r"Lần đo gần nhất: .* kg \(\d\d/\d\d\)"))).to_be_visible(timeout=8000)
    check("S2 trang nhập chỉ số hiện lần đo gần nhất làm gợi ý", True)

    page.fill("#weight", "abc")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text("Nhập cân nặng từ 0,4 đến 40 kg")).to_be_visible()
    check("S2 validate cân nặng sai", True)

    page.fill("#weight", "")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text("Nhập cân nặng hoặc chiều cao")).to_be_visible()
    page.fill("#height", "5")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text("Nhập chiều cao từ 30 đến 140 cm")).to_be_visible()
    check("S2 validate chiều cao + báo khi bỏ trống cả hai", True)
    page.fill("#height", "76,5")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text(re.compile(r"Đã lưu chiều cao 76\.5 cm"))).to_be_visible(timeout=8000)
    page.get_by_role("link", name="Xem biểu đồ").click()
    expect(page.get_by_role("tab", name="Chiều cao")).to_have_attribute("aria-selected", "true", timeout=8000)
    expect(page.locator('[role="img"][aria-label*="Biểu đồ chiều cao"]').locator(".recharts-dot")).to_have_count(1, timeout=8000)
    check("S2 lưu chiều cao -> 'Xem biểu đồ' mở đúng tab Chiều cao, có 1 điểm", True)
    check("S2 chiều cao: nói rõ chưa so sánh chuẩn WHO, không kết luận", page.get_by_text(re.compile("chưa có kết luận")).count() == 1)
    page.get_by_role("tab", name="Cân nặng").click()

    # Nhập lại ngay trong ngày: thay số đo cũ; sang trang Tăng trưởng thì bảng tự mở, dòng mới được đánh dấu, điểm mới phóng to.
    page.get_by_role("link", name="+ Thêm chỉ số").first.click()
    expect(page.get_by_role("heading", name="Thêm chỉ số")).to_be_visible(timeout=8000)
    page.fill("#weight", "9,2")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text(re.compile(r"Đã cập nhật số đo trong ngày 9\.2 kg"))).to_be_visible(timeout=8000)
    page.get_by_role("link", name="Xem biểu đồ").click()
    expect(page.locator("table tbody tr", has_text="Mới")).to_be_visible(timeout=8000)
    check("S2 bảng số liệu tự mở, dòng mới có nhãn 'Mới'", True)
    check("S2 nhập lại trong ngày không tạo dòng trùng", page.locator("table tbody tr").count() == rows_start, f"{rows_start} -> {page.locator('table tbody tr').count()}")
    check("S2 điểm mới trên biểu đồ được phóng to", chart.locator('circle[r="8"]').count() == 1)

    set_demo_date(page, (date.today() + timedelta(days=30)).isoformat())
    expect(page.locator("table tbody tr").first).to_be_visible(timeout=10000)  # trang tải lại dữ liệu khi đổi ngày demo
    rows_before = page.locator("table tbody tr").count()
    page.get_by_role("link", name="+ Thêm chỉ số").first.click()
    expect(page.get_by_role("heading", name="Thêm chỉ số")).to_be_visible(timeout=8000)
    page.fill("#weight", "9,6")
    page.get_by_role("button", name="Lưu số đo").click()
    expect(page.get_by_text(re.compile(r"Đã lưu 9\.6 kg"))).to_be_visible(timeout=8000)
    page.get_by_role("link", name="Xem biểu đồ").click()
    expect(page.locator("table td", has_text="9.6")).to_be_visible(timeout=8000)
    check("S2 thêm số đo ở ngày khác -> thêm dòng mới", page.locator("table tbody tr").count() == rows_before + 1,
          f"{rows_before} -> {page.locator('table tbody tr').count()}")
    set_demo_date(page, date.today().isoformat())

    # Trang chủ tóm tắt cân nặng bằng số lớn + lời thường
    go_nav(page, "Trang chủ")
    home_card = page.locator('section[aria-labelledby="growth-title"]')  # chỉ có trên trang chủ
    expect(home_card.get_by_text("kg", exact=True)).to_be_visible(timeout=8000)
    check("S2 trang chủ không còn câu bách phân vị", home_card.get_by_text(re.compile("nặng hơn khoảng")).count() == 0)
    check("S2 trang chủ có hai ô Cân nặng / Chiều cao + nút 'Cập nhật chỉ số'",
          home_card.get_by_text("Chiều cao").count() >= 1 and page.get_by_role("link", name="Cập nhật chỉ số").count() == 1)
    page.get_by_role("link", name="Cập nhật chỉ số").click()
    expect(page.get_by_role("heading", name="Thêm chỉ số")).to_be_visible(timeout=8000)
    check("S2 từ trang chủ, 'Cập nhật chỉ số' mở trang Thêm chỉ số", True)
    go_nav(page, "Hồ sơ")
    expect(page.get_by_role("heading", name="Hồ sơ của bé")).to_be_visible(timeout=8000)
    page.get_by_role("link", name="Cập nhật chỉ số").click()
    expect(page.get_by_role("heading", name="Thêm chỉ số")).to_be_visible(timeout=8000)
    check("S2 từ trang Hồ sơ, 'Cập nhật chỉ số' cũng mở trang Thêm chỉ số", True)
    go_nav(page, "Trang chủ")
    page.get_by_role("link", name="Thêm chỉ số").first.click()
    expect(page.get_by_role("heading", name="Thêm chỉ số")).to_be_visible(timeout=8000)
    check("S2 lối tắt 'Thêm chỉ số' trên trang chủ (điện thoại) mở trang Thêm chỉ số", True)


def scenario_3(page: Page) -> None:
    """Chat: cờ đỏ -> banner đỏ; hỏi liều -> thẻ chặn không có số ml."""
    print("\n== Kịch bản 3: chat cờ đỏ + chặn liều ==")
    open_page(page, "/", "Xin chào ba mẹ")
    expect(page.get_by_role("dialog")).to_have_count(0)
    page.get_by_role("button", name="Mở Hỏi AI").click()
    expect(page.get_by_role("dialog")).to_contain_text("Hỏi AI")
    check("S3 bấm bong bóng nổi -> mở khung hỏi đáp", True)
    intro = page.get_by_role("dialog")
    check("S3 mở đầu bằng lời chào của trợ lý (không liệt kê điều bot không làm)",
          "Xin chào ba mẹ" in intro.inner_text() and "không đưa liều" not in intro.inner_text() and "Mình là trợ lý PediSafe" in intro.inner_text()
          and "Bạn có thể hỏi" not in intro.inner_text())
    check("S3 chat đầy đủ màn hình trên điện thoại, có nút quay lại và nút 115 như mock",
          intro.bounding_box()["width"] >= page.viewport_size["width"] - 1 and intro.get_by_role("link", name="Gọi cấp cứu 115").get_attribute("href") == "tel:115")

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

    # Hỏi làm rõ khi thiếu thông tin, rồi trả lời tiếp (bot nhớ câu trước)
    answers_before = page.get_by_text("không thay thế tư vấn của bác sĩ").count()
    ask("bé bị ốm")
    expect(page.get_by_text("bé đang gặp vấn đề gì")).to_be_visible(timeout=10000)
    check("S3 câu mơ hồ -> bot hỏi lại 'bé đang gặp vấn đề gì' kèm lựa chọn nhanh", page.get_by_role("group", name="Chọn nhanh").get_by_role("button").count() >= 5)
    page.get_by_role("group", name="Chọn nhanh").get_by_role("button", name="Bé bị sốt").click()
    expect(page.get_by_text(re.compile("sốt bao nhiêu độ"))).to_be_visible(timeout=10000)
    check("S3 chọn 'Bé bị sốt' -> bot hỏi tiếp nhiệt độ + thời gian sốt", True)
    ask("38,5 độ từ tối qua, bé vẫn chơi")
    expect(page.get_by_text("không thay thế tư vấn của bác sĩ")).to_have_count(answers_before + 1, timeout=15000)
    check("S3 trả lời câu hỏi làm rõ -> bot đưa hướng dẫn (hiểu cả câu trước)", True)

    # Hỏi số liệu của bé: lấy từ hồ sơ, có đường dẫn tới trang chi tiết
    page.get_by_role("button", name="Cân nặng của bé có bình thường không?").last.click()
    expect(page.get_by_text(re.compile("Tình hình của Bé"))).to_have_count(1, timeout=10000)
    check("S3 hỏi 'cân nặng có bình thường không' -> thẻ tình hình có mục Cân nặng + liên kết biểu đồ",
          page.get_by_role("link", name=re.compile("Xem biểu đồ tăng trưởng")).count() == 1)
    page.get_by_role("button", name="Bé đã tiêm đủ chưa?").last.click()
    expect(page.get_by_text(re.compile("Tình hình của Bé"))).to_have_count(2, timeout=10000)
    check("S3 hỏi 'đã tiêm đủ chưa' -> mục Tiêm chủng + liên kết sổ tiêm chủng",
          page.get_by_role("link", name=re.compile("Xem sổ tiêm chủng")).count() == 1)
    page.get_by_role("link", name=re.compile("Xem sổ tiêm chủng")).click()
    expect(page).to_have_url(re.compile("/vaccines$"))
    expect(page.get_by_role("dialog")).to_have_count(0)
    check("S3 bấm liên kết trong chat -> sang trang chi tiết và đóng khung chat", True)
    page.get_by_role("button", name="Mở Hỏi AI").click()
    expect(page.locator('[role="log"]')).to_contain_text("bé 2 tháng sốt 38,5 độ")
    check("S3 đóng rồi mở lại bong bóng: cuộc trò chuyện vẫn còn", True)
    page.get_by_role("button", name="Đóng Hỏi AI").click()

    open_page(page, "/", "Xin chào ba mẹ")  # sau khi bấm liên kết trong chat, đang ở trang Tiêm chủng
    check("S3 trang chủ điện thoại có thẻ lối tắt đúng 4 nút: Hỏi AI, Tiêm chủng, Tăng trưởng, Thêm chỉ số", page.locator('section[aria-label="Lối tắt"]').get_by_text(re.compile("^(Hỏi AI|Tiêm chủng|Tăng trưởng|Thêm chỉ số)$")).count() == 4)
    check("S3 không có nút 'Gọi cấp cứu 115' thừa ở trang chủ", page.get_by_text("Gọi cấp cứu 115").count() == 0)
    check("S3 không còn chân trang 'công cụ tham khảo'", page.get_by_text("công cụ tham khảo").count() == 0)


def scenario_4(browser) -> None:
    """Hai vai trò: phụ huynh nhắn dấu hiệu nguy hiểm -> ca tự đến trang bác sĩ -> bác sĩ xem/trả lời -> phụ huynh thấy."""
    print("\n== Kịch bản 4: trang bác sĩ nhận ca khi phát hiện nguy hiểm / cảnh báo ==")
    doctor = browser.new_page(viewport={"width": 375, "height": 812})
    parent = browser.new_page(viewport={"width": 375, "height": 812})
    try:
        doctor.goto(f"{BASE}/doctor")
        doctor.wait_for_load_state("networkidle")
        expect(doctor.get_by_role("heading", name="Ca cần bác sĩ")).to_be_visible(timeout=15000)
        expect(doctor.get_by_label("Hồ sơ bác sĩ")).to_contain_text("BS.", timeout=10000)
        check("S4 trang bác sĩ có đúng 1 hồ sơ bác sĩ (demo, không đăng nhập)", doctor.get_by_label("Hồ sơ bác sĩ").count() == 1)
        check("S4 trang bác sĩ tách khỏi giao diện phụ huynh (không có chọn bé / bong bóng chat)",
              doctor.get_by_role("button", name=re.compile("Hồ sơ bé")).count() == 0 and doctor.get_by_role("button", name="Mở Hỏi AI").count() == 0)
        warn = doctor.locator('[data-testid="case-card"][data-severity="warning"]').first
        expect(warn).to_contain_text("Chững cân", timeout=10000)
        check("S4 ca cảnh báo tăng trưởng (Bé Bảo chững cân) đã có sẵn ở trang bác sĩ", True)
        emergencies_before = doctor.locator('[data-testid="case-card"][data-severity="emergency"]').count()

        # Phụ huynh nhắn dấu hiệu nguy hiểm
        open_page(parent, "/", "Xin chào ba mẹ")
        parent.get_by_role("button", name="Mở Hỏi AI").click()
        parent.fill("#chat-input", "bé 2 tháng sốt 38,5 độ, bú kém")
        parent.get_by_role("button", name="Gửi").click()
        live = parent.get_by_test_id("doctor-live")
        expect(live).to_contain_text("Đang chờ bác sĩ xem", timeout=10000)
        check("S4 phụ huynh: banner đỏ báo 'Đã báo cho bác sĩ… đang chờ'", "BS." in live.inner_text())

        # Ca tự đến trang bác sĩ (không tải lại trang)
        all_emergencies = doctor.locator('[data-testid="case-card"][data-severity="emergency"]')
        expect(all_emergencies).to_have_count(emergencies_before + 1, timeout=15000)
        new_case = all_emergencies.filter(has_text="Bé An")
        expect(doctor.get_by_text("Ca mới vừa đến")).to_be_visible()
        check("S4 ca khẩn cấp tự đến trang bác sĩ trong vài giây, có đánh dấu 'Ca mới vừa đến'", True)
        top = new_case.first
        expect(top).to_contain_text("bú kém")
        check("S4 ca hiện lời nhắn gốc của phụ huynh + lý do cờ đỏ", "sốt" in top.inner_text() and "3 tháng" in top.inner_text())
        check("S4 ca khẩn cấp xếp trên ca cảnh báo", doctor.locator('[data-testid="case-card"]').first.get_attribute("data-severity") == "emergency")

        # Bác sĩ đánh dấu đã xem -> phụ huynh thấy
        top.get_by_role("button", name="Đánh dấu đã xem").click()
        expect(top).to_have_attribute("data-status", "seen", timeout=8000)
        expect(live).to_contain_text("đã xem ca của bé", timeout=15000)
        check("S4 bác sĩ bấm 'đã xem' -> phụ huynh thấy 'đã xem' (cập nhật trực tiếp)", True)

        # Bác sĩ trả lời -> phụ huynh thấy lời nhắn
        top.get_by_role("button", name="Nhắn cho phụ huynh").click()
        top.get_by_role("group", name="Mẫu trả lời nhanh").get_by_role("button").first.click()
        top.get_by_role("button", name="Gửi cho phụ huynh").click()
        expect(top).to_have_attribute("data-status", "replied", timeout=8000)
        expect(top).to_contain_text("Đã nhắn cho phụ huynh")
        expect(live).to_contain_text("đã nhắn lại", timeout=15000)
        expect(live).to_contain_text("cơ sở y tế gần nhất")
        check("S4 bác sĩ gửi lời nhắn -> phụ huynh thấy ngay trong khung chat", True)

        # Trang chủ phụ huynh có thẻ "Liên hệ bác sĩ"
        parent.get_by_role("button", name="Đóng Hỏi AI").click()
        card = parent.get_by_test_id("parent-case").first
        expect(card).to_contain_text("Bác sĩ đã nhắn lại", timeout=10000)
        check("S4 trang chủ phụ huynh có thẻ 'Liên hệ bác sĩ' với lời nhắn của bác sĩ", "BS." in parent.get_by_role("heading", name="Liên hệ bác sĩ").locator("xpath=..").inner_text())

        # Cùng một câu nhắn lại không tạo thêm ca
        parent.get_by_role("button", name="Mở Hỏi AI").click()
        parent.fill("#chat-input", "bé 2 tháng sốt 38,5 độ, bú kém")
        parent.get_by_role("button", name="Gửi").click()
        expect(parent.get_by_test_id("doctor-live")).to_have_count(2, timeout=10000)
        doctor.wait_for_timeout(5000)
        doctor.get_by_role("tab", name="Tất cả").click()
        check("S4 nhắn lại đúng câu cũ không tạo ca trùng", doctor.locator('[data-testid="case-card"][data-severity="emergency"]').count() == emergencies_before + 1)

        sw, cw = doctor.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        check("S4 trang bác sĩ không cuộn ngang ở 375px", sw <= cw, f"{sw}>{cw}")
        doctor.screenshot(path=f"{SHOTS}/s4_doctor.png", full_page=True)
    finally:
        doctor.close()
        parent.close()


def scenario_5(browser) -> None:
    """Máy tính (1280px): thanh điều hướng TRÊN + bong bóng chat nổi; không có thanh dưới. Trang Hồ sơ."""
    print("\n== Kịch bản 5: bố cục máy tính + trang Hồ sơ ==")
    page = browser.new_page(viewport={"width": 1280, "height": 800})
    try:
        open_page(page, "/", "Xin chào ba mẹ")
        top = page.locator('nav[aria-label="Điều hướng chính"]:visible')
        check("S5 máy tính: chỉ thấy thanh điều hướng trên, 4 mục",
              top.count() == 1 and [t.strip() for t in top.locator("a").all_inner_texts()] == ["Trang chủ", "Tiêm chủng", "Tăng trưởng", "Hồ sơ"]
              and top.evaluate("e => getComputedStyle(e).position") != "fixed")
        check("S5 máy tính: không có thẻ lối tắt (đã có thanh điều hướng trên cùng)", not page.locator('section[aria-label="Lối tắt"]').is_visible())
        check("S5 máy tính: không có nút 'Hỏi AI' giữa thanh dưới, có bong bóng chat nổi",
              page.get_by_role("button", name="Hỏi AI", exact=True).count() == 0 and page.get_by_role("button", name="Mở Hỏi AI").is_visible())
        page.get_by_role("button", name="Mở Hỏi AI").click()
        expect(page.get_by_role("dialog")).to_contain_text("Hỏi AI")
        page.get_by_role("button", name="Đóng Hỏi AI").click()
        top.get_by_role("link", name="Hồ sơ").click()
        expect(page.get_by_role("heading", name="Hồ sơ của bé")).to_be_visible(timeout=8000)
        body = page.locator("main").inner_text()
        check("S5 trang Hồ sơ: ngày sinh, cân nặng, chiều cao, tiêm chủng", all(k in body for k in ("Ngày sinh", "Cân nặng mới nhất", "Chiều cao mới nhất", "Tiêm chủng")))
        sw, cw = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
        check("S5 máy tính không cuộn ngang", sw <= cw)
        page.screenshot(path=f"{SHOTS}/s5_desktop_profile.png")
    finally:
        page.close()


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
                check(f"{fn.__name__} chạy hết", False, " ".join(str(exc).splitlines()[:6])[:500])
                page.screenshot(path=f"{SHOTS}/{fn.__name__}_failure.png", full_page=True)
        for path in ("/", "/vaccines", "/growth", "/profile", "/indices"):
            no_horizontal_scroll(page, path)
        try:
            scenario_5(browser)
        except Exception as exc:  # noqa: BLE001
            check("scenario_5 chạy hết", False, " ".join(str(exc).splitlines()[:6])[:500])
        try:
            scenario_4(browser)
        except Exception as exc:  # noqa: BLE001
            check("scenario_4 chạy hết", False, " ".join(str(exc).splitlines()[:6])[:500])
        check("Không có lỗi console", not errors, "; ".join(errors)[:300])
        browser.close()
    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} kiểm tra đạt")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
