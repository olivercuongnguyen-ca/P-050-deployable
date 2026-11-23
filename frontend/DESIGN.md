# PediSafe — Design System

Nguồn: skill `ui-ux-pro-max` (`--design-system` cho "pediatric child health parents calm trustworthy healthcare"),
chỉnh tay ở các điểm ghi "Lệch so với gợi ý". Stack: Next.js App Router + shadcn/ui (Radix, preset Nova) + Tailwind v4.

## Nguyên tắc
- **Bình tĩnh, đáng tin, không gây hoảng**: nền xanh ngọc rất nhạt, thẻ trắng viền mảnh, ít bóng, chuyển động tối thiểu.
- **Mobile-first** (375px trước), nội dung chính một cột; từ `lg` hai cột (Tiêm chủng | Tăng trưởng). Không cuộn ngang.
- **Màu không bao giờ là tín hiệu duy nhất**: mọi trạng thái có icon + chữ (Đã tiêm ✓, Sắp đến hạn ⏰, Quá hạn ⚠ (vàng đậm)).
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
| `destructive` | `#B91C1C` | **chỉ dành cho cấp cứu**: cờ đỏ / gọi 115, lỗi, ca khẩn cấp (chữ trắng 6,5:1) |
| `success` | `#047857` | đã tiêm |
| `warning` (+ `warning-soft`) | `#92400E` trên `#FEF3C7` | sắp đến hạn, cảnh báo tăng trưởng (7:1) |
| `warning-strong` (+ `-foreground`) | `#422006` trên `#F59E0B` (tối: `#1C1917` trên `#FBBF24`) | **quá hạn** tiêm: vàng đậm, tách khỏi "sắp đến hạn" (vàng nhạt) mà không dùng đỏ (≈ 6,8:1 sáng, ≈ 10:1 tối) |

Chế độ tối: bộ token `.dark` có sẵn nhưng chưa có nút chuyển; kiểm tra tương phản riêng khi bật.

## Chữ
- **Cỡ chữ khác nhau theo thiết bị**: máy tính dùng cỡ chuẩn (nội dung 16px); điện thoại được phép nhỏ hơn cho chữ phụ (nhãn thanh dưới, chú thích: 12px) nhưng **không nhỏ hơn 12px** (mock nhóm có chỗ 9–10px — không dùng). Vùng chạm luôn ≥ 44px.
- Tiêu đề: **Be Vietnam Pro** 600/700. Nội dung: **Noto Sans** 400/500. Cả hai tải với subset `latin` + `vietnamese` (Geist mặc định KHÔNG đủ dấu tiếng Việt).
- Cỡ: 14 (phụ) · **16 (nội dung, tối thiểu)** · 18 · 24 · 30. Line-height nội dung 1,6. Số liệu dùng `tabular-nums`.

## Khoảng cách, bo góc, chạm
- Nhịp 4/8px. Gutter trang 16px (mobile) / 24px (≥ md). Container `max-w-5xl`.
- Bo góc thẻ 16px, nút/ô nhập 12px. Vùng chạm tối thiểu **44×44px**, khoảng cách giữa các nút ≥ 8px.
- Header dính trên cùng; trên mobile có thanh điều hướng dưới (2 mục: Theo dõi, Hỏi đáp, có icon + chữ). Nội dung chừa `pb` cho thanh này.

## Cấu trúc màn hình (lấy cảm hứng từ ứng dụng tiêm chủng Long Châu)
Điều hướng khác nhau theo thiết bị (mock di động của nhóm áp dụng cho **điện thoại**):
- **Điện thoại (< 768px)**: thanh **dưới** cố định, 5 ô: Trang chủ · Tiêm chủng · **nút "Hỏi AI" nổi ở giữa** (mở khung chat) · Tăng trưởng · Hồ sơ. Không có hàng điều hướng ở đầu trang; bong bóng chat nổi bị ẩn vì đã có nút giữa.
- **Máy tính (≥ 768px)**: hàng điều hướng **trên**, dưới logo (Trang chủ · Tiêm chủng · Tăng trưởng · Hồ sơ) + **bong bóng chat nổi** góc phải dưới; không có thanh dưới.
- **Header (mọi trang)**: chip **Chế độ demo** (trái) | **PediSafe ở giữa, bấm vào là về trang chủ** | chuông nhắc lịch **của bé đang xem** + **ảnh đại diện bé** (phải). Chạm ảnh đại diện mở danh sách hồ sơ để chọn bé (có dấu ✓ ở bé đang xem). Không đặt nút Cấp cứu ở đầu trang; số 115 nằm trong khung chat (viên thuốc đỏ ở đầu khung và banner khi có dấu hiệu nguy hiểm). Không có chân trang cố định ở các trang phụ huynh.
- **Nền & khung giữa**: nền trang có ba vệt xanh ngọc rất nhạt; trên máy tính nội dung nằm trong một khung bo tròn mờ trắng để phần giữa không trống. Trang chủ mở đầu bằng **thẻ chào** màu `primary` ("Xin chào ba mẹ của Bé An", giới tính · tuổi).
- **Trang chủ trên điện thoại** (mock M1): đầu trang là **vùng nền xanh ngọc bo cong** chứa chuông/avatar và lời chào "Xin chào ba mẹ của {tên}"; ngay dưới là **thẻ "Hồ sơ {tên}" với 4 lối tắt** (Hỏi AI · Tiêm chủng có huy hiệu số mũi cần chú ý · Tăng trưởng · Thêm chỉ số) chồng lên vùng nền. Thẻ lối tắt chỉ có trên điện thoại (`md:hidden`); máy tính dùng thẻ chào + thanh điều hướng trên.
- **Trang chủ**: (1) **Thẻ "Cần chú ý · N mục"** gom việc tiêm chủng (quá hạn, sắp đến hạn) và cảnh báo cân nặng; màu theo mức (đỏ chỉ khi cân nặng cần khám / vàng / xanh "Mọi thứ đang ổn"), có "Xem chi tiết" (đã bỏ tiêu đề "Việc cần làm" cũ) — câu nói rõ việc tiếp theo, màu theo mức khẩn; (2) **Hai ô chỉ số**: Cân nặng (số lớn + nhãn Bình thường / Cần theo dõi / Nên khám) và Chiều cao (đã lưu; chưa đánh giá theo chuẩn WHO), kèm mức thay đổi so với lần đo trước và kết luận bằng lời thường. Không có ô lối tắt (thanh điều hướng đã ở trên cùng) và không có câu "N trong 100 bé"; 
- **Tiêm chủng** (mock M2): không có khối hồ sơ/“cần chú ý” phía trên (việc cần chú ý đã ở trang chủ); vào là thấy ngay **bảng bệnh × mũi** đi hết chiều ngang trên điện thoại, **không có chú giải**, rồi tới dòng thời gian. Hàng tiêu đề nền xám, mỗi hàng có đường kẻ; mỗi ô bo 10px, **chữ đậm + ghi chú nhỏ, không icon**, tô nền + viền cùng tông: **Đã tiêm** (xanh lá, kèm ngày tiêm) · **Còn N ngày** (vàng) · **Quá hạn** (vàng đậm, viền 1,5px) · **Sắp tới** (xanh dương, mũi kế tiếp, "N ngày nữa") · **Chưa đến lịch** (nét đứt, xám); mũi không tồn tại hiện "—". Dòng thời gian theo tuổi (có nhãn, "Bé ở đây"; khi bé đã qua mốc cuối, đường kéo dài thêm đoạn nét đứt — càng lớn hơn mốc cuối càng dài — kèm "Đã qua 2 năm 3 tháng"). Chạm một ô mở **bảng chi tiết** (Phòng bệnh, ngày dự kiến, nút "Bé đã tiêm mũi này rồi", và "Bỏ đánh dấu" khi bấm nhầm).
- **Tăng trưởng** (mock M3): vùng nền xanh ngọc (nút quay lại | tên bé **ở chính giữa** | "+ Thêm"; chip Tiêm chủng / huy hiệu WHO / chip Chiều cao; tuổi → Hồ sơ), rồi **một thẻ duy nhất** gồm: hai ô chỉ số → câu về lần đo → kết luận bằng lời → công tắc **Cân nặng / Chiều cao** → biểu đồ → ghi chú → "+ Thêm chỉ số". Biểu đồ cân nặng **không có chú giải riêng**; ba vùng màu rõ rệt: **xanh** (thường gặp, P15–P85) · **vàng** (hơi lệch, P3–P15 và P85–P97) · **đỏ** (lệch nhiều, ngoài P3–P97), token `--zone-*`; một câu ghi chú giải thích bằng lời. Chiều cao: biểu đồ đường (chưa có vùng chuẩn WHO nên không kết luận). Bảng chi tiết (có Z, bách phân vị) nằm dưới thẻ. **Không còn form nhập trên trang này.**
- **Thêm chỉ số (`/indices`)**: trang riêng để nhập cân nặng (kg) và/hoặc chiều cao (cm) + ngày đo (mặc định hôm nay; ít nhất một chỉ số). Vào từ: lối tắt "Thêm chỉ số" ở trang chủ (điện thoại), nút "+ Thêm"/"+ Thêm chỉ số" ở Tăng trưởng, nút "Cập nhật chỉ số" ở Hồ sơ và thẻ tóm tắt tăng trưởng. Sau khi lưu: thẻ kết quả bằng lời, ghi chú đã báo bác sĩ (nếu có cờ), liên kết "Xem biểu đồ" / "Về trang chủ"; trang Tăng trưởng tô sáng dòng/điểm vừa lưu (`lib/last-saved.ts`).
- **Chat** (bong bóng nổi; chạm để mở; trên điện thoại là **toàn màn hình** (nút quay lại, tiêu đề "Hỏi AI · {tên}", viên thuốc đỏ **115** gọi `tel:115`), trên máy tính là hộp 420×640 góc phải; cuộc trò chuyện được giữ khi đóng/mở; ô soạn tin có hàng **câu hỏi gợi ý cuộn ngang** ngay phía trên): Chat mở đầu bằng **lời chào của trợ lý** trong bong bóng bên trái ("Xin chào ba mẹ của Bé An! Mình là trợ lý PediSafe…"), không có dòng "Bạn có thể hỏi". Mỗi tin có người gửi + giờ. Kết quả có 5 loại: `emergency` = banner đỏ đặc `role="alert"` + nút Gọi 115; `dosage_blocked` = thẻ "Không đưa liều" + các bước + nguồn; `answer` = tin nhắn + nguồn + disclaimer; `clarify` = bong bóng hỏi lại + nút chọn nhanh (khi thiếu thông tin hoặc chỉ là lời chào); `child_status` = thẻ "Tình hình của Bé X" cho câu hỏi "cân nặng/tiêm chủng của bé có ổn không", mỗi mục có màu theo mức, lời giải thích và nút đi tới trang chi tiết.

## Trang bác sĩ (demo, `/doctor`)
Vai trò thứ hai, **tách hẳn khỏi giao diện phụ huynh** (layout riêng: không chọn bé, không điều hướng phụ huynh, không bong bóng chat).
- **Một hồ sơ bác sĩ cố định** (hư cấu, "BS. Nguyễn Minh Anh"), không đăng nhập; có dòng ghi rõ đây là trang demo.
- **Ca tự đến** khi: (1) tin nhắn của phụ huynh có dấu hiệu nguy hiểm (cờ đỏ) → ca **Khẩn cấp**; (2) số đo cân nặng có cờ cảnh báo → ca **Cảnh báo**. Cùng một câu trong 10 phút không tạo ca trùng.
- **Kết nối trực tiếp** bằng cách hỏi lại máy chủ mỗi 4 giây (không cần WebSocket): chấm xanh "Đang kết nối · cập nhật hh:mm:ss"; ca mới vào có vòng sáng, nhãn "Ca mới vừa đến" và thanh thông báo.
- Mỗi ca: mức (Khẩn cấp đỏ đặc / Cảnh báo vàng, có icon + chữ), trạng thái (Mới / Đã xem / Đã trả lời), bé + tuổi, lời nhắn gốc, lý do, cân nặng mới nhất, số mũi quá hạn. Bác sĩ **Đánh dấu đã xem** và **Nhắn cho phụ huynh** (có 3 mẫu trả lời nhanh). Ca khẩn cấp xếp trên cảnh báo; ca vừa trả lời vẫn hiện đến khi đổi bộ lọc.
- **Phía phụ huynh** thấy ngay: trong banner đỏ của chat ("Đã báo cho BS. … đang chờ" → "đã xem" → lời nhắn của bác sĩ) và thẻ **Liên hệ bác sĩ** ở trang chủ; lưu số đo có cảnh báo thì có dòng "đã gửi thông tin cho bác sĩ".

## Ngôn ngữ cho người không rành công nghệ
- Nói về **bệnh**, không nói tên vắc xin ("Bại liệt", "5 bệnh: bạch hầu, ho gà…").
- Mô tả mức độ bằng lời, giấu Z/bách phân vị/P3–P97 vào bảng chi tiết. Không dùng câu "nặng hơn N trong 100 bé" vì nghe không tự nhiên.
- Tuổi viết như người nói: dưới 1 tuổi "1 tháng 25 ngày", 1–3 tuổi "14 tháng", từ 3 tuổi "3 tuổi 2 tháng".
- Mỗi trạng thái luôn có chữ + màu (bảng không có chú giải). Cấp màu theo mức độ: **đỏ chỉ dành cho cấp cứu** (cờ đỏ / 115); **quá hạn** là vàng đậm để phụ huynh không hoảng.
- Mốc thời gian luôn nói rõ so với lúc nào: "so với lần đo ngày 21/08 (3 tháng trước)", không chỉ "lần trước".
- Chat mở đầu bằng lời chào; gợi ý nên hỏi gì nằm ở các nút câu hỏi mẫu, không liệt kê điều bot không làm.
- Mọi thao tác ghi dữ liệu đều có đường lùi (Bỏ đánh dấu; nhập lại số đo cùng ngày thì thay thế).

## Biểu đồ
- Chuẩn WHO vẽ bằng **ba vùng màu xanh / vàng / đỏ** (xem Tăng trưởng) và **đường giữa nét đứt**; không có khung chú giải, chỉ một câu ghi chú bằng lời, không dùng ký hiệu P3/P15/….
- Điểm của bé: `primary`, nét đậm, chấm tròn; số đo vừa lưu được phóng to có viền cam. Lưới nhạt. Trục có đơn vị (tháng, kg). Có bảng số liệu thay thế cho trình đọc màn hình.

## Chuyển động & trợ năng
- Chỉ dùng `transform`/`opacity`, 150–200ms; tôn trọng `prefers-reduced-motion`. Focus ring luôn hiện (`ring` 3px).
- Banner cấp cứu và trạng thái tải dùng `role="alert"` / `aria-live="polite"`. Chuông có `aria-label` nêu rõ số lượng và loại.
- Icon: lucide (một bộ duy nhất), icon trang trí `aria-hidden`; không dùng emoji làm icon.

## Tránh
Màu neon, gradient tím/hồng kiểu AI, hoạt ảnh nhiều, chữ < 14px, truyền đạt chỉ bằng màu, nút chỉ có icon không có nhãn.

## Trang Hồ sơ (`/profile`)
Thông tin cơ bản của bé đang xem (tên, giới tính, tuổi, ngày sinh), cân nặng và chiều cao mới nhất, tóm tắt tiêm chủng, nút cập nhật chỉ số. Là chỗ để thêm thông tin sức khỏe khác sau này (dị ứng, tiền sử bệnh…).
