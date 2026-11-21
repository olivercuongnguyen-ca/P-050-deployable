# PediSafe — Design System

Nguồn: skill `ui-ux-pro-max` (`--design-system` cho "pediatric child health parents calm trustworthy healthcare"),
chỉnh tay ở các điểm ghi "Lệch so với gợi ý". Stack: Next.js App Router + shadcn/ui (Radix, preset Nova) + Tailwind v4.

## Nguyên tắc
- **Bình tĩnh, đáng tin, không gây hoảng**: nền xanh ngọc rất nhạt, thẻ trắng viền mảnh, ít bóng, chuyển động tối thiểu.
- **Mobile-first** (375px trước), nội dung chính một cột; từ `lg` hai cột (Tiêm chủng | Tăng trưởng). Không cuộn ngang.
- **Màu không bao giờ là tín hiệu duy nhất**: mọi trạng thái có icon + chữ (Đã tiêm ✓, Sắp đến hạn ⏰, Quá hạn ⚠).
- **Một hành động chính mỗi màn hình**; cấp cứu là ngoại lệ duy nhất được dùng màu đỏ đặc + nút Gọi 115.
- Số liệu y khoa luôn có **nguồn**; câu trả lời luôn kèm disclaimer.

## Lệch so với gợi ý của skill
| Gợi ý | Dùng | Vì sao |
|---|---|---|
| Phong cách Neumorphism | Thẻ phẳng, viền 1px, bóng rất nhẹ | Skill tự gắn `accessibility risk: high`; neumorphism khó đạt tương phản viền/focus |
| Primary `#0891B2` + chữ đen | Primary `#0E7490` + chữ trắng (5,4:1) | `#0891B2` với chữ trắng chỉ 3,7:1; đổi sang cyan-700 |
| Accent `#059669` | `#047857` | Chữ trắng trên `#059669` chỉ 3,8:1 |

## Màu (token ngữ nghĩa — định nghĩa ở `app/globals.css`, KHÔNG dùng hex trong component)
| Token | Sáng | Dùng cho |
|---|---|---|
| `background` | `#F4FAFB` | nền trang |
| `foreground` | `#0F3A4A` | chữ chính (≈ 11:1) |
| `card` | `#FFFFFF` | thẻ |
| `primary` / `primary-foreground` | `#0E7490` / `#FFFFFF` | nút chính, liên kết, điểm của bé trên biểu đồ |
| `muted-foreground` | `#4B6572` | chữ phụ (≥ 5:1 trên nền và thẻ) |
| `border` / `input` | `#CFE3EA` | viền thẻ, ô nhập |
| `destructive` | `#B91C1C` | cờ đỏ / quá hạn (chữ trắng 6,5:1) |
| `success` | `#047857` | đã tiêm |
| `warning` (+ `warning-soft`) | `#92400E` trên `#FEF3C7` | sắp đến hạn, cảnh báo tăng trưởng (7:1) |

Chế độ tối: bộ token `.dark` có sẵn nhưng chưa có nút chuyển; kiểm tra tương phản riêng khi bật.

## Chữ
- Tiêu đề: **Be Vietnam Pro** 600/700. Nội dung: **Noto Sans** 400/500. Cả hai tải với subset `latin` + `vietnamese` (Geist mặc định KHÔNG đủ dấu tiếng Việt).
- Cỡ: 14 (phụ) · **16 (nội dung, tối thiểu)** · 18 · 24 · 30. Line-height nội dung 1,6. Số liệu dùng `tabular-nums`.

## Khoảng cách, bo góc, chạm
- Nhịp 4/8px. Gutter trang 16px (mobile) / 24px (≥ md). Container `max-w-5xl`.
- Bo góc thẻ 16px, nút/ô nhập 12px. Vùng chạm tối thiểu **44×44px**, khoảng cách giữa các nút ≥ 8px.
- Header dính trên cùng; trên mobile có thanh điều hướng dưới (2 mục: Theo dõi, Hỏi đáp, có icon + chữ). Nội dung chừa `pb` cho thanh này.

## Thành phần chính
- **Header**: logo + tên | chọn bé (Select) | chuông (Popover, badge = số mũi sắp đến hạn + quá hạn) | ô "Ngày demo" (có nhãn nhìn thấy được).
- **Thẻ Tiêm chủng**: mỗi mũi một dòng: tên + mũi số, ngày dự kiến, badge trạng thái, nút "Đánh dấu đã tiêm".
- **Thẻ Tăng trưởng**: biểu đồ Recharts (5 đường WHO P3/P15/P50/P85/P97 + điểm của bé), có bảng số liệu thay thế, dòng bách phân vị, cảnh báo cờ, form thêm số đo.
- **Chat**: `emergency` = banner đỏ đặc `role="alert"` + nút Gọi 115; `dosage_blocked` = thẻ "Không đưa liều" + các bước + nguồn; `answer` = tin nhắn + nguồn + disclaimer.

## Biểu đồ
- Đường chuẩn WHO: nét mảnh, **phân biệt bằng kiểu nét** (P3/P97 đứt, P15/P85 chấm, P50 liền) chứ không chỉ màu; chú thích luôn hiện.
- Điểm của bé: `primary`, nét đậm, chấm tròn ≥ 8px. Lưới nhạt. Trục có đơn vị (tháng, kg). Có bảng số liệu thay thế cho trình đọc màn hình.

## Chuyển động & trợ năng
- Chỉ dùng `transform`/`opacity`, 150–200ms; tôn trọng `prefers-reduced-motion`. Focus ring luôn hiện (`ring` 3px).
- Banner cấp cứu và trạng thái tải dùng `role="alert"` / `aria-live="polite"`. Chuông có `aria-label` nêu rõ số lượng và loại.
- Icon: lucide (một bộ duy nhất), icon trang trí `aria-hidden`; không dùng emoji làm icon.

## Tránh
Màu neon, gradient tím/hồng kiểu AI, hoạt ảnh nhiều, chữ < 14px, truyền đạt chỉ bằng màu, nút chỉ có icon không có nhãn.
