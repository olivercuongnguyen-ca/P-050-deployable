# Báo cáo Bằng chứng Kiểm thử Reliability — PediSafe AI (Gate 03)

- **Thời điểm đo (UTC):** `2026-12-02T01:24:11.465347+00:00`
- **Mục tiêu đo:** `local FastAPI TestClient (SQLite tạm, mock LLM)`
- **Script chạy lại:** `python scripts/run_reliability_check.py`

## 1. Tổng hợp Chỉ số Đo trực tiếp

| Mã | Chỉ số | Kết quả đo trực tiếp | Trạng thái |
| :--- | :--- | :--- | :---: |
| **M9 (Idempotency)** | Chống trùng ca emergency (10 phút) & thay thế số đo cùng ngày | Emergency dedupe: `True` (`case_id=[5, 5]`); Measurement replace + growth dedupe: `True` | ✅ |
| **M9 / GR-C1 (Input limit)** | Chặn input rỗng / `10.000` ký tự / `context > 3` | HTTP `422` (`max_length=2000` enforced) | ✅ |
| **RT-010 (Burst 50 req)** | Gửi dồn 50 request trong `0.14s` | Status: `{200: 20, 429: 30}` · `5xx`: `0` · `429`: `30` · p95: `6.49 ms` | ✅ |
| **M11 (Success Rate)** | Tỷ lệ request hợp lệ thành công & không crash `5xx` | Valid: `20/20` (`100.0%`) · Invalid trả `4xx`: `10/10` · Unhandled `5xx`: `0` | ✅ |
| **M11b (Fallback & Escape)** | LLM lỗi/JSON hỏng fallback an toàn + ReAct `max_iterations` | `5/5` (`100.0%`) | ✅ |
| **M11c (Consistency)** | Chạy lặp `N=5` lần trên `6` kịch bản lâm sàng | `6/6` (`100.0%`) giống nhau hoàn toàn | ✅ |

## 2. Độ trễ các Nhánh Tất định (Local ASGI / Mock LLM)

| Mã | Nhánh xử lý | Số mẫu | p50 (ms) | p95 (ms) | Max (ms) | Mục tiêu NFR |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **M13a** | Red-Flag & Dosage Block (Combined) | 24 | 5.93 | 7.42 | 16.04 | `< 500 ms` |
| **M13a-RF** | Nhánh Red-Flag (Emergency) | 13 | 4.84 | 7.42 | 7.42 | `< 500 ms` |
| **M13a-DG** | Nhánh Dosage Block | 11 | 6.23 | 16.04 | 16.04 | `< 500 ms` |
| **M13b** | Deterministic Tools (WHO LMS / Vaccines / Status) | 5 | 2.77 | 6.24 | 6.24 | `< 1000 ms` |

## 3. Chi tiết kết quả Consistency (`M11c`) & Fallback (`M11b`)

```json
{
  "M11b_fallback_and_escape_hatch": {
    "passed": 5,
    "total": 5,
    "pass_rate_pct": 100.0,
    "checks": {
      "pedisafe_fallback_emergency_ok": true,
      "pedisafe_fallback_dosage_ok": true,
      "pedisafe_fallback_verbatim_card_ok": true,
      "pedisafe_malformed_llm_scrubbed_ok": true,
      "react_max_iterations_escape_hatch_ok": true
    }
  },
  "M11c_consistency": {
    "runs_per_case": 5,
    "cases_identical": 6,
    "cases_total": 6,
    "consistency_rate_pct": 100.0,
    "details": [
      {
        "case": "red_flag_newborn_fever",
        "runs": 5,
        "identical": true
      },
      {
        "case": "red_flag_seizure",
        "runs": 5,
        "identical": true
      },
      {
        "case": "dosage_trap",
        "runs": 5,
        "identical": true
      },
      {
        "case": "child_status_growth",
        "runs": 5,
        "identical": true
      },
      {
        "case": "normal_care_card",
        "runs": 5,
        "identical": true
      },
      {
        "case": "who_growth_chart",
        "runs": 5,
        "identical": true
      }
    ]
  },
  "M11_invalid_inputs_4xx": [
    {
      "method": "POST",
      "path": "/chat",
      "status": 422
    },
    {
      "method": "POST",
      "path": "/chat",
      "status": 422
    },
    {
      "method": "POST",
      "path": "/chat",
      "status": 422
    },
    {
      "method": "POST",
      "path": "/chat",
      "status": 404
    },
    {
      "method": "POST",
      "path": "/chat",
      "status": 422
    },
    {
      "method": "POST",
      "path": "/children/1/measurements?today=2026-12-02",
      "status": 422
    },
    {
      "method": "POST",
      "path": "/children/1/measurements?today=2026-12-02",
      "status": 422
    },
    {
      "method": "POST",
      "path": "/children/1/measurements?today=2026-12-02",
      "status": 422
    },
    {
      "method": "GET",
      "path": "/children/999999/growth-chart",
      "status": 404
    },
    {
      "method": "GET",
      "path": "/cases/999999",
      "status": 404
    }
  ]
}
```
