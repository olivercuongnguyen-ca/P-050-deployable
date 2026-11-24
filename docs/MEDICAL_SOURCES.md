# DANH MỤC NGUỒN TRA CỨU Y KHOA & CƠ SỞ KHOA HỌC (VMEC-14)
**Hệ thống PediSafe AI – Ứng dụng Trợ lý Sức khỏe Nhi khoa cho Phụ huynh**  
*Đối chiếu dữ liệu đã tích hợp vào MVP (`data/`) • Phác đồ Bộ Y tế • WHO • CDC • DDInter • HL7 FHIR R4*

---

## 1. Giới thiệu & Trạng thái Dữ liệu hiện tại trong MVP

Trong lĩnh vực Nhi khoa, tính minh bạch về nguồn dữ liệu và trạng thái kiểm duyệt là yêu cầu bắt buộc. Mọi quy tắc tất định trong `src/pedisafe/` và kho dữ liệu trong `data/` đều tách biệt rõ giữa **phần đã tích hợp vào MVP** và **phần thuộc kiến trúc mở rộng (Roadmap sau MVP)** — tuyệt đối không tự bịa số liệu y khoa.

### Bảng tổng hợp các file dữ liệu đang chạy thực tế trong `data/`

| File dữ liệu trong Repo | Nội dung & Phạm vi | Nguồn gốc đối chiếu | Trạng thái thẩm định |
| :--- | :--- | :--- | :--- |
| `data/who_lms/wfa_boys.csv`<br>`data/who_lms/wfa_girls.csv` | Tham số LMS (`age_days,L,M,S`) **Cân nặng theo tuổi** từ `0` đến `1856` ngày (~0–5 tuổi). Sinh tự động bằng `scripts/import_who_lms.py` từ bảng Excel gốc trong `data/raw/who/` (copy nguyên văn, không nội suy). | **WHO Child Growth Standards (2006)** — Weight-for-age expanded tables | **Đã trích từ bảng gốc WHO** *(chưa có bảng chiều cao/vòng đầu)* |
| `data/vaccine_schedule_vn.json` | Khung 7 mũi tiêm cơ bản (BCG, Viêm gan B sơ sinh, DPT-VGB-Hib 3 mũi, OPV mũi 1, Sởi mũi 1) kèm `disease_short` và `protects_against`. | **Thông tư 10/2024/TT-BYT** | **`verified: false`** *(khung MVP — cần đối chiếu đầy đủ bản gốc & bổ sung các mũi còn lại)* |
| `data/care_cards.yaml` | 5 thẻ chăm sóc tại nhà không chứa liều thuốc: `sot`, `ho`, `so_mui`, `tieu_chay`, `non` (gồm `steps`, `when_to_see_doctor`, `source`). | **WHO IMCI Chart Booklet (2014)** + **QĐ 3312/QĐ-BYT (07/08/2015)** | **`verified: false`** *(đã đối chiếu văn bản gốc; chờ người có chuyên môn y khoa duyệt)* |
| `data/pedisafe.db` | Cơ sở dữ liệu SQLite cục bộ (gitignored), tự động seed 3 bé demo (**Bé An**, **Bé Bảo**, **Bé Chi**). | Số đo sinh giả lập từ đường chuẩn WHO theo $Z$ mục tiêu chỉ để demo | **Dữ liệu giả lập demo** |

---

## 2. Nguồn tra cứu Triệu chứng Cấp cứu & Cờ đỏ (Red-Flags)

### 2.1. Văn bản Chuyên môn Đối chiếu
* **WHO IMCI Chart Booklet (WHO AFRO, bản 2014):** *Integrated Management of Childhood Illness* — mục Dấu hiệu nguy hiểm toàn thân (*General Danger Signs*), Sốt ở trẻ nhỏ, *When to return immediately*, *Cough or cold*, *Plan A: Treat for Diarrhoea at Home*.
* **Quyết định số 3312/QĐ-BYT ngày 07/08/2015 (Bộ Y tế):** *Hướng dẫn Chẩn đoán và Điều trị một số bệnh thường gặp ở trẻ em*:
  - Mục **Viêm phổi** (tr. 262): ngưỡng thở nhanh theo nhóm tuổi (`< 2` tháng $\ge 60$ lần/phút; `2–12` tháng $\ge 50$ lần/phút; `1–5` tuổi $\ge 40$ lần/phút) và dấu hiệu viêm phổi nặng.
  - Mục **Tiêu chảy cấp** (tr. 316–324): phác đồ bù nước A, dấu hiệu mất nước, chỉ định nhập viện và tái khám.
  - Mục **Co giật do sốt** (tr. 455–458) và mục **Dị vật đường thở**.
* **Các phác đồ bổ sung tham khảo cho giai đoạn mở rộng:** QĐ 153/QĐ-BYT & QĐ 2760/QĐ-BYT (Sốt xuất huyết Dengue), QĐ 1450/QĐ-BYT (Sốc phản vệ).

### 2.2. 7 Nhóm Cờ đỏ Tất định đã cài đặt trong `src/pedisafe/red_flags.py`
Bộ lọc chạy **trước** bước chặn liều thuốc, hoạt động không phân biệt dấu tiếng Việt và có xử lý phủ định trong cùng mệnh đề:

| Mã quy tắc (`code`) | Dấu hiệu nhận diện | Ghi chú đối chiếu chuyên môn |
| :--- | :--- | :--- |
| `fever_under_3m` | Trẻ **dưới 3 tháng tuổi** bị sốt ($\ge 38{,}0^\circ\text{C}$, hoặc nhắc có sốt dù chưa có số đo) | WHO IMCI gốc dùng ngưỡng **$< 2$ tháng**; code MVP chọn **$< 3$ tháng** để thận trọng hơn (cần nhóm/chuyên gia thống nhất khi duyệt `care_cards.yaml`). |
| `seizure` | Co giật, cơn giật, động kinh, trợn ngược, cứng người | Thẻ chăm sóc Sốt **đã chủ động loại bỏ** khuyến cáo cũ trong QĐ 3312 ("đặt vật mềm giữa hai hàm răng"), thay bằng khuyến cáo an toàn hiện hành: *không đưa bất cứ vật gì vào miệng trẻ*. |
| `lethargy` | Li bì, lơ mơ, mê man, hôn mê, bất tỉnh, khó đánh thức, mệt lả | Theo *General Danger Signs* — WHO IMCI. |
| `not_feeding` | Không bú/uống được, bỏ bú, bỏ uống | Theo *General Danger Signs* — WHO IMCI. |
| `breathing` | Khó thở, thở rút lõm lồng ngực, thở gấp, khò khè, thở rít, ngừng thở, tím tái | Theo WHO IMCI & QĐ 3312/QĐ-BYT (mục Viêm phổi, tr. 262). |
| `dehydration` | Mất nước nặng (thóp lõm, mắt trũng, khóc không có nước mắt, không tiểu 6–12 giờ) | Theo QĐ 3312/QĐ-BYT (mục Tiêu chảy cấp) & WHO IMCI. |
| `hemorrhagic_rash` | Ban xuất huyết, ban tím, chấm xuất huyết không mất khi ấn | Quy tắc an toàn bổ sung trong `red_flags.py` (không thuộc danh sách dấu hiệu toàn thân gốc của WHO IMCI/3312). |

> [!NOTE]
> Đối với hai chủ đề **`so_mui` (Sổ mũi / nghẹt mũi)** và **`non` (Nôn / ói)**, cả WHO IMCI lẫn QĐ 3312 đều không có mục riêng nên thẻ hiện tại ngắn gọn, bám sát các mục liên quan và cần chuyên gia nhi khoa bổ sung nếu mở rộng. Toàn bộ thẻ trong `data/care_cards.yaml` đã **lược bỏ mọi lượng ORS/kẽm/thuốc cụ thể** để tuân thủ tuyệt đối nguyên tắc không đưa liều.

---

## 3. Nguồn tra cứu Chuẩn Tăng trưởng Thể chất (Growth Standards)

### 3.1. Tiêu chuẩn đã áp dụng & Nguồn tham khảo
* **Đã tích hợp vào MVP:** Bảng **WHO Child Growth Standards (2006)** — *Weight-for-age expanded tables* (Cân nặng theo tuổi, từng ngày từ `0` đến `1856` ngày) cho bé trai và bé gái (`data/who_lms/wfa_{boys,girls}.csv`).
* **Chưa tích hợp (Roadmap mở rộng):** Bảng chuẩn **Chiều cao/chiều dài theo tuổi**, **Vòng đầu theo tuổi**, **WHO Reference 2007** (5–19 tuổi), và đối chiếu hướng dẫn phân loại nhân trắc cộng đồng của **Viện Dinh dưỡng Quốc gia Việt Nam** / QĐ 4487/QĐ-BYT / QĐ 2989/QĐ-BYT. *(Trong MVP hiện tại, chiều cao chỉ được lưu và vẽ biểu đồ theo dõi, không kết luận bình thường/bất thường.)*

### 3.2. Thuật toán LMS và Công thức Tính Z-score (`src/pedisafe/growth.py`)
Hệ thống tính chính xác $Z\text{-score}$ từ 3 tham số $(L, M, S)$ tra trực tiếp theo giới tính và `age_days`:

$$\text{Khi } |L| \ge 10^{-6}: \quad Z = \frac{\left(\frac{X}{M}\right)^L - 1}{L \cdot S}$$

$$\text{Khi } |L| < 10^{-6}: \quad Z = \frac{\ln\left(\frac{X}{M}\right)}{S}$$

*Trong đó $X$ là cân nặng đo được (kg); bách phân vị tính bằng hàm phân phối tích lũy chuẩn $\Phi(Z) \times 100$. Biểu đồ vẽ 5 đường chuẩn **P3, P15, P50, P85, P97** (hiển thị trên giao diện thành 2 vùng P15–P85 và P3–P97 kèm đường trung vị P50).*

### 3.3. Ngưỡng Cảnh báo Tăng trưởng trong MVP (`growth.py` & `cases.py`)
| Mã cờ (`flag`) | Điều kiện toán học | Nhãn cảnh báo & Hành động trong MVP |
| :--- | :--- | :--- |
| `underweight` | $Z < -2{,}0$ | Cân nặng thấp so với chuẩn WHO ($Z < -2$) → tự tạo ca **Cảnh báo** trên `/doctor` |
| `overweight` | $Z > +2{,}0$ | Cân nặng cao so với chuẩn WHO ($Z > +2$) → tự tạo ca **Cảnh báo** trên `/doctor` |
| `faltering` | $Z_{\text{trước}} - Z_{\text{sau}} > 0{,}67$ | Chững cân (tụt hơn 1 đường bách phân vị chính) → tự tạo ca **Cảnh báo** trên `/doctor` |
| *(Bình thường)* | $-2{,}0 \le Z \le +2{,}0$ và không chững cân | Nằm trong mức thường gặp so với chuẩn WHO |

---

## 4. Nguồn tra cứu Tiêm chủng (Vaccination Schedule)

### 4.1. Khung Pháp lý Tiêm chủng Mở rộng tại Việt Nam
* **Thông tư số 10/2024/TT-BYT** *(có hiệu lực từ ngày 01/08/2024)* của Bộ Y tế: *Ban hành Danh mục bệnh truyền nhiễm, đối tượng và lịch tiêm chủng bắt buộc trong Chương trình Tiêm chủng Mở rộng (TCMR)*.
* **Phạm vi đã đưa vào `data/vaccine_schedule_vn.json` (khung MVP, `verified: false`):**
  1. `BCG (lao)` — mũi 1 (0 ngày).
  2. `Viêm gan B sơ sinh` — mũi 1 (0 ngày).
  3. `DPT-VGB-Hib (5 trong 1)` — mũi 1, 2, 3 (60, 90, 120 ngày).
  4. `Bại liệt uống (OPV)` — mũi 1 (60 ngày).
  5. `Sởi` — mũi 1 (270 ngày).
* **Quy tắc nhắc lịch trong `src/pedisafe/vaccines.py`:** Sắp đến hạn (`due_soon`) khi còn $\le 7$ ngày (kể cả hôm nay); quá hạn (`overdue`) khi đã qua ngày dự kiến.

### 4.2. Nguồn Mở rộng cho Giai đoạn sau MVP (Tiêm bù & Sàng lọc)
* **Quyết định 1575/QĐ-BYT (2023):** Hướng dẫn khám sàng lọc trước tiêm chủng đối với trẻ em.
* **CDC ACIP Catch-up Immunization Schedule:** Cơ sở tham khảo cho bài toán tính lịch tiêm bù mũi trễ (`min_age_weeks`, `min_interval_weeks`, nguyên tắc không tiêm lại từ đầu) dự kiến tích hợp ở giai đoạn sau MVP.

---

## 5. Nguồn tra cứu An toàn Dược & Chặn Liều thuốc

### 5.1. Nguyên tắc Chặn Liều trong MVP (`src/pedisafe/dosage_guard.py`)
PediSafe AI **không đưa bất kỳ liều lượng thuốc nào** ở cả hai lớp:
1. **Lớp đầu vào (`is_dosage_question`):** Nhận diện ý định hỏi liều (`liều`, `bao nhiêu ml/mg/viên/gói/giọt/ống/thìa/muỗng`, `mg/kg`, `cách nhau mấy tiếng`, `gấp đôi`, hoặc tên thuốc hạ sốt/kháng sinh phổ biến như Paracetamol, Hapacol, Efferalgan, Panadol, Tylenol, Ibuprofen, Amoxicillin, Augmentin đi kèm ý hỏi cách uống/lượng).
2. **Lớp đầu ra (`scrub_output` trong `output_guard`):** Quét regex toàn bộ văn bản trả về để thay thế mọi cụm số + đơn vị liều bằng `[không đưa liều — hỏi bác sĩ/dược sĩ]`.

### 5.2. Tài liệu Tham khảo An toàn Dược & Chống chỉ định (Roadmap mở rộng)
* **Quyết định 5948/QĐ-BYT (2021):** Danh mục tương tác thuốc chống chỉ định trong thực hành lâm sàng (Bộ Y tế).
* **Trung tâm DI & ADR Quốc gia (`tuongtacthuoc.ehealth.gov.vn`):** Công cụ tra cứu tương tác thuốc chính thống tại Việt Nam.
* **Dược thư Quốc gia Việt Nam (tái bản lần III)**, **DDInter 2.0**, **DrugBank Online** và khuyến cáo **AAP / WHO** làm cơ sở cho module kiểm tra chống chỉ định nhi khoa (Aspirin và hội chứng Reye, mật ong trẻ $< 12$ tháng do *C. botulinum*, thận trọng Ibuprofen khi chưa loại trừ Sốt xuất huyết Dengue/mất nước nặng, tránh thuốc ho OTC đa thành phần cho trẻ $< 2$ tuổi).

---

## 6. Đặc tả Chuẩn Trao đổi Dữ liệu Y tế HL7 FHIR R4 (Kiến trúc Mục tiêu)

> [!NOTE]
> **Phạm vi hiện tại vs. Mục tiêu:** Bản MVP hiện lưu trữ bằng **SQLite (`data/pedisafe.db`)** và giao tiếp bằng JSON REST API (`src/api/pedisafe_routes.py`, `doctor_routes.py`). Bảng ánh xạ **HL7 FHIR R4** dưới đây là đặc tả chuẩn hóa dữ liệu cho giai đoạn tích hợp Bệnh án Điện tử (EMR/HIS) và màn hình Bác sĩ nâng cao theo [`ARCHITECTURE.md`](../ARCHITECTURE.md).

### 6.1. Bảng Ánh xạ Tài nguyên Mục tiêu (FHIR R4 Mapping)

| Phân hệ Nghiệp vụ | HL7 FHIR R4 Resource | Các trường Dữ liệu Cốt lõi | Hệ thống Mã hóa (Coding System) |
| :--- | :--- | :--- | :--- |
| **Thông tin Bé** | `Patient` | `id`, `name`, `gender`, `birthDate`, `contact` | FHIR `AdministrativeGender` |
| **Phụ huynh / Giám hộ** | `RelatedPerson` | `patient`, `relationship`, `name`, `telecom` | FHIR `v3-RoleCode` (`MTH`, `FTH`) |
| **Chỉ số Cân nặng** | `Observation` | `code`, `valueQuantity`, `subject`, `effectiveDateTime` | **LOINC**: `29463-7` (Body weight) |
| **Chỉ số Chiều cao** | `Observation` | `code`, `valueQuantity`, `subject`, `effectiveDateTime` | **LOINC**: `8302-2` (Body height) |
| **Chỉ số Vòng đầu** | `Observation` | `code`, `valueQuantity`, `subject`, `effectiveDateTime` | **LOINC**: `8287-5` (Head circumference) |
| **Thân nhiệt khi ốm** | `Observation` | `code`, `valueQuantity` (`Cel`), `subject` | **LOINC**: `8310-5` (Body temperature) |
| **Triệu chứng Lâm sàng** | `Condition` | `clinicalStatus`, `verificationStatus`, `code` | **ICD-10** (VD: `R50.9` Sốt, `R11` Nôn, `A09` Tiêu chảy) |
| **Cảnh báo Cờ đỏ / Thuốc** | `Flag` / `DetectedIssue` | `status`, `severity`, `category`, `code` | Severity: `fatal`, `high`, `moderate` |
| **Mũi tiêm chủng** | `Immunization` | `status`, `vaccineCode`, `occurrenceDateTime` | Mã vắc-xin Bộ Y tế hoặc mã **CVX** |
| **Ca chuyển Bác sĩ** | `Task` | `status`, `intent`, `priority`, `focus`, `requester` | Priority: `stat` (Khẩn cấp), `urgent` (Cảnh báo) |

---

## 7. Quy trình Kiểm định & Cập nhật Dữ liệu Lâm sàng

1. **Nguyên tắc `verified`:** Mọi mục trong `data/vaccine_schedule_vn.json` và `data/care_cards.yaml` đều mang trường `verified: false` cho đến khi người có chuyên môn y khoa rà soát trực tiếp với văn bản gốc mới được chuyển sang `true`.
2. **Kiểm thử tự động:** Các quy tắc an toàn (`red_flags`, `dosage_guard`, `growth`, `vaccines`, `chat_graph`) được kiểm tra bằng unit test trong `tests/test_pedisafe/` và bộ đánh giá `eval/datasets/golden_sample.jsonl` (57 kịch bản tiếng Việt).
3. **Đồng bộ danh mục nguồn:** Khi bảng kiểm kê nguồn trên Google Sheets cập nhật, chạy `python scripts/sync_google_sheet.py` để làm mới `docs/data_sources_catalog.csv`.

---

## 8. Ma Trận Kiểm Kê & Thẩm Định Nguồn Dữ Liệu Lâm Sàng (Data Sources Catalog)
> **Bảng tính Google Sheets trực tuyến:** [PediSafe AI — Clinical Data Sources Matrix](https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0#gid=0)  
> **Bản lưu trữ nội bộ (Offline Snapshot):** [`docs/data_sources_catalog.csv`](data_sources_catalog.csv)  
> *Lưu ý: Các mục gắn nhãn **"Cần xác minh"** (như Thông tư 13/2026/TT-BYT, QĐ 1675/QĐ-BYT) đang chờ đối chiếu bản ký gốc; hiện MVP ưu tiên áp dụng các nguồn đã xác minh gồm **WHO Child Growth Standards 2006 (WFA)**, **WHO IMCI Chart Booklet (2014)**, **QĐ 3312/QĐ-BYT (2015)** và khung **Thông tư 10/2024/TT-BYT**.*

| STT | Phân hệ / Chức năng | Tên nguồn / Văn bản quy phạm | Cơ quan ban hành | Nội dung dữ liệu khai thác | Trạng thái trong MVP / Khả dụng | URL / Nguồn tham chiếu |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Theo dõi tăng trưởng** | WHO Child Growth Standards 2006 | WHO | Chuẩn tăng trưởng 0–60 tháng (cân nặng/tuổi, chiều cao/tuổi, BMI/tuổi, vòng đầu) | **Đã tích hợp WFA (`data/who_lms/`)** • Khả dụng: Cao | [Truy cập](https://www.who.int/tools/child-growth-standards/standards) |
| 2 | **Theo dõi tăng trưởng** | WHO Growth Reference 2007 | WHO | Tham chiếu tăng trưởng 5–19 tuổi: chiều cao/tuổi, BMI/tuổi; cân nặng/tuổi đến 10 tuổi | Roadmap mở rộng • Khả dụng: Cao | [Truy cập](https://www.who.int/tools/growth-reference-data-for-5to19-years/indicators) |
| 3 | **Theo dõi tăng trưởng** | Viện Dinh dưỡng Quốc gia | Việt Nam | Tài liệu hướng dẫn dinh dưỡng, đánh giá tăng trưởng và suy dinh dưỡng (kết luận thể trạng từ chỉ số z-score tra theo WHO) | Nguồn đối chiếu VN • Khả dụng: Trung bình | [Truy cập](https://viendinhduong.vn/vi/article/tin-tuc/cach-danh-gia-tinh-trang-dinh-duong-bang-nhan-trac-tai-cong-dong-68ab03e5c63007e10f05ca85) |
| 4 | **Suy dinh dưỡng cấp tính** | Quyết định 4487/QĐ-BYT | Bộ Y tế | Hướng dẫn chẩn đoán và điều trị bệnh suy dinh dưỡng cấp tính ở trẻ em từ 0 đến 72 tháng tuổi | Nguồn pháp lý/chuyên môn • Khả dụng: Trung bình | [Truy cập](https://luatvietnam.vn/y-te/quyet-dinh-4487-qd-byt-bo-y-te-107582-d1.html) |
| 5 | **Chăm sóc trẻ** | Nuôi dưỡng trẻ nhỏ (Tài liệu giảng viên cho Cán bộ Y tế tuyến cơ sở) | Bộ Y tế / Alive & Thrive | Phụ lục 1: Chỉ số và khái niệm nuôi dưỡng trẻ nhỏ; Phụ lục 2: Gợi ý thực đơn ăn bổ sung cho trẻ 6–23 tháng tuổi | Tham khảo dinh dưỡng • Khả dụng: Trung bình | [Truy cập](https://www.aliveandthrive.org/sites/default/files/attachments/IYCF-Training-Manual_Vn.pdf) |
| 6 | **Mốc phát triển, khám định kỳ** | Quyết định 1675/QĐ-BYT *(cần xác minh bản gốc)* | Bộ Y tế | Hướng dẫn khám sức khỏe định kỳ hằng năm trẻ dưới 6 tuổi; đánh giá dinh dưỡng, phát triển và sàng lọc | Cần xác minh bản gốc trước khi dùng | [Link 1](https://moh.gov.vn/) • [Link 2](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1675-QD-BYT-2026-huong-dan-kham-suc-khoe-dinh-ky-cho-tre-em-duoi-06-tuoi-710150.aspx?tab=7) |
| 7 | **Lịch tiêm chủng** | Thông tư 13/2026/TT-BYT *(cần xác minh bản gốc)* | Bộ Y tế | Khung pháp lý về hoạt động tiêm chủng; đối chiếu điều khoản chuyển tiếp so với Thông tư 10/2024/TT-BYT | Cần xác minh *(MVP đang dùng khung TT 10/2024/TT-BYT)* | [Truy cập](https://moh.gov.vn/) |
| 8 | **Lịch tiêm chủng** | Quyết định 94/QĐ-PB *(cần xác minh bản gốc)* | Cục Phòng bệnh / Bộ Y tế | Hướng dẫn lịch tiêm và sử dụng vắc-xin; đối tượng, độ tuổi, lịch tiêm hoặc uống | Cần xác minh bản gốc | [Truy cập](https://yhdp.vn/van-ban-phap-ly) |
| 9 | **Lịch tiêm chủng** | Quyết định 1575/QĐ-BYT | Bộ Y tế | Hướng dẫn khám sàng lọc trước tiêm chủng đối với trẻ em | Tham khảo sàng lọc trước tiêm • Khả dụng: Trung bình | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1575-QD-BYT-2023-Huong-dan-kham-sang-loc-truoc-tiem-chung-tre-em-560859.aspx) |
| 10 | **Cảnh báo triệu chứng nguy hiểm** | IMCI – Hướng dẫn xử trí lồng ghép trẻ bệnh | WHO / Bộ Y tế | Phân loại dấu hiệu nguy hiểm toàn thân và các nhóm bệnh trẻ em | **Đã đối chiếu vào `red_flags.py` & `care_cards.yaml`** • Khả dụng: Trung bình–cao | [Truy cập](https://www.who.int/teams/maternal-newborn-child-adolescent-health-and-ageing/child-health/integrated-management-of-childhood-illness) |
| 11 | **Cảnh báo triệu chứng nguy hiểm** | Bệnh viện Nhi Trung ương | Việt Nam | Tài liệu tư vấn, dấu hiệu cần khám/cấp cứu, hướng dẫn chăm sóc trẻ | Tham khảo chuyên môn • Khả dụng: Trung bình | [Truy cập](https://benhviennhitrunguong.gov.vn/) |
| 12 | **Cảnh báo triệu chứng nguy hiểm** | Bộ test tình huống tiếng Việt do nhóm xây dựng | Nhóm dự án + bác sĩ nhi khoa | Câu mô tả triệu chứng tự nhiên của phụ huynh, nhiều cách diễn đạt, độ tuổi và mức độ khẩn cấp | **Đã có bản đầu 57 cases (`eval/datasets/golden_sample.jsonl`)** | Nội bộ repo (`eval/`) |
| 13 | **Thuốc/tương tác thuốc** | Quyết định 5948/QĐ-BYT | Bộ Y tế | Danh mục tương tác thuốc chống chỉ định trong thực hành lâm sàng | Roadmap mở rộng • Khả dụng: Trung bình | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-5948-QD-BYT-2021-Danh-muc-tuong-tac-chong-chi-dinh-trong-thuc-hanh-lam-sang-499272.aspx) |
| 14 | **Thuốc/tương tác thuốc** | Công cụ tra cứu tương tác thuốc | Trung tâm DI & ADR Quốc gia | Tra cứu tương tác thuốc chống chỉ định; kiểm tra điều khoản trước khi tích hợp | Tham khảo chính thống • Khả dụng: Trung bình | [Link 1](https://tuongtacthuoc.ehealth.gov.vn/) • [Link 2](https://canhgiacduoc.org.vn/GioiThieuChung/TrangTinHoatDong/5632/Cong-cu-tra-cuu-dien-tu-tuong-tac-thuoc-chong-chi-dinh.htm) |
| 15 | **Suy dinh dưỡng cấp tính** | Quyết định 2989/QĐ-BYT *(cần xác minh bản gốc)* | Bộ Y tế | Hướng dẫn cập nhật về chẩn đoán và điều trị suy dinh dưỡng cấp tính trẻ nhỏ 0–59 tháng tuổi | Cần xác minh bản gốc | [Truy cập](https://kcb.vn/tin-tuc/huong-dan-chan-doan-va-dieu-tri-suy-dinh-duong-cap-tinh-o-tre-em-tu-0-den-59-thang-tuoi.html?categoryId=101795265) |
| 16 | **Chuẩn hóa dữ liệu** | HL7 FHIR R4 | HL7 International | Chuẩn trao đổi dữ liệu y tế (`Patient`, `Observation`, `Immunization`, `Condition`, `Flag`, `Task`…) | Chuẩn kiến trúc mục tiêu • Khả dụng: Cao | [Truy cập](https://hl7.org/fhir/R4/) |
| 17 | **Chuẩn hóa dữ liệu** | VN Core FHIR Implementation Guide | Cộng đồng / Đơn vị phát triển IG | Profile và mapping tham chiếu cho bối cảnh Việt Nam | Tham khảo kỹ thuật • Khả dụng: Trung bình | [Truy cập](https://vietnam-core.fhir.org/) |
| 18 | **Nguồn chuyên gia Việt Nam** | Đại học Y Dược TP.HCM | Đơn vị đào tạo/nghiên cứu | Nguồn chuyên gia thẩm định, giáo trình và hướng dẫn bộ môn | Nguồn chuyên gia • Khả dụng: Thấp–trung bình | [Truy cập](https://ump.edu.vn/) |
| 19 | **Nguồn chuyên gia Việt Nam** | Đại học Y Hà Nội | Đơn vị đào tạo/nghiên cứu | Nguồn chuyên gia thẩm định, nghiên cứu và giáo trình | Nguồn chuyên gia • Khả dụng: Thấp–trung bình | [Truy cập](https://hmu.edu.vn/) |
| 20 | **Chăm sóc trẻ** | Hướng dẫn chăm sóc trẻ sơ sinh sau khi ra viện | Bệnh viện Nhi Trung ương | Chăm sóc trẻ sơ sinh sau khi ra viện | Tham khảo chuyên môn • Khả dụng: Trung bình | [Truy cập](https://benhviennhitrunguong.gov.vn/8913.html) |
| 21 | **Thuốc/tương tác thuốc** | DDInter 2.0 (Drug-Drug Interaction Database) | SCBDD | Cơ sở dữ liệu tương tác thuốc và chống chỉ định lâm sàng | Roadmap mở rộng • Khả dụng: Cao | [Truy cập](https://ddinter2.scbdd.com/) |
| 22 | **Cảnh báo triệu chứng nguy hiểm** | Quyết định 3312/QĐ-BYT | Bộ Y tế | Tài liệu chuyên môn Hướng dẫn chẩn đoán và điều trị một số bệnh thường gặp ở trẻ em | **Đã đối chiếu vào `data/care_cards.yaml`** • Khả dụng: Cao | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-3312-QD-BYT-tai-lieu-chuyen-mon-Huong-dan-chan-doan-dieu-tri-benh-thuong-gap-o-tre-em-290444.aspx) |
