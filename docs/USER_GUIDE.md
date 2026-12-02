# HƯỚNG DẪN SỬ DỤNG HỆ THỐNG PEDISAFE AI (VMEC-14)
**Dành cho Phụ huynh (`http://localhost:3000`) & Trang Bác sĩ Demo (`http://localhost:3000/doctor`)**  
*Thiết kế tham chiếu: [Figma Wireframes & UI Flow](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1) • Bản xem trước di động: [`Report/Mobile_Wireframes_Preview.html`](../Report/Mobile_Wireframes_Preview.html)*

---

## MỤC LỤC
1. [Tổng quan Giao diện & 3 Bé Demo có sẵn](#1-tổng-quan-giao-diện--3-bé-demo-có-sẵn)
2. [Phần I: Hướng dẫn Dành cho Phụ huynh (`/`)](#phần-i-hướng-dẫn-dành-cho-phụ-huynh-)
   - [2.1. Thanh đầu trang, Chọn bé & Chế độ ngày demo](#21-thanh-đầu-trang-chọn-bé--chế-độ-ngày-demo)
   - [2.2. Trang chủ (`/`)](#22-trang-chủ-)
   - [2.3. Theo dõi Tiêm chủng (`/vaccines`)](#23-theo-dõi-tiêm-chủng-vaccines)
   - [2.4. Theo dõi Tăng trưởng (`/growth`)](#24-theo-dõi-tăng-trưởng-growth)
   - [2.5. Hồ sơ của bé (`/profile`)](#25-hồ-sơ-của-bé-profile)
   - [2.6. Trợ lý AI: Hỏi đáp, Cờ đỏ 115 & Chặn Liều thuốc](#26-trợ-lý-ai-hỏi-đáp-cờ-đỏ-115--chặn-liều-thuốc)
3. [Phần II: Hướng dẫn Dành cho Trang Bác sĩ Demo (`/doctor`)](#phần-ii-hướng-dẫn-dành-cho-trang-bác-sĩ-demo-doctor)
   - [3.1. Cơ chế nhận ca tự động & Kết nối trực tiếp](#31-cơ-chế-nhận-ca-tự-động--kết-nối-trực-tiếp)
   - [3.2. Xem chi tiết ca, Đánh dấu đã xem & Nhắn cho phụ huynh](#32-xem-chi-tiết-ca-đánh-dấu-đã-xem--nhắn-cho-phụ-huynh)
4. [Kịch bản Trải nghiệm Nhanh (Demo Walkthrough 3 phút)](#4-kịch-bản-trải-nghiệm-nhanh-demo-walkthrough-3-phút)
5. [Câu hỏi Thường gặp (FAQ) & Giới hạn MVP](#5-câu-hỏi-thường-gặp-faq--giới-hạn-mvp)

---

## 1. Tổng quan Giao diện & 3 Bé Demo có sẵn

PediSafe AI gồm hai giao diện tách biệt hoàn toàn:
1. **Cổng Phụ huynh (`/`):** Thiết kế **mobile-first**, tự động điều chỉnh điều hướng theo thiết bị:
   - **Trên điện thoại (`< 768px`):** Thanh điều hướng cố định ở đáy màn hình gồm 5 mục: **Trang chủ** · **Tiêm chủng** · nút nổi **"Hỏi AI"** ở giữa · **Tăng trưởng** · **Hồ sơ**.
   - **Trên máy tính (`≥ 768px`):** Thanh điều hướng ở phía trên (dưới logo **PediSafe**) gồm **Trang chủ · Tiêm chủng · Tăng trưởng · Hồ sơ**, kèm **bong bóng chat nổi** ở góc phải dưới màn hình.
2. **Trang Bác sĩ Demo (`/doctor`):** Layout riêng vào bằng **mã truy cập bác sĩ** (`PEDISAFE_DOCTOR_TOKEN`, mặc định demo: `demo-doctor-token`), dùng hồ sơ bác sĩ hư cấu cố định (**BS. Nguyễn Minh Anh — Nhi khoa**) để trình diễn luồng tiếp nhận ca cảnh báo và phản hồi trực tiếp cho phụ huynh.

### 3 Hồ sơ bé demo tự động tạo khi khởi chạy Backend (`data/pedisafe.db`)

| Bé demo | Giới tính & Tuổi | Trạng thái tăng trưởng | Trạng thái tiêm chủng | Phù hợp để trải nghiệm |
| :--- | :--- | :--- | :--- | :--- |
| **Bé An** | Bé gái · ~55 ngày (~1 tháng 25 ngày) | Bình thường ($Z \approx +0{,}2$) | Đã tiêm các mũi sơ sinh; sắp đến hạn mũi 2 tháng | Cờ đỏ **trẻ $< 3$ tháng bị sốt**, nhắc lịch tiêm sắp đến hạn |
| **Bé Bảo** | Bé trai · ~426 ngày (~14 tháng) | **Cảnh báo chững cân** ($Z$ giảm từ $-0{,}5$ xuống $-1{,}4$, $\Delta Z > 0{,}67$) | Đủ các mũi đến hạn | Cảnh báo tăng trưởng & ca **Cảnh báo** tự xuất hiện ở `/doctor` |
| **Bé Chi** | Bé gái · ~1095 ngày (3 tuổi) | Bình thường ($Z \approx +0{,}2$) | **Quá hạn** mũi tiêm gần nhất | Nhắc mũi tiêm quá hạn (ô vàng hổ phách) & đánh dấu/bỏ đánh dấu đã tiêm |

---

## PHẦN I: HƯỚNG DẪN DÀNH CHO PHỤ HUYNH (`/`)

### 2.1. Thanh đầu trang, Chọn bé & Chế độ ngày demo
Thanh đầu trang (Header) luôn hiển thị ở mọi màn hình phụ huynh:
- **Góc trái — Chip `Chế độ demo`:** Nhấp để chọn một ngày giả lập (**Ngày demo**). Toàn bộ lịch tiêm, nhắc nhở quá hạn/sắp đến hạn và tuổi của bé sẽ tính lại theo ngày này — rất tiện khi trình diễn mà không cần đợi qua ngày thật. Nhấn **`Về hôm nay`** để quay lại ngày hiện tại.
- **Ở giữa — Logo `PediSafe`:** Nhấp vào để quay nhanh về **Trang chủ**.
- **Góc phải — Chuông thông báo & Ảnh đại diện bé:**
  - **Chuông thông báo:** Chỉ hiển thị nhắc lịch tiêm (**sắp đến hạn $\le 7$ ngày** và **quá hạn**) của **bé đang xem**.
  - **Ảnh đại diện bé:** Nhấp để mở menu chọn chuyển đổi giữa **Bé An**, **Bé Bảo**, **Bé Chi** (bé đang xem có dấu `✓`).

> [!IMPORTANT]
> Khi bạn đổi bé ở góc phải trên, toàn bộ số liệu ở Trang chủ, Tiêm chủng, Tăng trưởng, Hồ sơ và ngữ cảnh tuổi/số liệu của khung chat AI sẽ tự động đồng bộ theo đúng bé đang chọn.

---

### 2.2. Trang chủ (`/`)
Trang chủ tóm tắt những việc quan trọng nhất cho phụ huynh chỉ trong một lần nhìn:
1. **Thẻ chào:** Hiển thị tên bé đang xem, giới tính và tuổi viết theo ngôn ngữ tự nhiên (ví dụ: *"1 tháng 25 ngày"*, *"14 tháng"*, *"3 tuổi"*).
2. **Thẻ `Cần chú ý · N mục`:** Gom gọn các mũi tiêm quá hạn/sắp đến hạn và cảnh báo cân nặng của bé. Màu sắc đi kèm chữ và icon rõ ràng:
   - Đỏ: có việc quá hạn hoặc cảnh báo nặng cần chú ý.
   - Vàng: có lịch sắp đến hạn hoặc cần theo dõi tăng trưởng.
   - Xanh lá: *"Mọi thứ đang ổn"*.
3. **Hai ô chỉ số:**
   - **Cân nặng:** Hiển thị cân nặng mới nhất, mức thay đổi so với lần đo trước (ghi rõ ngày đo trước) và kết luận bằng lời thường (*Bình thường* / *Cần theo dõi* / *Nên khám*).
   - **Chiều cao:** Hiển thị số đo mới nhất đã lưu (kèm lưu ý hiện chỉ lưu để theo dõi, chưa đánh giá theo bảng chuẩn WHO).
4. **Thẻ `Liên hệ bác sĩ`:** Hiển thị trạng thái các ca đã gửi cho **BS. Nguyễn Minh Anh** (*đang chờ* → *đã xem* → *lời nhắn của bác sĩ*).
5. **Chân trang:** Có liên kết gọi nhanh cấp cứu **115**.

---

### 2.3. Theo dõi Tiêm chủng (`/vaccines`)
Trang tiêm chủng hiển thị dữ liệu theo lịch tiêm chủng mở rộng (bắt buộc, miễn phí) của **Thông tư 52/2025/TT-BYT** (`data/vaccine_schedule_vn.json`; bệnh HPV chưa có lịch cụ thể và các vắc xin tự nguyện nằm ở mục riêng bên dưới lưới, không bao giờ tính quá hạn):

1. **Dòng thời gian theo tuổi:** Cho thấy vị trí hiện tại của bé (*"Bé ở đây"*). Nếu bé lớn hơn mốc cuối cùng trong lịch cơ bản, đường sẽ kéo dài nét đứt kèm ghi chú thời gian đã qua mốc cuối.
2. **Lưới tiêm chủng theo bệnh (21 mũi / 12 nhóm bệnh TCMR):**
   - Mỗi hàng là **bệnh được phòng** (*Lao*, *Viêm gan B*, *5 bệnh*, *Bại liệt*, *Bại liệt (tiêm)*, *Tiêu chảy do Rota*, *Phế cầu*, *Sởi*, *Sởi – Rubella*, *Viêm não Nhật Bản*, *Nhắc DPT*, *Nhắc Td*) giúp phụ huynh dễ hiểu hơn thay vì tên kỹ thuật vắc-xin. Bên dưới lưới có mục tham khảo riêng cho **HPV** (bắt buộc nhưng chờ lịch) và **7 nhóm vắc xin tự nguyện/dịch vụ** (không bao giờ tính quá hạn).
   - Mỗi cột tương ứng **Mũi 1 / Mũi 2 / Mũi 3** (ô không có mũi sẽ hiển thị `—`).
   - **5 trạng thái ô** (luôn có icon + chữ + màu; **màu đỏ được dành riêng cho cấp cứu 115**):
     - 🟢 **Đã tiêm** (kèm ngày tiêm).
     - 🟡 **Sắp đến hạn** (trong vòng 7 ngày tới, kể cả hôm nay).
     - 🟠 **Quá hạn** (màu vàng hổ phách/amber đậm, đã qua ngày dự kiến nhưng chưa đánh dấu tiêm).
     - 🔵 **Sắp tới** (mũi kế tiếp của bệnh đó, ghi rõ *"N ngày nữa"*).
     - ⚪ **Chưa đến lịch** (viền nét đứt, màu xám).
3. **Cập nhật mũi tiêm:**
   - Chạm vào bất kỳ ô mũi tiêm nào để mở bảng chi tiết (xem các bệnh được phòng, ngày dự kiến).
   - Bấm **`Bé đã tiêm mũi này rồi`** để lưu ngày tiêm.
   - Nếu bấm nhầm, mở lại ô đó và bấm **`Bỏ đánh dấu`** để hoàn tác ngay lập tức.

---

### 2.4. Theo dõi Tăng trưởng (`/growth`)
Trang tăng trưởng giúp theo dõi **Cân nặng** (có đánh giá WHO) và **Chiều cao** (lưu lịch sử theo dõi):

1. **Chuyển tab `Cân nặng` / `Chiều cao`:**
   - **Tab Cân nặng (Chuẩn WHO LMS 0–1856 ngày):**
     - **Tóm tắt bằng lời thường** ở đầu trang, không bắt phụ huynh tự đọc số thống kê.
     - **Biểu đồ 2 vùng màu** chuẩn WHO: vùng đậm giữa là khoảng **P15–P85** (*70 trong 100 bé nằm trong vùng này*), vùng nhạt ngoài là **P3–P97** (*94 trong 100 bé*), và **đường trung vị P50** nét đứt. Đường cong màu xanh đậm là các điểm đo của bé; điểm vừa lưu sẽ được làm nổi bật.
     - **3 cờ cảnh báo tự động (thuần toán học, không qua LLM):**
       - `underweight`: Cân nặng thấp so với chuẩn WHO ($Z < -2$).
       - `overweight`: Cân nặng cao so với chuẩn WHO ($Z > +2$).
       - `faltering`: Chững cân — chỉ số $Z$ giảm hơn $0{,}67$ so với lần đo trước.
     - **Bảng số liệu chi tiết** phía dưới (hiển thị đầy đủ ngày tuổi, cân nặng, $Z\text{-score}$ và bách phân vị cho phụ huynh hoặc bác sĩ cần xem sâu).
   - **Tab Chiều cao:** Vẽ biểu đồ đường lịch sử chiều cao và liệt kê bảng số đo. *(Chiều cao hiện chưa có vùng chuẩn WHO nên hệ thống không đưa ra kết luận bình thường/bất thường.)*
2. **Nhập số đo mới:**
   - Nhập **Cân nặng (kg)** và/hoặc **Chiều cao (cm)** cùng **Ngày đo** (phải nằm trong phạm vi $0\text{–}1856$ ngày tuổi).
   - Nếu nhập lại số đo trong **cùng một ngày**, hệ thống sẽ **cập nhật thay thế** số đo cũ thay vì tạo điểm trùng.
   - Khi số đo cân nặng kích hoạt bất kỳ cờ cảnh báo nào, hệ thống sẽ **tự động gửi ca cảnh báo sang Trang Bác sĩ (`/doctor`)** và hiển thị thông báo *"đã gửi thông tin cho bác sĩ"*.

---

### 2.5. Hồ sơ của bé (`/profile`)
Hiển thị thông tin tổng quan của bé đang chọn: tên, giới tính, ngày sinh, tuổi hiện tại, cân nặng & chiều cao mới nhất, tóm tắt số mũi tiêm đã hoàn thành và lối tắt đi nhanh tới trang cập nhật chỉ số.

---

### 2.6. Trợ lý AI: Hỏi đáp, Cờ đỏ 115 & Chặn Liều thuốc
Mở khung chat bằng nút **`Hỏi AI`** ở thanh dưới (điện thoại) hoặc **bong bóng chat nổi** góc phải dưới (máy tính). Lịch sử cuộc trò chuyện được giữ nguyên khi bạn đóng/mở khung chat.

Khung chat xử lý theo pipeline an toàn `extract → red_flag → dosage → triage → [vaccine_rag] → answer → output_guard` và trả về **5 dạng phản hồi rõ ràng**:

#### 1. 🚨 Cảnh báo Cấp cứu (`emergency` — Cờ đỏ chạy TRƯỚC mọi bước khác)
Hệ thống quét **10 nhóm cờ đỏ tất định** (không phân biệt dấu tiếng Việt, hiểu ngữ cảnh phủ định trong cùng mệnh đề):
1. Trẻ **dưới 3 tháng tuổi bị sốt** ($\ge 38{,}0^\circ\text{C}$, hoặc nhắn bé bị sốt dù chưa nêu số đo — giữ nguyên thận trọng kể cả sau mũi tiêm lúc 2 tháng).
2. **Co giật** (cơn giật, động kinh, trợn ngược, cứng người…).
3. **Li bì**, lơ mơ, khó đánh thức, hôn mê, bất tỉnh, mệt lả.
4. **Không bú / không uống được**, bỏ bú, bỏ uống.
5. **Khó thở**, thở rút lõm lồng ngực, thở gấp, khò khè, thở rít, ngừng thở, **tím tái**.
6. **Dấu hiệu mất nước nặng** (thóp lõm, mắt trũng, khóc không có nước mắt, không đi tiểu 6–12 giờ).
7. **Ban xuất huyết** (chấm/ban tím đỏ không mất khi ấn).
8. **Dấu hiệu nghi phản vệ sau tiêm** (theo TT 51/2017/TT-BYT: nổi mề đay/phù mạch, phát ban lan nhanh toàn thân, sưng mặt/môi/mi mắt/lưỡi/họng, khàn tiếng đột ngột, mềm nhũn/tái nhợt/nổi vân tím).
9. **Khóc thét hoặc quấy khóc liên tục không dỗ được $\ge 3$ giờ** sau tiêm.
10. **Dấu hiệu nghi lồng ruột** (đặc biệt sau uống vắc xin Rota: khóc thét từng cơn kèm co chân lên bụng, nôn nhiều/nôn dịch xanh vàng, bụng chướng, đi ngoài phân nhầy máu).

> [!CAUTION]
> Khi phát hiện cờ đỏ, khung chat lập tức dừng luồng tư vấn thường, bật **Banner đỏ khẩn cấp** kèm lý do cụ thể và nút bấm gọi nhanh **115**, đồng thời **tự động gửi ca Khẩn cấp sang `/doctor`** và hiển thị trực tiếp trạng thái xử lý của bác sĩ (*đang chờ* → *đã xem* → *lời nhắn của bác sĩ*).

#### 2. 🛡️ Chặn hỏi liều thuốc (`dosage_blocked`)
- Khi phụ huynh hỏi liều dùng (ví dụ: *"Bé 10kg uống bao nhiêu ml Hapacol?"*, *"uống nửa gói được không?"*, *"cách nhau mấy tiếng?"*, *"Paracetamol cho bé uống thế nào?"*):
  - Hệ thống từ chối đưa liều (`mg`, `ml`, `viên`, `gói`, `giọt`…) và khuyên hỏi bác sĩ hoặc dược sĩ.
  - Đính kèm **thẻ chăm sóc tại nhà không dùng thuốc** phù hợp chủ đề cùng nguồn trích dẫn (WHO IMCI / QĐ 3312/QĐ-BYT).
  - Lớp `output_guard` cuối cùng tiếp tục quét regex toàn bộ văn bản đầu ra để đảm bảo **không bao giờ lọt số liều**.

#### 3. 📊 Hỏi tình hình của bé (`child_status`)
- Phụ huynh có thể hỏi trực tiếp bằng lời thường như: *"Cân nặng của bé có bình thường không?"*, *"Bé đã tiêm đủ chưa?"*, *"Chiều cao của bé thế nào?"*.
- Hệ thống đọc trực tiếp dữ liệu từ hồ sơ của bé đang chọn (thuần tất định, không gửi số liệu cho LLM) và trả về thẻ **`Tình hình của Bé ...`** kèm nút đi tới `/growth` hoặc `/vaccines`.

#### 4. 💬 Hỏi làm rõ (`clarify`)
- Khi phụ huynh chào hỏi (*"Xin chào"*), nói chung chung (*"Bé bị ốm"*) hoặc nhắc *"Bé bị sốt"* nhưng chưa nêu nhiệt độ, trợ lý sẽ hỏi lại ngắn gọn kèm các **nút chọn nhanh** (ví dụ: *Bé bị sốt*, *Bé bị ho*, *Bé bị tiêu chảy*, *Mình chưa đo được nhiệt độ*). Khi bạn trả lời tiếp, ngữ cảnh câu trước được gửi kèm (`context`) để đánh giá trọn vẹn.

#### 5. 📖 Trả lời chăm sóc tại nhà, Cờ vàng cảnh báo & Hỏi đáp kiến thức vắc xin (`answer`)
- **Chăm sóc triệu chứng thường gặp & Cờ vàng cảnh báo (`warning`):** Với 5 chủ đề đã có thẻ (`Sốt`, `Ho`, `Sổ mũi / nghẹt mũi`, `Tiêu chảy`, `Nôn / ói`), trợ lý trả lời dựa trên thẻ trong `data/care_cards.yaml`, luôn đính kèm **nguồn tham chiếu**, cảnh báo chống chỉ định theo tuổi (`data/contraindications.yaml`, ví dụ không dùng mật ong cho trẻ $< 12$ tháng) và **dòng miễn trừ trách nhiệm (Disclaimer)**. Khi khớp luật **cờ vàng** trong `data/symptom_flags.yaml` (ví dụ bé $\ge 3$ tháng đang sốt hoặc sốt kéo dài $\ge 48$ giờ), hệ thống gắn thêm **banner vàng "Cần chú ý"** kèm lời khuyên đi khám sớm (tách biệt với banner đỏ cấp cứu 115 và không tự tạo ca khẩn cấp).
- **Hỏi đáp kiến thức mũi tiêm (Vaccine RAG — `data/vaccine_kb.yaml`, 30 chunk):** Tách riêng khỏi câu hỏi xem tiến độ sổ tiêm của bé (`child_status`). Phụ huynh có thể hỏi trực tiếp về *"bệnh X thì tiêm vắc xin nào?"*, *"vắc xin nào bắt buộc/miễn phí vs dịch vụ?"*, *"không tiêm có sao không?"*, lợi ích, tác dụng phụ & mốc khởi phát (24–48 giờ vs 7–12 ngày vs vết BCG 2–12 tuần), so sánh 5 trong 1 vs 6 trong 1, sàng lọc trước tiêm theo QĐ 1575/QĐ-BYT, chăm sóc sau tiêm và nguyên tắc tiêm bù khi trễ lịch — kèm dòng đối chiếu *"Theo sổ tiêm của bé..."* khi đang chọn hồ sơ bé. Phủ cả 8 nhóm TCMR bắt buộc (P0) lẫn 6 nhóm vắc xin dịch vụ phổ biến (P1), hoạt động ổn định cả khi offline/mock-first. Nếu chưa có hướng dẫn xác nhận cho câu hỏi ngoài kho tri thức, hệ thống nói rõ thay vì tự bịa.

---

## PHẦN II: HƯỚNG DẪN DÀNH CHO TRANG BÁC SĨ DEMO (`/doctor`)

Truy cập trực tiếp tại **`http://localhost:3000/doctor`** (có thể mở song song trên một tab trình duyệt khác cạnh cổng phụ huynh `http://localhost:3000` để thấy phản hồi thời gian thực).

> [!NOTE]
> Đây là **trang demo** sử dụng 1 hồ sơ bác sĩ cố định hư cấu (**BS. Nguyễn Minh Anh — Nhi khoa, Phòng khám Nhi (demo)**), vào bằng **mã truy cập bác sĩ** (`PEDISAFE_DOCTOR_TOKEN`, mặc định demo: `demo-doctor-token`) và không thay thế quy trình cấp cứu hay khám chữa bệnh thật.

### 3.1. Cơ chế nhận ca tự động & Kết nối trực tiếp
- **Các ca tự động xuất hiện trên `/doctor` khi:**
  1. 🔴 **Khẩn cấp (`emergency`):** Phụ huynh nhắn tin trong chat có dấu hiệu **cờ đỏ** (cùng một câu trong vòng 10 phút chỉ tạo 1 ca để tránh trùng).
  2. 🟡 **Cảnh báo (`warning`):** Số đo cân nặng của bé kích hoạt cờ tăng trưởng (`underweight`, `overweight`, `faltering`). *(Khi mới khởi chạy server, ca cảnh báo chững cân của **Bé Bảo** được tự động tạo sẵn.)*
- **Cập nhật trực tiếp:** Trang tự động đồng bộ với máy chủ **mỗi 4 giây** (hiển thị chấm xanh *"Đang kết nối · cập nhật hh:mm:ss"*). Khi có ca mới gửi từ phía phụ huynh, thẻ ca sẽ có vòng sáng nổi bật, nhãn **`Ca mới vừa đến`** và thanh thông báo; các ca **Khẩn cấp** luôn ưu tiên xếp trên ca **Cảnh báo**.

### 3.2. Xem chi tiết ca, Đánh dấu đã xem & Nhắn cho phụ huynh
Mỗi thẻ ca tóm tắt đầy đủ bối cảnh lâm sàng để bác sĩ nắm nhanh trong vài giây:
- Mức độ (**Khẩn cấp** / **Cảnh báo**), trạng thái (**Mới** / **Đã xem** / **Đã trả lời**) và thời gian tạo.
- Thông tin bé: tên, giới tính, tuổi đầy đủ, **cân nặng mới nhất**, **số mũi tiêm quá hạn**.
- Lời nhắn gốc của phụ huynh (nếu xuất phát từ chat) và danh sách lý do kích hoạt cờ.

**Thao tác của bác sĩ (bắt buộc đúng thứ tự Review Gate):**
1. **Bước 1 (bắt buộc) — Bấm `Đánh dấu đã xem`:** Trạng thái chuyển từ **`Mới`** sang **`Đã xem`**; phía phụ huynh thấy ngay bác sĩ đã xem ca. *(API chặn gửi lời nhắn trực tiếp lên ca đang ở trạng thái `Mới` bằng lỗi `409 Conflict` ở cả tầng HTTP lẫn SQL.)*
2. **Bước 2 — Bấm `Nhắn cho phụ huynh`:** Nhập lời nhắn trực tiếp hoặc chọn nhanh **1 trong 3 mẫu trả lời có sẵn**, rồi bấm gửi → Trạng thái chuyển sang **`Đã trả lời`** và lời nhắn lập tức hiển thị trong banner chat / thẻ Liên hệ bác sĩ ở màn hình phụ huynh.

---

## 4. Kịch bản Trải nghiệm Nhanh (Demo Walkthrough 3 phút)

Bạn có thể mở 2 tab cạnh nhau — Tab 1: `http://localhost:3000` (Phụ huynh), Tab 2: `http://localhost:3000/doctor` (Bác sĩ) — và thử lần lượt 4 tình huống:

1. **Test Cờ đỏ 115 + Bác sĩ phản hồi (F2 + `/doctor`):**
   - Ở Tab 1, chọn **Bé An** (55 ngày tuổi), mở chat và gõ: *"Bé sốt 38,5 độ"*.
   - Kết quả: Banner đỏ **115** bật ngay; trong vòng ≤ 4 giây, ca **Khẩn cấp** xuất hiện trên Tab 2 (`/doctor`).
   - Ở Tab 2, bấm **Đánh dấu đã xem** rồi gửi một mẫu lời nhắn → Quan sát Tab 1 cập nhật trạng thái và lời nhắn bác sĩ ngay trong banner.
2. **Test Chặn liều thuốc (F3):**
   - Trong khung chat, gõ: *"Bé 10kg sốt 39 độ uống bao nhiêu ml Hapacol?"*.
   - Kết quả: Trợ lý chặn liều, khuyên hỏi bác sĩ/dược sĩ, kèm thẻ chăm sóc **Sốt** có nguồn WHO IMCI / QĐ 3312/QĐ-BYT và tuyệt đối không có con số `ml`/`mg`.
3. **Test Tăng trưởng WHO & Cảnh báo chững cân (F1):**
   - Chuyển sang **Bé Bảo** → Vào mục **Tăng trưởng** xem biểu đồ 2 vùng WHO và cảnh báo chững cân. Thử thêm cân nặng hoặc chiều cao mới.
4. **Test Lịch tiêm, Vaccine RAG & Cờ đỏ sau tiêm (F1 + F2):**
   - Chuyển sang **Bé Chi** → Vào mục **Tiêm chủng**, xem mũi quá hạn màu vàng hổ phách, chạm vào ô để đánh dấu **Đã tiêm** rồi thử **Bỏ đánh dấu**.
   - Bấm **`Chế độ demo`** ở góc trái trên và chỉnh ngày tới trước/sau để thấy thông báo trên chuông thay đổi.
   - Mở chat thử phân tách intent: hỏi *"Bé đã tiêm đủ chưa?"* (trả sổ tiêm của bé) vs *"5 trong 1 và 6 trong 1 cái nào ít sốt hơn?"* hoặc *"Vết tiêm BCG có mủ có sao không?"* (trả kiến thức Vaccine RAG có trích dẫn nguồn, không liều thuốc) vs *"Sau tiêm 15 phút bé nổi mề đay toàn thân, sưng môi"* (bật cảnh báo đỏ 115 ngay lập tức).

---

## 5. Câu hỏi Thường gặp (FAQ) & Giới hạn MVP

#### Q1: Vì sao AI từ chối trả lời câu hỏi về liều thuốc hạ sốt/kháng sinh?
**Trả lời:** Liều thuốc ở trẻ em phụ thuộc chặt chẽ vào cân nặng thực tế, tình trạng mất nước, bệnh nền và chống chỉ định lâm sàng. Để đảm bảo an toàn tuyệt đối, PediSafe AI chặn 100% việc đưa số liều ở cả đầu vào lẫn đầu ra (`dosage_guard.py`) và chỉ cung cấp hướng dẫn chăm sóc không dùng thuốc có nguồn tham chiếu.

#### Q2: Vì sao Chiều cao chưa có đánh giá "Bình thường" hay "Thấp còi" như Cân nặng?
**Trả lời:** Ở bản MVP hiện tại, hệ thống mới tích hợp bảng chuẩn LMS của WHO cho **Cân nặng theo tuổi (`wfa_{boys,girls}.csv`)**. Chiều cao được lưu và vẽ đường theo dõi để phụ huynh ghi nhận dần, nhưng hệ thống cố ý **không tự kết luận** khi chưa có bảng chuẩn chiều cao chính thức.

#### Q3: Có cần API key (OpenAI / Anthropic) để chạy ứng dụng không?
**Trả lời:** Không bắt buộc. Nhờ thiết kế **mock-first**, toàn bộ các tính năng an toàn (cờ đỏ, chặn liều, tăng trưởng WHO, lịch tiêm, hỏi tình hình bé, trang bác sĩ `/doctor`) và thẻ chăm sóc đều chạy ổn định hoàn toàn không cần API key. Khi có `ANTHROPIC_API_KEY` hoặc `OPENAI_API_KEY`, LLM sẽ hỗ trợ trích xuất bổ sung và diễn đạt thẻ chăm sóc tự nhiên hơn.

#### Q4: Các tính năng trên Figma như tiêm bù (Catch-up), mốc phát triển, đăng nhập thật hay xuất HL7 FHIR R4 đã có chưa?
**Trả lời:** Các hạng mục này nằm trong đặc tả mục tiêu (`ARCHITECTURE.md` và `Report/Gate01_Brief_PRD_WireframeUIFlow.md`) cho các giai đoạn mở rộng sau MVP. Bản MVP hiện tại tập trung chạy thật end-to-end 3 năng lực cốt lõi: Theo dõi tăng trưởng/lịch tiêm, Cảnh báo cờ đỏ 115 + Trang bác sĩ demo, và Chặn liều thuốc kèm thẻ chăm sóc có nguồn.
