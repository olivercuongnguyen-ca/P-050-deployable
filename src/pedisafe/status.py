"""Tóm tắt tình hình của bé (cân nặng + lịch tiêm) từ dữ liệu trong hồ sơ. Thuần tất định, không dùng LLM."""
from datetime import date, timedelta

STALE_MEASUREMENT_DAYS = 60

GROWTH_LINES = {
    "underweight": "Cân nặng thấp hơn nhiều so với đa số bé cùng tuổi và giới.",
    "overweight": "Cân nặng cao hơn nhiều so với đa số bé cùng tuổi và giới.",
    "faltering": "Bé tăng cân chậm hơn so với lần đo trước.",
}
SCREENING_NOTE = "Đây là cảnh báo sàng lọc, không phải chẩn đoán. Hãy trao đổi với bác sĩ nhi."


def _dm(d: date) -> str:
    return f"{d.day:02d}/{d.month:02d}"


def _kg(v: float) -> str:
    return f"{v:.1f}".replace(".", ",")


def _span(days: int) -> str:
    """Khoảng thời gian nói như người: '12 ngày', '3 tháng', '2 năm 3 tháng'."""
    if days < 30:
        return f"{days} ngày"
    months = round(days / 30.4375)
    if months < 24:
        return f"{months} tháng"
    years, rest = divmod(months, 12)
    return f"{years} năm {rest} tháng" if rest else f"{years} năm"


def growth_section(ctx: dict) -> dict:
    name, points = ctx["name"], ctx["growth"]["points"]
    link = {"label": "Xem biểu đồ tăng trưởng", "href": "/growth"}
    if not points:
        return {"heading": "Cân nặng", "tone": "info", "link": link,
                "lines": [f"Chưa có số đo cân nặng nào của {name} trong PediSafe.",
                          "Hãy thêm cân nặng ở mục Tăng trưởng để mình đánh giá giúp bạn."]}
    last = points[-1]
    birth, today = date.fromisoformat(ctx["birth_date"]), date.fromisoformat(ctx["today"])
    measured = birth + timedelta(days=last["age_days"])
    codes = ctx["growth"]["flags"]
    lines: list[str] = []
    if not codes:
        tone, headline = "ok", f"{name} đang phát triển bình thường"
        lines.append(f"Cân nặng mới nhất {_kg(last['weight_kg'])} kg (đo ngày {_dm(measured)}) nằm trong mức thường gặp so với chuẩn của WHO.")
    else:
        only_falter = codes == ["faltering"]
        tone, headline = ("watch", "Cần theo dõi thêm") if only_falter else ("alert", "Nên cho bác sĩ nhi kiểm tra")
        lines += [GROWTH_LINES[c] for c in codes]
        lines.append(f"Cân nặng mới nhất {_kg(last['weight_kg'])} kg (đo ngày {_dm(measured)}).")
        lines.append(SCREENING_NOTE)
    if len(points) == 1:
        lines.append("Mới có 1 số đo nên chưa so sánh được với lần trước.")
    age = (today - measured).days
    if age > STALE_MEASUREMENT_DAYS:
        lines.append(f"Số đo này đã {_span(age)} rồi. Nên cân lại để đánh giá chính xác hơn.")
    return {"heading": "Cân nặng", "headline": headline, "tone": tone, "link": link, "lines": lines}


def height_section(ctx: dict) -> dict:
    """Chiều cao: PediSafe lưu số đo nhưng CHƯA đánh giá theo chuẩn WHO (chưa có bảng chuẩn chiều cao), nên không kết luận bình thường/bất thường."""
    name, heights = ctx["name"], ctx.get("heights", [])
    link = {"label": "Xem chỉ số của bé", "href": "/growth"}
    if not heights:
        return {"heading": "Chiều cao", "tone": "info", "link": link,
                "lines": [f"Chưa có số đo chiều cao nào của {name} trong PediSafe.",
                          "Hãy thêm chiều cao ở mục Tăng trưởng để theo dõi."]}
    last = heights[-1]
    measured = date.fromisoformat(ctx["birth_date"]) + timedelta(days=last["age_days"])
    lines = [f"Chiều cao mới nhất {_kg(last['height_cm'])} cm (đo ngày {_dm(measured)})."]
    if len(heights) > 1:
        diff = last["height_cm"] - heights[-2]["height_cm"]
        lines.append(f"{'Cao thêm' if diff >= 0 else 'Thấp hơn'} {_kg(abs(diff))} cm so với lần đo trước.")
    lines.append("PediSafe chưa đánh giá chiều cao theo chuẩn WHO. Hãy hỏi bác sĩ nhi để biết chiều cao của bé có phù hợp với tuổi không.")
    return {"heading": "Chiều cao", "headline": f"{_kg(last['height_cm'])} cm", "tone": "info", "link": link, "lines": lines}


def vaccine_section(ctx: dict) -> dict:
    name, items = ctx["name"], ctx["vaccines"]
    link = {"label": "Xem sổ tiêm chủng", "href": "/vaccines"}
    label = lambda v: f"{v['disease_short']} (mũi {v['dose']})"  # noqa: E731
    overdue = sorted((v for v in items if v["status"] == "overdue"), key=lambda v: v["days_until"])
    soon = sorted((v for v in items if v["status"] == "due_soon"), key=lambda v: v["days_until"])
    required = [v for v in items if not v.get("optional") and v["status"] != "not_needed"]
    done = sum(v["status"] == "done" for v in required)
    lines: list[str] = []
    if overdue:
        tone, headline = "alert", f"{name} đã quá hạn {len(overdue)} mũi tiêm"
        lines.append(", ".join(label(v) for v in overdue) + ". Hãy hỏi cơ sở tiêm chủng hoặc bác sĩ để được hướng dẫn.")
    elif soon:
        tone, headline = "watch", "Sắp đến lịch tiêm"
    else:
        tone, headline = "ok", "Không có mũi nào cần tiêm ngay"
    if soon:
        nearest = soon[0]["days_until"]
        group = [v for v in soon if v["days_until"] == nearest]
        when = "Hôm nay" if nearest == 0 else f"Còn {nearest} ngày nữa ({_dm(date.fromisoformat(group[0]['due_date']))})"
        lines.append(f"{when} đến lịch tiêm: " + ", ".join(label(v) for v in group) + ".")
    lines.append(f"{name} đã tiêm {done}/{len(required)} mũi trong lịch miễn phí (tiêm chủng mở rộng).")
    lines.append("Các vắc xin dịch vụ là tự chọn, hãy hỏi bác sĩ hoặc cơ sở tiêm chủng để chọn mũi phù hợp.")
    return {"heading": "Tiêm chủng", "headline": headline, "tone": tone, "link": link, "lines": lines}


def child_status(ctx: dict, intents: set[str]) -> dict:
    sections = []
    if "growth" in intents:
        sections.append(growth_section(ctx))
    if "height" in intents or ("height_if_any" in intents and ctx.get("heights")):
        sections.append(height_section(ctx))
    if "vaccine" in intents:
        sections.append(vaccine_section(ctx))
    order = {"ok": 0, "info": 0, "watch": 1, "alert": 2}
    tone = max((s["tone"] for s in sections), key=lambda t: order[t], default="ok")
    return {"type": "child_status", "title": f"Tình hình của {ctx['name']}", "tone": "ok" if tone == "info" else tone,
            "sections": sections}
