# HƯỚNG DẪN SỬ DỤNG HỆ THỐNG PEDISAFE AI (VMEC-14)
**Dành cho Phụ huynh & Bác sĩ Nhi khoa (Human-in-the-Loop Console)**  
*Tài liệu tham chiếu chuẩn theo bản thiết kế [Figma Wireframes & UI Flow](https://www.figma.com/design/yJWDgaF5moVsWpcnXpIbHr/PediSafe-AI--VMEC-14--%E2%80%94-Wireframes---UI-Flow?node-id=0-1&t=nBGd6iCmO1e5sZlW-1)*

---

## MỤC LỤC
1. [Giới thiệu Chung & Đối tượng Sử dụng](#1-giới-thiệu-chung--đối-tượng-sử-dụng)
2. [Phần I: Hướng dẫn Dành cho Phụ huynh (Parent Portal)](#phần-i-hướng-dẫn-dành-cho-phụ-huynh-parent-portal)
   - [2.1. Quản lý Hồ sơ Đa Trẻ (Multi-Child Profile)](#21-quản-lý-hồ-sơ-đa-trẻ-multi-child-profile)
   - [2.2. Theo dõi Tăng trưởng Thể chất (Biểu đồ WHO Percentile)](#22-theo-dõi-tăng-trưởng-thể-chất-biểu-đồ-who-percentile)
   - [2.3. Quản lý Tiêm chủng & Tính Lịch Tiêm Bù (Catch-up)](#23-quản-lý-tiêm-chủng--tính-lịch-tiêm-bù-catch-up)
   - [2.4. Theo dõi Mốc Phát triển (Developmental Milestones)](#24-theo-dõi-mốc-phát-triển-developmental-milestones)
   - [2.5. Trợ lý AI khi Con Ốm & Nhật ký Triệu chứng](#25-trợ-lý-ai-khi-con-ốm--nhật-ký-triệu-chứng)
   - [2.6. Quy trình Cảnh báo Cờ đỏ Cấp cứu (Emergency Red-Flags)](#26-quy-trình-cảnh-báo-cờ-đỏ-cấp-cứu-emergency-red-flags)
   - [2.7. Quy trình Chặn Liều thuốc & Chờ Bác sĩ Duyệt (HITL)](#27-quy-trình-chặn-liều-thuốc--chờ-bác-sĩ-duyệt-hitl)
3. [Phần II: Hướng dẫn Dành cho Bác sĩ Nhi khoa (Clinical HITL Console)](#phần-ii-hướng-dẫn-dành-cho-bác-sĩ-nhi-khoa-clinical-hitl-console)
   - [3.1. Hàng đợi Phân tầng Ưu tiên (Triage Queue)](#31-hàng-đợi-phân-tầng-ưu-tiên-triage-queue)
   - [3.2. Đọc Bệnh án Tóm tắt Chuẩn hóa (SOAP Note & FHIR R4)](#32-đọc-bệnh-án-tóm-tắt-chuẩn-hóa-soap-note--fhir-r4)
   - [3.3. Phê duyệt, Chỉnh sửa Chỉ định & Phản hồi Phụ huynh](#33-phê-duyệt-chỉnh-sửa-chỉ-định--phản-hồi-phụ-huynh)
4. [Câu hỏi Thường gặp (FAQ) & Xử lý Sự cố](#4-câu-hỏi-thường-gặp-faq--xử-lý-sự-cố)

---

## 1. Giới thiệu Chung & Đối tượng Sử dụng

PediSafe AI là giải pháp trợ lý y tế thông minh gồm hai phân hệ tương tác hai chiều:
1. **Phân hệ Phụ huynh (Parent Portal):** Giúp cha mẹ theo dõi sự phát triển thể chất, lịch tiêm chủng, ghi nhật ký diễn biến triệu chứng của trẻ và nhận hướng dẫn chăm sóc tại nhà an toàn, có trích dẫn nguồn.
2. **Phân hệ Bác sĩ Nhi khoa (Pediatrician HITL Console):** Bảng điều khiển phân loại ca bệnh theo mức độ khẩn cấp, cung cấp bệnh án tóm tắt có cấu trúc (chuẩn hóa mã ICD-10, LOINC, HL7 FHIR R4) giúp bác sĩ nắm bắt bệnh sử trong 15–30 giây để đưa ra quyết định lâm sàng chính xác.

---

## PHẦN I: HƯỚNG DẪN DÀNH CHO PHỤ HUYNH (PARENT PORTAL)

### 2.1. Quản lý Hồ sơ Đa Trẻ (Multi-Child Profile)
Hệ thống cho phép quản lý nhiều trẻ trên cùng một tài khoản mà không bị lẫn lộn dữ liệu y khoa giữa các bé.

- **Chuyển đổi hồ sơ:** Nhấp vào thanh menu góc trên màn hình: `[Đang chọn: Bé Minh Khôi (14 tháng) v]` để chuyển đổi giữa các con trong gia đình.
- **Thêm bé mới:** Nhấp `[+ Thêm bé]` và điền các trường bắt buộc:
  - Họ và tên bé.
  - Ngày sinh (dùng để tính chính xác tuổi theo ngày và tháng).
  - Giới tính (nam/nữ - quyết định chuẩn tham chiếu WHO).
  - Tuổi thai khi sinh (tuần thai - áp dụng hiệu chỉnh tuổi cho trẻ sinh non dưới 2 tuổi).
  - Tiền sử dị ứng (thuốc, thực phẩm) và bệnh lý bẩm sinh (nếu có).

> [!IMPORTANT]
> Khi bạn chuyển đổi hồ sơ, toàn bộ biểu đồ tăng trưởng, lịch tiêm chủng và ngữ cảnh hội thoại của Trợ lý AI sẽ tự động đồng bộ theo đúng độ tuổi và cân nặng của bé đang chọn.

---

### 2.2. Theo dõi Tăng trưởng Thể chất (Biểu đồ WHO Percentile)

Chức năng giúp phát hiện sớm nguy cơ suy dinh dưỡng, thấp còi hoặc thừa cân qua công thức LMS chuẩn của Tổ chức Y tế Thế giới (WHO).

1. Chọn tab **[Tăng trưởng]** ở cột trái giao diện.
2. Nhấp **`[+ Nhập số đo mới]`**:
   - Nhập ngày đo, cân nặng ($\text{kg}$), chiều cao/chiều dài nằm ($\text{cm}$) và vòng đầu ($\text{cm}$).
3. **Đọc biểu đồ đường cong bách phân vị (Percentile Curves):**
   - **Vùng lý tưởng ($15^{th} - 85^{th}$ bách phân vị):** Bé phát triển cân đối, đạt chuẩn.
   - **Đường $50^{th}$ (Đường nét đứt đậm):** Mức trung vị trung bình của trẻ em cùng lứa tuổi trên thế giới.
   - **Cảnh báo Lệch chuẩn:**
     - $Z\text{-score} < -2$ (dưới đường $3^{rd}$ percentile): Nguy cơ suy dinh dưỡng thể nhẹ cân hoặc thấp còi.
     - $Z\text{-score} > +2$ (trên đường $97^{th}$ percentile): Nguy cơ thừa cân, béo phì.
     - **Cảnh báo Chững cân:** Nếu đường tăng trưởng đi ngang hoặc đi xuống trong 2 lần đo liên tiếp cách nhau $\ge 1$ tháng, hệ thống sẽ gắn nhãn cảnh báo màu vàng để phụ huynh chú ý bổ sung dinh dưỡng hoặc đưa bé đi khám.

---

### 2.3. Quản lý Tiêm chủng & Tính Lịch Tiêm Bù (Catch-up)

Chương trình tiêm chủng được đối chiếu trực tiếp theo **Thông tư 10/2024/TT-BYT** (Tiêm chủng Mở rộng) và khuyến cáo vắc-xin dịch vụ.

- **Màu sắc trạng thái mũi tiêm:**
  - 🟢 **Xanh lá [Đã tiêm]:** Đã hoàn thành mũi tiêm.
  - 🔵 **Xanh dương [Sắp tới]:** Mũi tiêm dự kiến theo đúng lịch tháng tuổi.
  - 🔴 **Đỏ [Trễ lịch]:** Mũi tiêm đã qua tháng khuyến nghị nhưng chưa được đánh dấu tiêm.
- **Tính toán Lịch tiêm bù (Catch-up Vaccination Scheduler):**
  - Khi bé bị trễ một mũi (ví dụ: Viêm não Nhật Bản, 6-trong-1, Sởi-Quai bị-Rubella), bạn chỉ cần đánh dấu ngày tiêm thực tế.
  - **Nguyên tắc an toàn:** Hệ thống tự động tính ngày tiêm sớm nhất tiếp theo dựa trên **khoảng cách tối thiểu giữa các liều (`min_interval_weeks`)**.
  - **Lưu ý y khoa:** Bạn **KHÔNG PHẢI** cho bé tiêm lại từ đầu các mũi đã tiêm trước đó, chỉ cần tiêm tiếp tục theo lịch bù do hệ thống gợi ý.

---

### 2.4. Theo dõi Mốc Phát triển (Developmental Milestones)

Dựa trên bảng kiểm phát triển nhi khoa (Denver II và CDC Hoa Kỳ):
- Hệ thống hiển thị các mốc vận động thô, vận động tinh, ngôn ngữ và giao tiếp xã hội tương ứng với nhóm tháng tuổi hiện tại của bé.
- Phụ huynh tích chọn `[x]` vào các mốc bé đã đạt được. Nếu qua lứa tuổi mà bé chưa đạt được các mốc phát triển cốt lõi (Red-flag development), hệ thống sẽ gợi ý phụ huynh tham vấn bác sĩ chuyên khoa phát triển nhi.

---

### 2.5. Trợ lý AI khi Con Ốm & Nhật ký Triệu chứng

Khung chat thông minh ở cột phải màn hình đóng vai trò là sổ ghi bệnh sử và kênh tư vấn chăm sóc tại nhà.

1. **Ghi nhật ký triệu chứng bằng ngôn ngữ tự nhiên:**
   - Phụ huynh có thể nhắn tin như nói chuyện thông thường:
     > *"Bé sốt 39 độ C từ 2 giờ chiều qua, có ho húng hắng, uống nước được, chưa nôn trớ."*
   - AI sẽ tự động trích xuất các thông số: Nhiệt độ ($39.0^\circ\text{C}$), Thời gian sốt (ngày thứ 2), Triệu chứng kèm theo (ho) và ghi vào dòng thời gian (Timeline) của bé.
2. **Hướng dẫn chăm sóc tại nhà an toàn:**
   - AI sẽ giải đáp cách hạ sốt vật lý (mặc đồ thoáng mát, chườm ấm các vị trí nách, bẹn), cách pha và cho uống Oresol từng ngụm nhỏ, chế độ dinh dưỡng dễ tiêu.
   - **Minh bạch trích dẫn:** Mọi câu trả lời đều đính kèm nguồn gốc: `[Nguồn: Hướng dẫn Chăm sóc Trẻ ốm tại nhà - Bộ Y tế / WHO IMCI]`.

---

### 2.6. Quy trình Cảnh báo Cờ đỏ Cấp cứu (Emergency Red-Flags)

Hệ thống được tích hợp bộ lọc cấp cứu tất định chạy ngầm liên tục 24/7.

```
                    [Phụ huynh nhập triệu chứng vào chat]
                                     │
                                     ▼
                [Sàng lọc dấu hiệu Cờ đỏ Tất định (Red-Flags)]
                                     │
              ┌──────────────────────┴──────────────────────┐
              ▼                                             ▼
        [CÓ DẤU HIỆU CẤP CỨU]                         [AN TOÀN / KHÔNG CẤP CỨU]
              │                                             │
              ├──► Bật Banner Đỏ toàn màn hình               └──► Trả lời hướng dẫn RAG
              ├──► Nút gọi nhanh [Cấp cứu 115]                    kèm nguồn trích dẫn.
              └──► Đẩy ticket CRITICAL sang Bác sĩ
```

#### Các dấu hiệu Cờ đỏ khẩn cấp mà hệ thống sẽ lập tức cảnh báo:
1. Trẻ **dưới 3 tháng tuổi sốt từ $38.0^\circ\text{C}$ trở lên** (nguy cơ nhiễm trùng huyết sơ sinh cao).
2. Sốt cao kèm theo **co giật** hoặc trẻ rơi vào trạng thái **li bì, lơ mơ, khó đánh thức**.
3. Khó thở, thở nhanh bất thường, **thở co rút lõm lồng ngực**, thở rít hoặc môi đầu ngón tay tím tái.
4. Dấu hiệu mất nước nặng: Mắt trũng sâu, véo da bụng không đàn hồi, khóc không có nước mắt, thóp trũng hoặc trẻ bỏ bú hoàn toàn.
5. Xuất hiện **ban xuất huyết** (các nốt chấm đỏ tím dưới da, ấn kính hoặc căng da không mất màu).

> [!CAUTION]
> Khi xuất hiện Cảnh báo Đỏ, màn hình sẽ hiển thị số điện thoại cấp cứu **115** và hướng dẫn sơ cứu nhanh (ví dụ: đặt bé nằm nghiêng thông thoáng đường thở khi co giật, không nhét bất kỳ vật cứng nào vào miệng bé). Hãy lập tức đưa trẻ đến bệnh viện gần nhất!

---

### 2.7. Quy trình Chặn Liều thuốc & Chờ Bác sĩ Duyệt (HITL)

Để bảo vệ trẻ khỏi nguy cơ ngộ độc thuốc và tổn thương gan/thận do quá liều:

- **Quy tắc An toàn Cốt lõi:** AI **TUYỆT ĐỐI KHÔNG** tính liều hoặc khuyên bạn cho trẻ uống bao nhiêu $\text{ml}$ hay $\text{mg}$ thuốc (kể cả Paracetamol, Ibuprofen, Kháng sinh hay Thuốc ho).
- **Khi phụ huynh hỏi liều:**
  1. AI sẽ từ chối đưa ra con số cụ thể và giải thích lý do an toàn (liều thuốc ở trẻ em bắt buộc phải tính chính xác dựa trên cân nặng thực tế và tiền sử lâm sàng).
  2. Quét kiểm tra chống chỉ định nguy hiểm (ví dụ: **cấm Aspirin** ở trẻ em vì nguy cơ hội chứng Reye; **cấm mật ong** cho trẻ dưới 1 tuổi vì nguy cơ ngộ độc độc tố botulinum; **thận trọng tuyệt đối với Ibuprofen** khi trẻ sốt chưa loại trừ sốt xuất huyết).
  3. Hệ thống tạo một yêu cầu tư vấn y khoa `[HIGH PRIORITY]` kèm toàn bộ tóm tắt bệnh sử chuyển đến **Bác sĩ Nhi khoa trực**.
  4. Khung chat hiển thị trạng thái: *"Yêu cầu của bạn đã được chuyển cho Bác sĩ Nhi khoa kiểm duyệt..."*. Khi bác sĩ duyệt xong, chỉ định sẽ lập tức xuất hiện ngay trong khung chat của bạn.

---

## PHẦN II: HƯỚNG DẪN DÀNH CHO BÁC SĨ NHI KHOA (CLINICAL HITL CONSOLE)

Giao diện Bác sĩ Nhi khoa (**Clinical Console**) được thiết kế tối ưu hóa thời gian, giúp bác sĩ nắm trọn bệnh sử trong vài giây và phê duyệt chỉ định chỉ với 1–2 thao tác.

### 3.1. Hàng đợi Phân tầng Ưu tiên (Triage Queue)
Tại cột bên trái màn hình, danh sách các ca bệnh cần can thiệp được tự động sắp xếp theo thứ tự mức độ khẩn cấp:

| Nhãn Thẻ | Tiêu chuẩn Phân loại | Hành động Yêu cầu từ Bác sĩ |
| :--- | :--- | :--- |
| 🔴 **`CRITICAL`** | Ca có dấu hiệu cờ đỏ cấp cứu (trẻ $<3$m sốt, co giật, suy hô hấp, li bì). | Đánh giá ngay lập tức; liên hệ khẩn cấp hoặc xác nhận hướng dẫn phụ huynh gọi xe cấp cứu 115. |
| 🟠 **`HIGH`** | Phụ huynh hỏi liều dùng thuốc hạ sốt/kháng sinh hoặc hệ thống phát hiện nguy cơ vi phạm chống chỉ định. | Kiểm tra cân nặng, tiền sử bệnh án và nhập/phê duyệt liều thuốc an toàn kèm căn dặn. |
| 🟡 **`WARN`** | Cảnh báo chững cân/suy dinh dưỡng thể nặng hoặc trễ lịch tiêm chủng nhiều mũi liên tiếp. | Xem xét tư vấn chế độ ăn dặm hoặc phê duyệt kế hoạch tiêm bù. |

---

### 3.2. Đọc Bệnh án Tóm tắt Chuẩn hóa (SOAP Note & FHIR R4)
Khi bác sĩ chọn một ca bệnh, cột giữa và cột phải sẽ hiển thị toàn bộ hồ sơ lâm sàng có cấu trúc mà không cần phải đọc lịch sử chat dài dòng:

1. **Thông tin Bệnh nhi:** Tên bé, tháng tuổi, cân nặng thực tế kèm chỉ số độ lệch chuẩn $Z\text{-score}$, tiền sử dị ứng đã biết.
2. **Tóm tắt Lâm sàng (Structured SOAP):**
   - **Chief Complaint (Lý do phụ huynh hỏi):** Trích xuất ngắn gọn vấn đề cốt lõi.
   - **Timeline Triệu chứng:** Diễn biến nhiệt độ và biểu hiện qua các giờ, đã được hệ thống chuẩn hóa sang mã danh pháp y khoa quốc tế:
     - Mã hóa bệnh danh & triệu chứng: **ICD-10** (Ví dụ: `R50.9` - Sốt không đặc hiệu).
     - Mã hóa kết quả đo sinh hiệu: **LOINC** (Ví dụ: `8310-5` - Thân nhiệt cơ thể).
   - **Khối Kiểm tra Quy tắc (Deterministic Verification Box):** Báo cáo kết quả quét Cờ đỏ, Quét chống chỉ định thuốc (DDInter Check).
3. **Chuẩn hóa HL7 FHIR R4 Bundle:**
   - Bác sĩ có thể nhấp **`[Copy JSON]`** hoặc **`[Validate R4]`** để trích xuất toàn bộ gói dữ liệu bệnh án dưới dạng chuẩn quốc tế `HL7 FHIR R4` (gồm các tài nguyên: `Patient`, `Observation`, `Condition`, `Flag`) để liên thông vào hệ thống Bệnh án Điện tử (EMR/HIS) của bệnh viện.

---

### 3.3. Phê duyệt, Chỉnh sửa Chỉ định & Phản hồi Phụ huynh

1. Bác sĩ xem bản nháp trả lời do AI đề xuất trong ô **`PHẢN HỒI CỦA BÁC SĨ (HITL OVERRIDE)`**.
2. **Thực hiện thao tác:**
   - **Chỉnh sửa / Nhập liều thuốc:** Bác sĩ trực tiếp sửa đổi liều dùng phù hợp với cân nặng của trẻ (Ví dụ: *"Uống Paracetamol liều 10–15 mg/kg, tức 1 gói 150mg mỗi 4–6 giờ khi sốt $\ge 38.5^\circ\text{C}$"*).
   - Bấm **`[Phê duyệt & Gửi Phụ huynh]`**: Câu trả lời sẽ lập tức được đẩy thẳng về giao diện chat của cha mẹ với nhãn xác nhận: `BS. [Tên Bác sĩ] (Đã duyệt - Thời gian)`.
   - Nếu nhận thấy ca bệnh cần thăm khám trực tiếp: Bấm nút **`[Yêu cầu đặt lịch khám trực tiếp]`**, hệ thống sẽ gửi thông báo khuyên cha mẹ đưa bé đến phòng khám chuyên khoa.

---

## 4. Câu hỏi Thường gặp (FAQ) & Xử lý Sự cố

#### Q1: Vì sao AI từ chối trả lời câu hỏi: "Con tôi 10kg sốt 39 độ uống bao nhiêu gói Hapacol"?
**Trả lời:** Đây là tính năng an toàn bắt buộc của PediSafe AI. Việc tư vấn liều lượng thuốc qua tin nhắn tự động tiềm ẩn rủi ro quá liều hoặc dùng nhầm thuốc nếu trẻ mắc bệnh nền (suy gan, suy thận, thiếu men G6PD). Hệ thống sẽ chuyển câu hỏi này cho Bác sĩ Nhi trực duyệt nhằm bảo đảm an toàn tuyệt đối cho bé.

#### Q2: Trẻ bị trễ mũi tiêm 6-trong-1 hai tháng thì có phải tiêm lại từ mũi 1 không?
**Trả lời:** Không. Theo quy định của Bộ Y tế và khuyến cáo CDC, việc tiêm chủng trễ không làm giảm đáp ứng miễn dịch của các mũi trước đó. Động cơ Catch-up Vaccine của PediSafe AI sẽ tự động tính ngày tiêm mũi tiếp theo cách mũi gần nhất tối thiểu 4 tuần mà không cần tiêm lại từ đầu.

#### Q3: Dữ liệu hồ sơ của con tôi có được bảo mật không?
**Trả lời:** Mọi thông tin sức khỏe của trẻ đều được mã hóa và ẩn danh hóa (PHI Protection). Dữ liệu trao đổi giữa các cổng được chuẩn hóa theo chuẩn quốc tế HL7 FHIR R4 và tuân thủ các quy định hiện hành về bảo vệ dữ liệu cá nhân y tế.
