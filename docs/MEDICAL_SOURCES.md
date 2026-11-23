# DANH MỤC NGUỒN TRA CỨU Y KHOA & CƠ SỞ KHOA HỌC (VMEC-14)
**Hệ thống PediSafe AI – Trợ lý Nhi khoa & Hỗ trợ Lâm sàng**  
*Cơ sở pháp lý, phác đồ điều trị Bộ Y tế, tiêu chuẩn quốc tế WHO, CDC, DDInter và HL7 FHIR R4*

---

## 1. Giới thiệu & Tôn chỉ Lâm sàng

Trong lĩnh vực y tế, đặc biệt là Nhi khoa (Pediatrics), tính chính xác và an toàn là yếu tố sống còn. Mọi logic phân tích, phân loại triệu chứng, thuật toán tính toán tăng trưởng và cảnh báo dùng thuốc trong **PediSafe AI (VMEC-14)** đều được xây dựng dựa trên các văn bản quy phạm pháp luật, phác đồ điều trị chuẩn của **Bộ Y tế Việt Nam** và các tổ chức y tế quốc tế có uy tín hàng đầu (**WHO, CDC, AAP, DrugBank**).

Hệ thống cam kết **không tự suy diễn tri thức y khoa ngoài tài liệu kiểm chứng (Zero Hallucination)**.

---

## 2. Nguồn tra cứu Triệu chứng Cấp cứu & Cờ đỏ (Red-Flags)

### 2.1. Phác đồ Xử trí Cấp cứu Nhi khoa – Bộ Y tế Việt Nam
* **Quyết định số 3312/QĐ-BYT:** *Hướng dẫn Chẩn đoán và Điều trị một số bệnh thường gặp ở trẻ em*, Bộ Y tế.
* **Quyết định số 153/QĐ-BYT & Quyết định số 2760/QĐ-BYT:** *Hướng dẫn Chẩn đoán, Điều trị Sốt xuất huyết Dengue*, Bộ Y tế.
* **Quyết định số 1450/QĐ-BYT:** *Hướng dẫn Xử trí Sốc phản vệ và Phản ứng dị ứng nặng*, Bộ Y tế.

### 2.2. Tài liệu Xử trí Lồng ghép Trẻ bệnh – Tổ chức Y tế Thế giới (WHO IMCI)
* **WHO IMCI (Integrated Management of Childhood Illness):** Hướng dẫn chuẩn hóa toàn cầu về sàng lọc và xử trí các dấu hiệu nguy kịch toàn thân ở trẻ nhỏ từ $0$ đến $5$ tuổi.
* **Các dấu hiệu nguy hiểm toàn thân (General Danger Signs) được PediSafe AI mã hóa vào bộ lọc tất định:**
  1. **Không thể uống hoặc bú được:** Trẻ bỏ bú hoàn toàn hoặc nôn tất cả mọi thứ sau khi ăn/uống.
  2. **Co giật:** Xuất hiện cơn co giật trong đợt bệnh hiện tại hoặc tiền sử co giật do sốt cao.
  3. **Ngủ li bì hoặc khó đánh thức:** Trẻ lơ mơ, không tương tác, phản xạ chậm bất thường.
  4. **Thở rít khi nằm yên hoặc Thở co rút lõm lồng ngực:** Dấu hiệu tắc nghẽn đường hô hấp trên hoặc viêm phổi nặng.
  5. **Sốt ở trẻ sơ sinh dưới 3 tháng tuổi ($\ge 38.0^\circ\text{C}$):** Bắt buộc đánh giá nhiễm khuẩn huyết hoặc viêm màng não sơ sinh.
  6. **Ban xuất huyết / Tử ban:** Các chấm/mảng xuất huyết dưới da không biến mất khi ấn kính (dấu hiệu nghi ngờ nhiễm khuẩn não mô cầu hoặc sốt xuất huyết có dấu hiệu cảnh báo).

---

## 3. Nguồn tra cứu Chuẩn Tăng trưởng Thể chất (Growth Standards)

### 3.1. Tiêu chuẩn Tăng trưởng Trẻ em của WHO (WHO Child Growth Standards)
* **Bộ dữ liệu chuẩn:** *WHO Child Growth Standards: Methods and development* (Dành cho trẻ từ $0$ đến $60$ tháng tuổi) và *WHO Reference 2007* (Dành cho trẻ từ $5$ đến $19$ tuổi).
* **Nguồn dữ liệu tham khảo Việt Nam:** Bảng nhu cầu dinh dưỡng khuyến nghị cho người Việt Nam (Viện Dinh Dưỡng Quốc Gia – Bộ Y tế).

### 3.2. Thuật toán LMS và Công thức Tính Z-score
Hệ thống sử dụng phương pháp **Box-Cox Power Exponential / LMS** chuẩn của WHO để tính toán chính xác chỉ số độ lệch chuẩn ($Z\text{-score}$) dựa trên $3$ tham số theo tháng tuổi và giới tính:
- $L$ (Power parameter - hệ số làm phẳng độ lệch).
- $M$ (Median - giá trị trung vị chuẩn).
- $S$ (Coefficient of variation - hệ số biến thiên).

$$\text{Khi } L \neq 0: \quad Z = \frac{\left(\frac{X}{M}\right)^L - 1}{L \cdot S}$$

$$\text{Khi } L = 0: \quad Z = \frac{\ln\left(\frac{X}{M}\right)}{S}$$

*Trong đó $X$ là số đo cân nặng, chiều dài/chiều cao hoặc vòng đầu thực tế của trẻ.*

### 3.3. Bảng Phân loại Tình trạng Dinh dưỡng theo Z-score
| Chỉ số Z-score | Tương ứng Percentile | Phân loại Tình trạng Dinh dưỡng |
| :--- | :--- | :--- |
| **$Z < -3$** | $< 0.1\text{th}$ | Suy dinh dưỡng cấp tính nặng / Thấp còi nghiêm trọng |
| **$-3 \le Z < -2$** | $0.1\text{th} - 2.3\text{rd}$ | Nguy cơ suy dinh dưỡng thể nhẹ cân / Thấp còi |
| **$-2 \le Z \le +2$** | $2.3\text{rd} - 97.7\text{th}$ | **Bình thường (Chuẩn tăng trưởng lý tưởng)** |
| **$+2 < Z \le +3$** | $97.7\text{th} - 99.9\text{th}$ | Thừa cân |
| **$Z > +3$** | $> 99.9\text{th}$ | Béo phì |
| **Độ lệch $\Delta Z < -0.67$** | Cắt qua đường bách phân vị | **Cảnh báo Chậm tăng trưởng / Chững cân liên tiếp** |

---

## 4. Nguồn tra cứu Tiêm chủng & Quy tắc Bù Mũi Trễ (Catch-up)

### 4.1. Khung Pháp lý Tiêm chủng Mở rộng tại Việt Nam
* **Thông tư số 10/2024/TT-BYT** *(có hiệu lực từ ngày 01/08/2024)* của Bộ Y tế: *Ban hành Danh mục bệnh truyền nhiễm, đối tượng và lịch tiêm chủng bắt buộc trong Chương trình Tiêm chủng Mở rộng (TCMR)*.
  - Vắc-xin Viêm gan B liều sơ sinh ($24$ giờ đầu sau sinh).
  - Vắc-xin Lao (BCG) trong tháng đầu.
  - Vắc-xin phối hợp DPT-VGB-Hib (Bạch hầu, Ho gà, Uốn ván, Viêm gan B, Hib) lúc $2, 3, 4$ tháng tuổi.
  - Vắc-xin Bại liệt (bOPV đường uống lúc $2, 3, 4$ tháng; IPV đường tiêm lúc $5$ tháng và $9$ tháng).
  - Vắc-xin Sởi đơn lúc $9$ tháng; Sởi - Rubella (MR) lúc $18$ tháng.
  - Vắc-xin Viêm não Nhật Bản ($3$ mũi cơ bản từ $1$ tuổi).

### 4.2. Lịch Tiêm bù theo Khuyến cáo Quốc tế (CDC Catch-up Immunization Schedule)
* **Tài liệu chuẩn:** *Advisory Committee on Immunization Practices (ACIP) – Child and Adolescent Immunization Schedule for ages 18 years or younger*, CDC Hoa Kỳ.
* **Nguyên tắc cốt lõi của động cơ Catch-up:**
  1. **Không lặp lại:** Không bắt buộc trẻ phải tiêm lại từ đầu nếu khoảng cách giữa các mũi bị gián đoạn hoặc kéo dài hơn so với lịch hẹn thông thường.
  2. **Khoảng cách tối thiểu (`min_interval_weeks`):** Khoảng cách giữa các liều liên tiếp không được ngắn hơn khoảng cách tối thiểu sinh học (thường là $4$ tuần đối với đa số vắc-xin bất hoạt, trừ trường hợp đặc biệt).
  3. **Độ tuổi tối thiểu (`min_age_weeks`):** Tuyệt đối không tiêm trước độ tuổi tối thiểu cho phép của từng loại sinh phẩm y tế.

---

## 5. Nguồn tra cứu An toàn Dược & Chống chỉ định Nhi khoa

### 5.1. Dược thư & Cơ sở Dữ liệu Tra cứu Thuốc
* **Dược thư Quốc gia Việt Nam** *(Ban hành theo Quyết định của Bộ trưởng Bộ Y tế - Tái bản lần thứ III)*.
* **DDInter (Drug-Drug Interaction Database):** Cơ sở dữ liệu khoa học về cơ chế tương tác thuốc và chống chỉ định lâm sàng.
* **DrugBank Online:** Thông tin dược lý học, độc tính và dược động học ở trẻ nhỏ.

### 5.2. Danh mục Chống chỉ định Nguy cơ Cao được Cài đặt Cứng (Hard Rules)
1. **Aspirin (Acid Acetylsalicylic):** Chống chỉ định tuyệt đối ở trẻ em và vị thành niên khi đang sốt do nhiễm virus (cúm, thủy đậu) do nguy cơ gây **Hội chứng Reye** (phù não và suy gan cấp tính với tỷ lệ tử vong cao).
2. **Mật ong (Honey):** Chống chỉ định tuyệt đối cho trẻ **dưới 12 tháng tuổi** do hệ tiêu hóa chưa hoàn thiện có nguy cơ nhiễm bào tử *Clostridium botulinum*, dẫn đến ngộ độc độc tố botulinum gây liệt cơ và suy hô hấp.
3. **Ibuprofen / NSAIDs:** Chống chỉ định hoặc thận trọng cao khi trẻ sốt chưa loại trừ **Sốt xuất huyết Dengue** (nguy cơ ức chế kết tập tiểu cầu gây xuất huyết tiêu hóa ồ ạt) hoặc khi trẻ có biểu hiện **Mất nước nặng** (nguy cơ suy thận cấp do giảm tưới máu thận).
4. **Thuốc ho/cảm dạng kết hợp OTC (chứa Codein, Dextromethorphan, Kháng Histamin thế hệ 1):** Chống chỉ định cho trẻ **dưới 2 tuổi** (khuyến cáo của FDA và Hội Nhi khoa Việt Nam) do nguy cơ gây ức chế thần kinh trung ương và suy hô hấp.

---

## 6. Đặc tả Chuẩn Trao đổi Dữ liệu Y tế HL7 FHIR R4

Hệ thống PediSafe AI xuất toàn bộ dữ liệu lâm sàng sang chuẩn **HL7 FHIR Release 4 (FHIR R4)** nhằm bảo đảm tính tương thích, liên thông với các hệ thống Bệnh án Điện tử (EMR) và Quản lý Bệnh viện (HIS).

### 6.1. Bảng Ánh xạ Tài nguyên (FHIR Resources Mapping)

| Phân hệ Nghiệp vụ | HL7 FHIR R4 Resource | Các trường Dữ liệu Cốt lõi | Hệ thống Mã hóa (Coding System) |
| :--- | :--- | :--- | :--- |
| **Thông tin Bé** | `Patient` | `id`, `name`, `gender`, `birthDate`, `contact` | FHIR `AdministrativeGender` |
| **Phụ huynh / Giám hộ** | `RelatedPerson` | `patient`, `relationship`, `name`, `telecom` | FHIR `v3-RoleCode` (MTH: Mother, FTH: Father) |
| **Chỉ số Cân nặng** | `Observation` | `code`, `valueQuantity`, `subject`, `effectiveDateTime` | **LOINC**: `29463-7` (Body weight) |
| **Chỉ số Chiều cao** | `Observation` | `code`, `valueQuantity`, `subject`, `effectiveDateTime` | **LOINC**: `8302-2` (Body height) |
| **Chỉ số Vòng đầu** | `Observation` | `code`, `valueQuantity`, `subject`, `effectiveDateTime` | **LOINC**: `8287-5` (Head circumference) |
| **Thân nhiệt khi ốm** | `Observation` | `code`, `valueQuantity` (degC), `subject` | **LOINC**: `8310-5` (Body temperature) |
| **Triệu chứng Lâm sàng** | `Condition` | `clinicalStatus`, `verificationStatus`, `code` | **ICD-10** (Ví dụ: `R50.9` Sốt, `R11` Nôn, `A09` Tiêu chảy) |
| **Cảnh báo Cờ đỏ / Thuốc** | `Flag` / `DetectedIssue` | `status`, `severity`, `category`, `code` | Severity: `fatal`, `high`, `moderate` |
| **Mũi tiêm chủng** | `Immunization` | `status`, `vaccineCode`, `occurrenceDateTime` | Mã vắc-xin Bộ Y tế hoặc mã **CVX** quốc tế |
| **Phiếu chuyển Bác sĩ (HITL)** | `Task` | `status`, `intent`, `priority`, `focus`, `requester` | Priority: `stat` (Critical), `urgent` (High) |

### 6.2. Cấu trúc Mẫu FHIR Bundle (Clinical Summary JSON)

```json
{
  "resourceType": "Bundle",
  "id": "pedisafe-encounter-summary-001",
  "type": "collection",
  "entry": [
    {
      "resource": {
        "resourceType": "Patient",
        "id": "child-minh-khoi",
        "name": [{ "family": "Nguyễn", "given": ["Minh Khôi"] }],
        "gender": "male",
        "birthDate": "2025-09-15"
      }
    },
    {
      "resource": {
        "resourceType": "Observation",
        "status": "final",
        "category": [{ "coding": [{ "system": "http://terminology.hl7.org/CodeSystem/observation-category", "code": "vital-signs" }] }],
        "code": {
          "coding": [{ "system": "http://loinc.org", "code": "8310-5", "display": "Body temperature" }]
        },
        "subject": { "reference": "Patient/child-minh-khoi" },
        "effectiveDateTime": "2026-11-21T14:30:00+07:00",
        "valueQuantity": { "value": 39.0, "unit": "Cel", "system": "http://unitsofmeasure.org", "code": "Cel" }
      }
    },
    {
      "resource": {
        "resourceType": "Condition",
        "clinicalStatus": { "coding": [{ "system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active" }] },
        "code": {
          "coding": [{ "system": "http://hl7.org/fhir/sid/icd-10", "code": "R50.9", "display": "Fever, unspecified" }]
        },
        "subject": { "reference": "Patient/child-minh-khoi" }
      }
    },
    {
      "resource": {
        "resourceType": "Flag",
        "status": "active",
        "code": { "text": "DOSAGE_REQUEST_BLOCKED: Patient requested Ibuprofen 5ml" },
        "subject": { "reference": "Patient/child-minh-khoi" }
      }
    }
  ]
}
```

---

## 7. Quy trình Kiểm định & Cập nhật Dữ liệu Lâm sàng

1. **Chu kỳ Rà soát:** Kho tài liệu tri thức (RAG) và các bảng quy tắc tất định được định kỳ rà soát 6 tháng/lần theo các hướng dẫn mới nhất của Bộ Y tế Việt Nam.
2. **Thẩm định Chuyên môn:** Mọi tài liệu và quy tắc an toàn thuốc trước khi nạp vào hệ thống bắt buộc phải được thẩm định bởi Hội đồng Cố vấn Y khoa (Bác sĩ Chuyên khoa Nhi và Dược sĩ Lâm sàng).
3. **Kiểm toán Hệ thống:** Toàn bộ lịch sử các quyết định kích hoạt cờ đỏ và chặn liều thuốc đều được lưu trữ phân tích vết (Audit Trail) để đối chiếu hiệu quả an toàn định kỳ.

---
## 8. Ma Trận Kiểm Kê & Thẩm Định Nguồn Dữ Liệu Lâm Sàng (Data Sources Catalog)
> **Bảng tính Google Sheets trực tuyến:** [PediSafe AI — Clinical Data Sources Matrix](https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0#gid=0)  
> **Bản lưu trữ nội bộ (Offline Snapshot):** [docs/data_sources_catalog.csv](data_sources_catalog.csv)  
> *Lưu ý: Các mục gắn nhãn **"Cần xác minh"** (như Thông tư 13/2026/TT-BYT, QĐ 1675/QĐ-BYT) đang chờ đối chiếu bản ký gốc; hiện hệ thống ưu tiên áp dụng các văn bản đã xác minh hiệu lực như **Thông tư 10/2024/TT-BYT** và **QĐ 3312/QĐ-BYT**.*

| STT | Phân hệ / Chức năng | Tên nguồn / Văn bản quy phạm | Cơ quan ban hành | Nội dung dữ liệu khai thác | Vai trò & Khả dụng | URL / Nguồn tham chiếu |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Theo dõi tăng trưởng** | WHO Child Growth Standards 2006 | WHO | Chuẩn tăng trưởng 0–60 tháng (birth to 5 years): chiều dài/chiều cao/tuổi, cân nặng/tuổi, cân nặng/chiều cao, BMI/tuổi, vòng đầu | Quốc tế; dùng làm chuẩn tăng trưởng (Cao) | [Truy cập](https://www.who.int/tools/child-growth-standards/standards) |
| 2 | **Theo dõi tăng trưởng** | WHO Growth Reference 2007 | WHO | Tham chiếu tăng trưởng 5–19 tuổi: chiều cao/tuổi, BMI/tuổi; cân nặng/tuổi đến 10 tuổi | Quốc tế; dùng làm chuẩn tham chiếu (Cao) | [Truy cập](https://www.who.int/tools/growth-reference-data-for-5to19-years/indicators) |
| 3 | **Theo dõi tăng trưởng** | Viện Dinh dưỡng Quốc gia | Việt Nam | Tài liệu hướng dẫn dinh dưỡng, đánh giá tăng trưởng và suy dinh dưỡng (kết luận thể trạng từ chỉ số z-score tra theo WHO) | Nguồn Việt Nam tham khảo/đối chiếu (Trung bình) | [Truy cập](https://viendinhduong.vn/vi/article/tin-tuc/cach-danh-gia-tinh-trang-dinh-duong-bang-nhan-trac-tai-cong-dong-68ab03e5c63007e10f05ca85) |
| 4 | **Suy dinh dưỡng cấp tính** | Quyết định 4487/QĐ-BYT | Bộ Y tế | Hướng dẫn chẩn đoán và điều trị bệnh suy dinh dưỡng cấp tính ở trẻ em từ 0 đến 72 tháng tuổi | Nguồn pháp lý/chuyên môn (Trung bình) | [Truy cập](https://luatvietnam.vn/y-te/quyet-dinh-4487-qd-byt-bo-y-te-107582-d1.html) |
| 5 | **Chăm sóc trẻ** | Nuôi dưỡng trẻ nhỏ (Tài liệu giảng viên cho Cán bộ Y tế tuyến cơ sở) | Bộ Y tế / Alive & Thrive | Phụ lục 1: Một số chỉ số và khái niệm về nuôi dưỡng trẻ nhỏ; Phụ lục 2: Gợi ý thực đơn ăn bổ sung cho trẻ 6–23 tháng tuổi | Tài liệu tham khảo chăm sóc dinh dưỡng (Trung bình) | [Truy cập](https://www.aliveandthrive.org/sites/default/files/attachments/IYCF-Training-Manual_Vn.pdf) |
| 6 | **Mốc phát triển, khám định kỳ** | Quyết định 1675/QĐ-BYT (cần xác minh bản gốc) | Bộ Y tế | Hướng dẫn khám sức khỏe định kỳ hằng năm trẻ dưới 6 tuổi; đánh giá dinh dưỡng, phát triển và sàng lọc | Nguồn pháp lý/chuyên môn cần xác minh bản gốc (Cần xác minh) | [Link 1](https://moh.gov.vn/) • [Link 2](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1675-QD-BYT-2026-huong-dan-kham-suc-khoe-dinh-ky-cho-tre-em-duoi-06-tuoi-710150.aspx?tab=7) |
| 7 | **Lịch tiêm chủng** | Thông tư 13/2026/TT-BYT (cần xác minh bản gốc) | Bộ Y tế | Khung pháp lý về hoạt động tiêm chủng; cần đối chiếu điều khoản chuyển tiếp so với Thông tư 10/2024/TT-BYT | Nguồn pháp lý ưu tiên (Cần xác minh) | [Truy cập](https://moh.gov.vn/) |
| 8 | **Lịch tiêm chủng** | Quyết định 94/QĐ-PB (cần xác minh bản gốc) | Cục Phòng bệnh / Bộ Y tế | Hướng dẫn lịch tiêm và sử dụng vắc-xin; có nội dung về đối tượng, độ tuổi, lịch tiêm hoặc uống | Nguồn chuyên môn cần xác minh (Cần xác minh) | [Truy cập](https://yhdp.vn/van-ban-phap-ly) |
| 9 | **Lịch tiêm chủng** | Quyết định 1575/QĐ-BYT | Bộ Y tế | Hướng dẫn khám sàng lọc trước tiêm chủng đối với trẻ em | Nguồn pháp lý/chuyên môn sàng lọc trước tiêm (Trung bình) | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1575-QD-BYT-2023-Huong-dan-kham-sang-loc-truoc-tiem-chung-tre-em-560859.aspx) |
| 10 | **Cảnh báo triệu chứng nguy hiểm** | IMCI – Hướng dẫn xử trí lồng ghép trẻ bệnh | WHO / Bộ Y tế | Phân loại dấu hiệu nguy hiểm toàn thân và các nhóm bệnh trẻ em; ưu tiên bản hướng dẫn được BYT chấp nhận | Nguồn hướng dẫn chuyên môn (Trung bình–cao) | [Truy cập](https://www.who.int/teams/maternal-newborn-child-adolescent-health-and-ageing/child-health/integrated-management-of-childhood-illness) |
| 11 | **Cảnh báo triệu chứng nguy hiểm** | Bệnh viện Nhi Trung ương | Việt Nam | Tài liệu tư vấn, dấu hiệu cần khám/cấp cứu, hướng dẫn chăm sóc trẻ | Nguồn bệnh viện tham khảo chuyên môn (Trung bình) | [Truy cập](https://benhviennhitrunguong.gov.vn/) |
| 12 | **Cảnh báo triệu chứng nguy hiểm** | Bộ test tình huống tiếng Việt do nhóm xây dựng | Nhóm dự án + bác sĩ nhi khoa | Câu mô tả triệu chứng tự nhiên của phụ huynh, nhiều cách diễn đạt, độ tuổi và mức độ khẩn cấp | Dữ liệu đánh giá nội bộ (Cao về tính cần thiết) | Tự xây dựng; không có URL |
| 13 | **Thuốc/tương tác thuốc** | Quyết định 5948/QĐ-BYT | Bộ Y tế | Danh mục tương tác thuốc chống chỉ định; phạm vi không đồng nghĩa cơ sở dữ liệu an toàn thuốc nhi khoa toàn diện | Nguồn pháp lý/chuyên môn (Trung bình) | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-5948-QD-BYT-2021-Danh-muc-tuong-tac-chong-chi-dinh-trong-thuc-hanh-lam-sang-499272.aspx) |
| 14 | **Thuốc/tương tác thuốc** | Công cụ tra cứu tương tác thuốc | Trung tâm DI & ADR Quốc gia | Tra cứu tương tác theo dữ liệu công cụ; cần kiểm tra API, điều khoản và khả năng truy cập tự động | Công cụ tham khảo chính thống (Trung bình) | [Link 1](https://tuongtacthuoc.ehealth.gov.vn/) • [Link 2](https://canhgiacduoc.org.vn/GioiThieuChung/TrangTinHoatDong/5632/Cong-cu-tra-cuu-dien-tu-tuong-tac-thuoc-chong-chi-dinh.htm) |
| 15 | **Suy dinh dưỡng cấp tính** | Quyết định 2989/QĐ-BYT (cần xác minh bản gốc) | Bộ Y tế | Hướng dẫn cập nhật về chẩn đoán và điều trị suy dinh dưỡng cấp tính trẻ nhỏ 0–59 tháng tuổi | Nguồn chuyên môn/pháp lý cần xác minh | [Truy cập](https://kcb.vn/tin-tuc/huong-dan-chan-doan-va-dieu-tri-suy-dinh-duong-cap-tinh-o-tre-em-tu-0-den-59-thang-tuoi.html?categoryId=101795265) |
| 16 | **Chuẩn hóa dữ liệu** | HL7 FHIR R4 | HL7 International | Chuẩn trao đổi dữ liệu y tế; Patient, Observation, Immunization, Condition, MedicationStatement, QuestionnaireResponse | Chuẩn kỹ thuật quốc tế (Cao) | [Truy cập](https://hl7.org/fhir/R4/) |
| 17 | **Chuẩn hóa dữ liệu** | VN Core FHIR Implementation Guide | Cộng đồng/đơn vị phát triển IG; cần xác minh chủ quản và trạng thái | Profile và mapping tham chiếu cho bối cảnh Việt Nam; kiểm tra trạng thái draft/official | Tham khảo kỹ thuật; không mặc định là chuẩn BYT phê duyệt (Trung bình) | [Truy cập](https://vietnam-core.fhir.org/) |
| 18 | **Nguồn chuyên gia Việt Nam** | Đại học Y Dược TP.HCM | Đơn vị đào tạo/nghiên cứu | Có thể xin giáo trình, hướng dẫn bộ môn, chuyên gia thẩm định; chưa xác nhận dataset mở cụ thể | Nguồn chuyên gia, không mặc định là data mở (Thấp–trung bình) | [Truy cập](https://ump.edu.vn/) |
| 19 | **Nguồn chuyên gia Việt Nam** | Đại học Y Hà Nội | Đơn vị đào tạo/nghiên cứu | Có thể xin giáo trình, nghiên cứu và chuyên gia thẩm định; chưa xác nhận dataset mở cụ thể | Nguồn chuyên gia, không mặc định là data mở (Thấp–trung bình) | [Truy cập](https://hmu.edu.vn/) |
| 20 | **Chăm sóc trẻ** | Hướng dẫn chăm sóc trẻ sơ sinh sau khi ra viện | Bệnh viện Nhi Trung ương | Chăm sóc trẻ sơ sinh sau khi ra viện | Nguồn bệnh viện tham khảo chuyên môn (Trung bình) | [Truy cập](https://benhviennhitrunguong.gov.vn/8913.html) |
| 21 | **Thuốc/tương tác thuốc** | DDInter 2.0 (Drug-Drug Interaction Database) | SCBDD | Cơ sở dữ liệu tương tác thuốc và chống chỉ định lâm sàng | Nguồn tra cứu tương tác và chống chỉ định thuốc (Cao) | [Truy cập](https://ddinter2.scbdd.com/) |
| 22 | **Cảnh báo triệu chứng nguy hiểm** | Quyết định 3312/QĐ-BYT | Bộ Y tế | Tài liệu chuyên môn Hướng dẫn chẩn đoán và điều trị một số bệnh thường gặp ở trẻ em | Nguồn phác đồ lâm sàng cốt lõi của Bộ Y tế (Cao) | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-3312-QD-BYT-tai-lieu-chuyen-mon-Huong-dan-chan-doan-dieu-tri-benh-thuong-gap-o-tre-em-290444.aspx) |
