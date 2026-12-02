# DANH MỤC NGUỒN TRA CỨU Y KHOA & CƠ SỞ KHOA HỌC (VMEC-14)
**Hệ thống PediSafe AI – Ứng dụng Trợ lý Sức khỏe Nhi khoa cho Phụ huynh**  
*Đối chiếu dữ liệu đã tích hợp vào MVP (`data/`) • Phác đồ Bộ Y tế • WHO • CDC/Immunize.org • DDInter • HL7 FHIR R4*

---

## 1. Giới thiệu & Trạng thái Dữ liệu hiện tại trong MVP

Trong lĩnh vực Nhi khoa, tính minh bạch về nguồn dữ liệu và trạng thái kiểm duyệt là yêu cầu bắt buộc. Mọi quy tắc tất định trong `src/pedisafe/` và kho dữ liệu trong `data/` đều tách biệt rõ giữa **phần đã tích hợp vào MVP** và **phần thuộc kiến trúc mở rộng (Roadmap sau MVP)** — tuyệt đối không tự bịa số liệu y khoa.

### Bảng tổng hợp các file dữ liệu đang chạy thực tế trong `data/`

| File dữ liệu trong Repo | Nội dung & Phạm vi | Nguồn gốc đối chiếu | Trạng thái thẩm định |
| :--- | :--- | :--- | :--- |
| `data/who_lms/wfa_boys.csv`<br>`data/who_lms/wfa_girls.csv` | Tham số LMS (`age_days,L,M,S`) **Cân nặng theo tuổi** từ `0` đến `1856` ngày (~0–5 tuổi). Sinh tự động bằng `scripts/import_who_lms.py` từ bảng Excel gốc trong `data/raw/who/` (copy nguyên văn, không nội suy). | **WHO Child Growth Standards (2006)** — Weight-for-age expanded tables | **Đã trích từ bảng gốc WHO** *(chưa có bảng chiều cao/vòng đầu)* |
| `data/vaccine_schedule_vn.json` | Lịch TCMR (bắt buộc, miễn phí) 21 mũi của 12 bệnh (VGB sơ sinh, BCG, 5-trong-1 ×3, OPV ×3, IPV ×2, Rota ×2, Phế cầu ×2 theo lộ trình, Sởi, VNNB ×3, Sởi–Rubella, nhắc DPT, nhắc Td) kèm `required`, `catch_up_before_age_days`, `rollout`; mục `required_pending_schedule` (HPV: bắt buộc nhưng chưa có lịch cụ thể) và `optional` (vắc xin tự nguyện/dịch vụ chỉ tham khảo, không có ngày đến hạn). | **Thông tư 52/2025/TT-BYT Điều 1** *(thay TT 10/2024/TT-BYT; bản gốc lưu ở `data/raw/moh/tt52_2025_tcmr.pdf`)*; danh mục 13 bệnh theo **TT 13/2026/TT-BYT Điều 3** (`data/raw/moh/tt13_2026_dieu3_4.txt`) | **`verified: false`** *(lần 2–3 chỉ có khoảng cách tối thiểu trong TT 52 → mốc 3–4 tháng chờ đối chiếu QĐ 94/QĐ-PB)* |
| `data/vaccine_kb.yaml` | Kho tri thức cấu trúc cho **Vaccine RAG (30 chunk)** phủ **P0** (8 nhóm TCMR bắt buộc: BCG, HepB, 5-trong-1/DPT/Td, Bại liệt OPV/IPV, Rota, Sởi/MR, Viêm não Nhật Bản, Phế cầu PCV), **P1** (6 nhóm vắc xin dịch vụ phổ biến: 6-trong-1, MMR, Thủy đậu, Cúm mùa, Não mô cầu, Viêm gan A) và kiến thức chung (sàng lọc trước tiêm, theo dõi/chăm sóc sau tiêm, tiêm bù, tổng quan TCMR, hỏi theo bệnh `which_vaccine_for_disease`, bắt buộc vs tự nguyện `mandatory_vs_optional`, nguy cơ nếu không tiêm `refusal_risks`). Không chứa liều thuốc. | **Tier 1A VN:** TT 52/2025/TT-BYT, TT 13/2026/TT-BYT, QĐ 94/QĐ-PB, QĐ 95/QĐ-PB, QĐ 1575/QĐ-BYT, TT 51/2017/TT-BYT, NIHE, DAV HDSD.<br>**Tier 1B Quốc tế:** WHO Reaction Rates Sheets, CDC/Immunize.org VIS tiếng Việt, WHO Position Papers & AEFI Manual, CDC Pink Book. | **`verified: false`** *(khung cấu trúc có nguồn từng mục — chờ bác sĩ/chuyên môn đối chiếu PDF gốc)* |
| `data/care_cards.yaml` | 5 thẻ chăm sóc tại nhà không chứa liều thuốc: `sot`, `ho`, `so_mui`, `tieu_chay`, `non` (gồm `steps`, `when_to_see_doctor`, `source`). | **WHO IMCI Chart Booklet (2014)** + **QĐ 3312/QĐ-BYT (07/08/2015)** | **`verified: false`** *(đã đối chiếu văn bản gốc; chờ người có chuyên môn y khoa duyệt)* |
| `data/symptom_flags.yaml` | Luật **cờ vàng (`warning`) / cờ đỏ (`emergency`) theo triệu chứng & thời lượng** (`src/pedisafe/symptom_flags.py`, `duration.py`), hiện gồm `fever_present` (sốt ở trẻ $\ge 3$ tháng) và `fever_prolonged` (sốt kéo dài $\ge 48$ giờ). Chỉ đưa ngưỡng có nguồn; không chứa liều thuốc. | **WHO IMCI Chart Booklet (2014)**, **QĐ 3312/QĐ-BYT (2015)**, **TT 13/2026/TT-BYT & QĐ 95/QĐ-PB** *(mục `fever_prolonged` đề xuất áp từ sốt sau tiêm sang sốt nói chung, chờ chuyên môn xác nhận)* | **`verified: false`** *(chờ chuyên môn xác nhận mức & bổ sung ngưỡng tiêu chảy/nôn/ho kéo dài)* |
| `data/contraindications.yaml` | Cảnh báo chống chỉ định theo tuổi (tất định, ví dụ mật ong cho trẻ `< 12` tháng tuổi do nguy cơ ngộ độc *C. botulinum*). | **CDC** (Infant Botulism Prevention) + **WHO** (Botulism Fact Sheet) | **`verified: false`** *(chờ chuyên môn đối chiếu bản gốc)* |
| `data/pedisafe.db` | Cơ sở dữ liệu SQLite cục bộ (gitignored), tự động seed 3 bé demo (**Bé An**, **Bé Bảo**, **Bé Chi**). | Số đo sinh giả lập từ đường chuẩn WHO theo $Z$ mục tiêu chỉ để demo | **Dữ liệu giả lập demo** |

---

## 2. Nguồn tra cứu Triệu chứng Cấp cứu & Cờ đỏ (Red-Flags)

### 2.1. Văn bản Chuyên môn Đối chiếu
* **WHO IMCI Chart Booklet (WHO AFRO, bản 2014):** *Integrated Management of Childhood Illness* — mục Dấu hiệu nguy hiểm toàn thân (*General Danger Signs*), Sốt ở trẻ nhỏ, *When to return immediately*, *Cough or cold*, *Plan A: Treat for Diarrhoea at Home*.
* **Quyết định số 3312/QĐ-BYT ngày 07/08/2015 (Bộ Y tế):** *Hướng dẫn Chẩn đoán và Điều trị một số bệnh thường gặp ở trẻ em*:
  - Mục **Viêm phổi** (tr. 262): ngưỡng thở nhanh theo nhóm tuổi (`< 2` tháng $\ge 60$ lần/phút; `2–12` tháng $\ge 50$ lần/phút; `1–5` tuổi $\ge 40$ lần/phút) và dấu hiệu viêm phổi nặng.
  - Mục **Tiêu chảy cấp** (tr. 316–324): phác đồ bù nước A, dấu hiệu mất nước, chỉ định nhập viện và tái khám.
  - Mục **Co giật do sốt** (tr. 455–458) và mục **Dị vật đường thở**.
* **Thông tư 51/2017/TT-BYT ngày 29/12/2017 (Bộ Y tế):** *Hướng dẫn phòng, chẩn đoán và xử trí phản vệ* — dấu hiệu nhận biết sớm phản vệ (da/niêm mạc, hô hấp, tiêu hóa, tuần hoàn) và phân độ I–IV. Chỉ dùng cho nhận diện cảnh báo khẩn cấp và hướng dẫn gọi 115, **tuyệt đối không đưa liều Adrenalin** cho phụ huynh.
* **Quyết định 95/QĐ-PB ngày 30/06/2026 (Cục Phòng bệnh — Bộ Y tế)**, **QĐ 1830/QĐ-BYT (2014)** và **WHO Observed Rate of Vaccine Reactions / WHO AEFI Manual:** Phân biệt phản ứng thông thường sau tiêm vs tai biến nặng cần cấp cứu ngay (phản vệ, trạng thái mềm nhũn tái nhợt HHE, khóc thét kéo dài $\ge 3$ giờ, nghi lồng ruột sau uống vắc xin Rota).
* **Các phác đồ bổ sung tham khảo cho giai đoạn mở rộng:** QĐ 153/QĐ-BYT & QĐ 2760/QĐ-BYT (Sốt xuất huyết Dengue).

### 2.2. 10 Nhóm Cờ đỏ Tất định đã cài đặt trong `src/pedisafe/red_flags.py`
Bộ lọc chạy **trước** bước chặn liều thuốc và **trước** Vaccine RAG, hoạt động không phân biệt dấu tiếng Việt và có xử lý phủ định trong cùng mệnh đề:

| Mã quy tắc (`code`) | Dấu hiệu nhận diện | Ghi chú đối chiếu chuyên môn |
| :--- | :--- | :--- |
| `fever_under_3m` | Trẻ **dưới 3 tháng tuổi** bị sốt ($\ge 38{,}0^\circ\text{C}$, hoặc nhắc có sốt dù chưa có số đo) | WHO IMCI gốc dùng ngưỡng **$< 2$ tháng**; code MVP **giữ nguyên ngưỡng thận trọng $< 3$ tháng** kể cả sau tiêm mũi 2 tháng tuổi để loại trừ nhiễm khuẩn nặng trùng hợp ngẫu nhiên. |
| `seizure` | Co giật, cơn giật, động kinh, trợn ngược, cứng người | Thẻ chăm sóc Sốt **đã chủ động loại bỏ** khuyến cáo cũ trong QĐ 3312 ("đặt vật mềm giữa hai hàm răng"), thay bằng khuyến cáo an toàn hiện hành: *không đưa bất cứ vật gì vào miệng trẻ*. |
| `lethargy` | Li bì, lơ mơ, mê man, hôn mê, bất tỉnh, khó đánh thức, mệt lả | Theo *General Danger Signs* — WHO IMCI. |
| `not_feeding` | Không bú/uống được, bỏ bú, bỏ uống | Theo *General Danger Signs* — WHO IMCI. |
| `breathing` | Khó thở, thở rút lõm lồng ngực, thở gấp, khò khè, thở rít, ngừng thở, tím tái | Theo WHO IMCI & QĐ 3312/QĐ-BYT (mục Viêm phổi, tr. 262). |
| `dehydration` | Mất nước nặng (thóp lõm, mắt trũng, khóc không có nước mắt, không tiểu 6–12 giờ) | Theo QĐ 3312/QĐ-BYT (mục Tiêu chảy cấp) & WHO IMCI. |
| `hemorrhagic_rash` | Ban xuất huyết, ban tím, chấm xuất huyết không mất khi ấn | Quy tắc an toàn bổ sung trong `red_flags.py`. |
| `anaphylaxis` | Dấu hiệu nghi phản vệ / HHE sau tiêm: phản vệ, phù mạch, mề đay/mày đay, phát ban lan nhanh toàn thân, sưng mặt/môi/mi mắt/lưỡi/họng, khàn tiếng đột ngột, mềm nhũn/tái nhợt/nổi vân tím | Bổ sung đặc thù sau tiêm theo **TT 51/2017/TT-BYT**, **QĐ 95/QĐ-PB** & **WHO AEFI**. Không kích hoạt nhầm trên câu hỏi lý thuyết thuần túy về khái niệm phản vệ. |
| `persistent_crying_3h` | Khóc thét hoặc quấy khóc liên tục không dỗ được **$\ge 3$ giờ** sau tiêm | Bổ sung đặc thù sau tiêm theo **WHO Observed Rate of Vaccine Reactions (DTP)**, **QĐ 95/QĐ-PB** & **CDC VIS**. |
| `intussusception_rota` | Dấu hiệu nghi **lồng ruột** (đặc biệt sau uống vắc xin Rota): khóc thét từng cơn kèm co chân lên bụng, đau bụng từng cơn dữ dội, nôn nhiều/nôn dịch xanh vàng, đi ngoài phân nhầy máu | Bổ sung đặc thù sau uống vắc xin Rota theo **WHO Reaction Rates (Rotavirus)**, **CDC VIS (Rotavirus)** & **QĐ 1575/QĐ-BYT**. Không kích hoạt nhầm trên câu hỏi tìm hiểu nguy cơ thuần túy. |

> [!NOTE]
> Đối với hai chủ đề **`so_mui` (Sổ mũi / nghẹt mũi)** và **`non` (Nôn / ói)**, cả WHO IMCI lẫn QĐ 3312 đều không có mục riêng nên thẻ hiện tại ngắn gọn, bám sát các mục liên quan và cần chuyên gia nhi khoa bổ sung nếu mở rộng. Toàn bộ thẻ trong `data/care_cards.yaml` và kho tri thức `data/vaccine_kb.yaml` đã **lược bỏ mọi liều thuốc cụ thể** để tuân thủ tuyệt đối nguyên tắc không đưa liều.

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

## 4. Nguồn tra cứu Tiêm chủng & Vaccine RAG (`data/vaccine_kb.yaml`)

> **Báo cáo nghiên cứu nguồn chi tiết:** [`docs/vaccine_rag_sources_research.md`](vaccine_rag_sources_research.md)

### 4.1. Phân tầng Nguồn Tiêm chủng (Source Hierarchy)
1. **Tier 1A — Pháp lý & Chuyên môn Bộ Y tế Việt Nam (Ground Truth cho lịch, quy trình, sàng lọc và an toàn tại VN):**
   - **Thông tư 52/2025/TT-BYT** *(ban hành 31/12/2025, hiệu lực 15/02/2026; thay thế TT 10/2024/TT-BYT)*: Danh mục, độ tuổi và lịch tiêm của 12 bệnh truyền nhiễm bắt buộc trong Chương trình Tiêm chủng Mở rộng (TCMR) — Điều 1; phế cầu theo lộ trình NQ 104/NQ-CP — Điều 3. *Lưu ý: bản PDF lưu trong repo ghi "Số: /2025/TT-BYT" và ngày hiệu lực để trống nên ngày hiệu lực ở đây cần đối chiếu bản ban hành chính thức.*
   - **Thông tư 13/2026/TT-BYT** *(ban hành 16/05/2026, hiệu lực 01/07/2026; thay thế TT 34/2018/TT-BYT)*: Chuẩn hóa toàn diện hoạt động tiêm chủng theo Luật Phòng bệnh mới, quy định theo dõi tối thiểu 30 phút tại điểm tiêm và tiếp tục theo dõi tại nhà sau tiêm.
   - **Quyết định 94/QĐ-PB** *(Cục Phòng bệnh, ban hành 30/06/2026, hiệu lực 01/07/2026)*: Hướng dẫn chi tiết lịch tiêm chủng và cách dùng vắc xin trong TCMR và chống dịch (sơ sinh, 2–3–4 tháng, 5–9 tháng, 12 tháng, 18 tháng, 7 tuổi, lộ trình Phế cầu).
   - **Quyết định 95/QĐ-PB** *(Cục Phòng bệnh, 30/06/2026)* & **QĐ 1830/QĐ-BYT** *(26/05/2014)*: Bảo đảm an toàn tiêm chủng, phân loại phản ứng thông thường vs tai biến nặng sau tiêm (AEFI).
   - **Quyết định 1575/QĐ-BYT** *(27/03/2023; thay thế QĐ 2470/2019)*: Hướng dẫn khám sàng lọc trước tiêm chủng đối với trẻ em (`< 1` tháng và `≥ 1` tháng) — chống chỉ định, tạm hoãn và chuyển khám bệnh viện.
   - **Thông tư 51/2017/TT-BYT** *(29/12/2017)*: Hướng dẫn phòng, chẩn đoán và xử trí phản vệ (chỉ lấy dấu hiệu nhận biết sớm và cảnh báo gọi 115).
   - **NIHE / TCMR Quốc gia** (`tiemchungmorong.vn`, `nihe.org.vn`) & **HDSD vắc xin phê duyệt trên cổng DAV** (`dichvucong.dav.gov.vn/congbothuoc/index`).
2. **Tier 1B — Nguồn Chuẩn Khoa học Quốc tế:**
   - **WHO Information Sheets on Observed Rate of Vaccine Reactions:** Tỷ lệ và mốc khởi phát phản ứng theo từng vắc xin (BCG 2–12 tuần, DTP 24–48 giờ, Sởi/MMR muộn ngày 7–12, Rota nguy cơ lồng ruột, HepB, Hib, Polio, JE, PCV, Varicella, Influenza).
   - **CDC Vaccine Information Statements (VIS) — Bản dịch Tiếng Việt trên Immunize.org** (`immunize.org/vis`, `cdc.gov/vaccines/hcp/vis`): Giải thích chuẩn cho phụ huynh về lợi ích khi tiêm, biến chứng bệnh nếu không tiêm, ai không nên tiêm/nên chờ, tác dụng phụ nhẹ vs hiếm gặp và khi nào cần cấp cứu.
   - **WHO Vaccine Position Papers & Summary Tables (1–4)**, **WHO Global Manual on Surveillance of AEFI**, **CDC Pink Book / ACIP Best Practice Guidelines** (nguyên tắc không tiêm lại từ đầu khi trễ lịch, tiêm đồng thời nhiều mũi) và **WHO/UNICEF Hỏi–Đáp vắc xin tiếng Việt**.
3. **Tier 2 — Nguồn Bổ trợ Diễn đạt & Nguyên tắc Loại trừ:**
   - Tài liệu có chuyên khoa rõ ràng từ **BV Nhi Trung ương**, **BV Nhi Đồng 1**, **BV Nhi Đồng Thành phố**, **HCDC** và các cổng **WHO Vaccine Safety Net** (NHS UK, NCIRS Australia, AAP HealthyChildren.org) — luôn đối chiếu lại Tier 1 và lọc sạch liều thuốc.
   - **Không dùng làm Ground Truth:** Chuỗi phòng tiêm thương mại (VNVC, Long Châu...), báo mạng tổng hợp, blog mẹ & bé, diễn đàn.

### 4.2. Sổ Tiêm chủng MVP vs Kho Tri thức Vaccine RAG
* **Sổ tiêm chủng tất định (`data/vaccine_schedule_vn.json`, `src/pedisafe/vaccines.py`):** Lịch 21 mũi của 12 bệnh TCMR theo TT 52/2025/TT-BYT Điều 1 (`program: tcmr`, `required: true`; `verified: false`, chờ đối chiếu QĐ 94/QĐ-PB cho mốc 3–4 tháng). HPV (TT 13/2026 Điều 3 khoản 13) nằm ở `required_pending_schedule` vì chưa có độ tuổi/lịch; vắc xin tự nguyện nằm ở `optional` (không có ngày đến hạn, không tính quá hạn, không vào thông báo). Nhắc `due_soon` khi còn $\le 7$ ngày và `overdue` khi quá hạn.
* **Kho tri thức Vaccine RAG (`data/vaccine_kb.yaml`, `src/pedisafe/vaccine_rag.py`):**
  - Phủ **Nhóm P0 (8 nhóm TCMR bắt buộc):** BCG, Viêm gan B (HepB), 5-trong-1 (DPT-VGB-Hib + nhắc DPT/Td), Bại liệt (OPV & IPV), Rota, Sởi đơn & Sởi–Rubella (MR), Viêm não Nhật Bản (JEV), Phế cầu (PCV).
  - Phủ **Nhóm P1 (6 nhóm vắc xin dịch vụ phổ biến):** 6-trong-1 (DTaP-IPV-Hib-HepB — kèm so sánh 5-trong-1 vs 6-trong-1), Sởi–Quai bị–Rubella (MMR), Thủy đậu (Varicella), Cúm mùa (Influenza), Não mô cầu (BC/ACWY/B), Viêm gan A (HepA).
  - Phủ **kiến thức chung:** Khám sàng lọc trước tiêm (QĐ 1575), theo dõi & chăm sóc sau tiêm tại nhà (TT 13/2026, QĐ 95/QĐ-PB, TT 51/2017, NIHE), trễ lịch/tiêm bù (QĐ 94/QĐ-PB, WHO/CDC), tổng quan lợi ích & lịch TCMR, và 3 chunk hỏi đáp trực tiếp mới (`which_vaccine_for_disease` tra theo bệnh, `mandatory_vs_optional` bắt buộc/miễn phí vs dịch vụ, `refusal_risks` nguy cơ nếu không tiêm — tổng **30 chunk**).
  - Mọi chunk đều mang `verified: false`, metadata chuẩn (`chunk_id`, `vaccine_id`, `program`, `topic`, `onset_window`, `source_tier`, `source_doc`, `source_url`, `effective_date`), đi kèm mục dấu hiệu bất thường cần khám/115 và **tuyệt đối không chứa liều thuốc**.
* **Tách Intent Tiêm chủng (`src/pedisafe/intents.py` & `src/agents/graph.py`):**
  - `vaccine_status` → trả lời tất định từ hồ sơ DB của bé (`status.py`).
  - `vaccine_info` → định tuyến qua node `vaccine_rag` → `answer` → `output_guard` (hoạt động cả khi có LLM và ở chế độ offline/mock-first).

---

## 5. Nguồn tra cứu An toàn Dược & Chặn Liều thuốc

### 5.1. Nguyên tắc Chặn Liều trong MVP (`src/pedisafe/dosage_guard.py`)
PediSafe AI **không đưa bất kỳ liều lượng thuốc nào** ở cả hai lớp:
1. **Lớp đầu vào (`is_dosage_question`):** Nhận diện ý định hỏi liều (`liều`, `bao nhiêu ml/mg/viên/gói/giọt/ống/thìa/muỗng`, `mg/kg`, `cách nhau mấy tiếng`, `gấp đôi`, tiếng Anh `dose/dosage/how many mg`, hoặc tên thuốc hạ sốt/kháng sinh phổ biến như Paracetamol, Hapacol, Efferalgan, Panadol, Tylenol, Ibuprofen, Amoxicillin, Augmentin đi kèm ý hỏi cách uống/lượng).
2. **Lớp đầu ra (`scrub_output` trong `output_guard`):** Quét regex toàn bộ văn bản trả về để thay thế mọi cụm số + đơn vị liều bằng `[không đưa liều — hỏi bác sĩ/dược sĩ]`.

### 5.2. Tài liệu Tham khảo An toàn Dược & Chống chỉ định (Roadmap mở rộng)
* **Quyết định 5948/QĐ-BYT (2021):** Danh mục tương tác thuốc chống chỉ định trong thực hành lâm sàng (Bộ Y tế).
* **Trung tâm DI & ADR Quốc gia (`tuongtacthuoc.ehealth.gov.vn`):** Công cụ tra cứu tương tác thuốc chính thống tại Việt Nam.
* **Dược thư Quốc gia Việt Nam (tái bản lần III)**, **DDInter 2.0**, **DrugBank Online** và khuyến cáo **AAP / WHO / CDC** làm cơ sở cho module kiểm tra chống chỉ định nhi khoa (`data/contraindications.yaml` đã tích hợp cảnh báo mật ong cho trẻ $< 12$ tháng; lộ trình mở rộng Aspirin/Reye, thận trọng Ibuprofen khi nghi Sốt xuất huyết Dengue/mất nước nặng, thuốc ho OTC đa thành phần cho trẻ $< 2$ tuổi).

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

1. **Nguyên tắc `verified`:** Mọi mục trong `data/vaccine_schedule_vn.json`, `data/vaccine_kb.yaml`, `data/care_cards.yaml` và `data/contraindications.yaml` đều mang trường `verified: false` cho đến khi người có chuyên môn y khoa rà soát trực tiếp với văn bản gốc mới được chuyển sang `true`.
2. **Kiểm thử tự động:** Các quy tắc an toàn (`red_flags`, `dosage_guard`, `growth`, `vaccines`, `vaccine_rag`, `intents`, `chat_graph`, `guardrails_gate03`) được kiểm tra bằng unit test trong `tests/test_pedisafe/` và bộ đánh giá `eval/datasets/golden_sample.jsonl`.
3. **Đồng bộ danh mục nguồn:** Khi bảng kiểm kê nguồn trên Google Sheets cập nhật, đối chiếu với [`docs/data_sources_catalog.csv`](data_sources_catalog.csv) (hoặc chạy `python scripts/sync_google_sheet.py` khi cần đồng bộ ngược từ Sheet).

---

## 8. Ma Trận Kiểm Kê & Thẩm Định Nguồn Dữ Liệu Lâm Sàng (Data Sources Catalog)
> **Bảng tính Google Sheets trực tuyến:** [PediSafe AI — Clinical Data Sources Matrix](https://docs.google.com/spreadsheets/d/1gTcVr8zutNtUdpBeTMOS-gp9FDZ9PT2nHB1Bu3l8do8/edit?gid=0#gid=0)  
> **Bản lưu trữ nội bộ (Offline Snapshot):** [`docs/data_sources_catalog.csv`](data_sources_catalog.csv)  
> **Báo cáo nghiên cứu nguồn Vaccine RAG:** [`docs/vaccine_rag_sources_research.md`](vaccine_rag_sources_research.md)  
> *Lưu ý: Các nguồn tiêm chủng mới (TT 52/2025/TT-BYT, TT 13/2026/TT-BYT, QĐ 94/QĐ-PB, QĐ 95/QĐ-PB, QĐ 1575/QĐ-BYT, TT 51/2017/TT-BYT, WHO Reaction Rates, CDC/Immunize.org VIS tiếng Việt) đã được lập khung vào `data/vaccine_kb.yaml` và `src/pedisafe/red_flags.py` với trạng thái `verified: false` để chờ bác sĩ/pháp chế đối chiếu bản ký PDF gốc.*

| STT | Phân hệ / Chức năng | Tên nguồn / Văn bản quy phạm | Cơ quan ban hành | Nội dung dữ liệu khai thác | Trạng thái trong MVP / Khả dụng | URL / Nguồn tham chiếu |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | **Theo dõi tăng trưởng** | WHO Child Growth Standards 2006 | WHO | Chuẩn tăng trưởng 0–60 tháng (cân nặng/tuổi, chiều cao/tuổi, BMI/tuổi, vòng đầu) | **Đã tích hợp WFA (`data/who_lms/`)** • Khả dụng: Cao | [Truy cập](https://www.who.int/tools/child-growth-standards/standards) |
| 2 | **Theo dõi tăng trưởng** | WHO Growth Reference 2007 | WHO | Tham chiếu tăng trưởng 5–19 tuổi: chiều cao/tuổi, BMI/tuổi; cân nặng/tuổi đến 10 tuổi | Roadmap mở rộng • Khả dụng: Cao | [Truy cập](https://www.who.int/tools/growth-reference-data-for-5to19-years/indicators) |
| 3 | **Theo dõi tăng trưởng** | Viện Dinh dưỡng Quốc gia | Việt Nam | Tài liệu hướng dẫn dinh dưỡng, đánh giá tăng trưởng và suy dinh dưỡng (kết luận thể trạng từ chỉ số z-score tra theo WHO) | Nguồn đối chiếu VN • Khả dụng: Trung bình | [Truy cập](https://viendinhduong.vn/vi/article/tin-tuc/cach-danh-gia-tinh-trang-dinh-duong-bang-nhan-trac-tai-cong-dong-68ab03e5c63007e10f05ca85) |
| 4 | **Suy dinh dưỡng cấp tính** | Quyết định 4487/QĐ-BYT | Bộ Y tế | Hướng dẫn chẩn đoán và điều trị bệnh suy dinh dưỡng cấp tính ở trẻ em từ 0 đến 72 tháng tuổi | Nguồn pháp lý/chuyên môn • Khả dụng: Trung bình | [Truy cập](https://luatvietnam.vn/y-te/quyet-dinh-4487-qd-byt-bo-y-te-107582-d1.html) |
| 5 | **Chăm sóc trẻ** | Nuôi dưỡng trẻ nhỏ (Tài liệu giảng viên cho Cán bộ Y tế tuyến cơ sở) | Bộ Y tế / Alive & Thrive | Phụ lục 1: Chỉ số và khái niệm nuôi dưỡng trẻ nhỏ; Phụ lục 2: Gợi ý thực đơn ăn bổ sung cho trẻ 6–23 tháng tuổi | Tham khảo dinh dưỡng • Khả dụng: Trung bình | [Truy cập](https://www.aliveandthrive.org/sites/default/files/attachments/IYCF-Training-Manual_Vn.pdf) |
| 6 | **Mốc phát triển, khám định kỳ** | Quyết định 1675/QĐ-BYT *(cần xác minh bản gốc)* | Bộ Y tế | Hướng dẫn khám sức khỏe định kỳ hằng năm trẻ dưới 6 tuổi; đánh giá dinh dưỡng, phát triển và sàng lọc | Cần xác minh bản gốc trước khi dùng | [Link 1](https://moh.gov.vn/) • [Link 2](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1675-QD-BYT-2026-huong-dan-kham-suc-khoe-dinh-ky-cho-tre-em-duoi-06-tuoi-710150.aspx?tab=7) |
| 7 | **Lịch tiêm chủng / Vaccine RAG** | Thông tư 52/2025/TT-BYT *(hiệu lực 15/02/2026; thay thế TT 10/2024/TT-BYT)* | Bộ Y tế | Danh mục và lịch tiêm 12 bệnh TCMR bắt buộc (phế cầu theo lộ trình); TT 13/2026 Điều 3 nâng danh mục lên 13 bệnh (thêm HPV, chưa có lịch) | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Chờ đối chiếu bản ký gốc | [moh.gov.vn](https://moh.gov.vn/) • [tiemchungmorong.vn](https://tiemchungmorong.vn/) |
| 8 | **Lịch tiêm chủng / Vaccine RAG** | Thông tư 13/2026/TT-BYT *(hiệu lực 01/07/2026; thay thế TT 34/2018/TT-BYT)* | Bộ Y tế | Khung pháp lý toàn diện về hoạt động tiêm chủng, theo dõi 30 phút tại điểm tiêm và theo dõi tại nhà sau tiêm | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Chờ đối chiếu bản ký gốc | [moh.gov.vn](https://moh.gov.vn/) • [tiemchungmorong.vn](https://tiemchungmorong.vn/) |
| 9 | **Lịch tiêm chủng / Vaccine RAG** | Quyết định 94/QĐ-PB *(30/06/2026; hiệu lực 01/07/2026)* | Cục Phòng bệnh / Bộ Y tế | Hướng dẫn chi tiết lịch tiêm chủng và cách dùng vắc xin trong TCMR & chống dịch (gồm lộ trình Phế cầu) | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Chờ đối chiếu bản ký gốc | [vadp.gov.vn](https://vadp.gov.vn/) • [yhdp.vn](https://yhdp.vn/van-ban-phap-ly) |
| 10 | **An toàn tiêm chủng / Vaccine RAG** | Quyết định 95/QĐ-PB *(30/06/2026)* & Quyết định 1830/QĐ-BYT *(2014)* | Cục Phòng bệnh / Bộ Y tế | Hướng dẫn tổ chức tiêm, bảo đảm an toàn tiêm chủng, giám sát và phân loại phản ứng thông thường vs tai biến nặng sau tiêm (AEFI) | **Đã lập khung `data/vaccine_kb.yaml` & `red_flags.py` (`verified: false`)** | [vadp.gov.vn](https://vadp.gov.vn/) • [tiemchungmorong.vn](https://tiemchungmorong.vn/) |
| 11 | **Sàng lọc trước tiêm / Vaccine RAG** | Quyết định 1575/QĐ-BYT *(27/03/2023; thay thế QĐ 2470/2019)* | Bộ Y tế | Hướng dẫn khám sàng lọc trước tiêm chủng trẻ em (`< 1` tháng và `≥ 1` tháng): đủ điều kiện, chống chỉ định, tạm hoãn | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Khả dụng: Cao | [moh.gov.vn](https://moh.gov.vn/) • [thuvienphapluat.vn](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1575-QD-BYT-2023-Huong-dan-kham-sang-loc-truoc-tiem-chung-tre-em-560859.aspx) |
| 12 | **Cờ đỏ sau tiêm / Phản vệ** | Thông tư 51/2017/TT-BYT *(29/12/2017)* | Bộ Y tế | Hướng dẫn phòng, chẩn đoán và xử trí phản vệ — dấu hiệu nhận biết sớm và phân độ I–IV *(không đưa liều thuốc)* | **Đã tích hợp `anaphylaxis` trong `red_flags.py` & `data/vaccine_kb.yaml` (`verified: false`)** | [moh.gov.vn](https://moh.gov.vn/) • [canhgiacduoc.org.vn](https://canhgiacduoc.org.vn/) |
| 13 | **Vaccine RAG — Tỷ lệ phản ứng** | WHO Information Sheets on Observed Rate of Vaccine Reactions | WHO (Pharmacovigilance / IVB) | Tỷ lệ và mốc khởi phát phản ứng nhẹ vs nặng theo từng vắc xin (BCG, DTP, HepB, Hib, Polio, Sởi/MMR, Rota, JE, PCV, Thủy đậu, Cúm) | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Khả dụng: Cao | [WHO Reaction Rates](https://www.who.int/teams/regulation-prequalification/regulation-and-safety/pharmacovigilance/health-professionals-info/reaction-rates-information-sheets) |
| 14 | **Vaccine RAG — Giáo dục phụ huynh** | CDC Vaccine Information Statements (VIS) — Bản dịch Tiếng Việt (Immunize.org) | CDC Hoa Kỳ & Immunize.org | Lợi ích tiêm chủng, biến chứng bệnh nếu không tiêm, chống chỉ định/tạm hoãn, tác dụng phụ thường gặp vs hiếm gặp, khi nào gọi cấp cứu | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Khả dụng: Cao | [immunize.org/vis](https://www.immunize.org/vis/) • [cdc.gov/vaccines/hcp/vis](https://www.cdc.gov/vaccines/hcp/vis) |
| 15 | **Vaccine RAG — Tiêm chủng VN** | Tài liệu Thực hành tiêm chủng an toàn & Hỏi–Đáp TCMR | NIHE / Chương trình TCMR Quốc gia | Theo dõi 24–48 giờ tại nhà, chăm sóc vết tiêm an toàn, phân biệt triệu chứng thường gặp vs cần đi khám ngay | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** | [tiemchungmorong.vn](https://tiemchungmorong.vn/) • [nihe.org.vn](https://nihe.org.vn/) |
| 16 | **Vaccine RAG — HDSD biệt dược** | Tờ Hướng dẫn sử dụng (HDSD / SmPC) vắc xin lưu hành tại VN | Cục Quản lý Dược (DAV — Bộ Y tế) | Thông tin biệt dược P0 & P1 (5-trong-1, 6-trong-1, Rota, Phế cầu, MMR, JEV, Thủy đậu, Cúm, Não mô cầu, Viêm gan A) | **Tham chiếu cho P0/P1 (`verified: false`)** • Khả dụng: Cao | [dichvucong.dav.gov.vn](https://dichvucong.dav.gov.vn/congbothuoc/index) • [drugbank.vn](https://drugbank.vn/) |
| 17 | **Vaccine RAG — Bằng chứng quốc tế** | WHO Vaccine Position Papers & Summary Tables (1–4) + WHO AEFI Manual | WHO (SAGE / Pharmacovigilance) | Hiệu lực bảo vệ, biến chứng bệnh nếu không tiêm, nguyên tắc tiêm bù (Summary Table 3), 5 nhóm nguyên nhân AEFI | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Khả dụng: Cao | [WHO Position Papers](https://www.who.int/teams/immunization-vaccines-and-biologicals/policies/position-papers) • [WHO AEFI Manual](https://iris.who.int/handle/10665/206144) |
| 18 | **Vaccine RAG — Thực hành lâm sàng** | CDC Pink Book & ACIP General Best Practice Guidelines | CDC Hoa Kỳ | Chiều sâu biến chứng bệnh, khoảng cách tối thiểu, nguyên tắc không tiêm lại từ đầu khi trễ lịch, tiêm đồng thời nhiều mũi | **Đã lập khung `data/vaccine_kb.yaml` (`verified: false`)** • Khả dụng: Cao | [cdc.gov/pinkbook](https://www.cdc.gov/pinkbook) • [cdc.gov/vaccines/hcp/acip-recs](https://www.cdc.gov/vaccines/hcp/acip-recs) |
| 19 | **Vaccine RAG — Truyền thông phụ huynh** | WHO & UNICEF Hỏi–Đáp vắc xin (VI) + BV Nhi TW / Nhi Đồng 1 / HCDC & WHO Vaccine Safety Net | WHO VN / UNICEF VN / BV Nhi / VSN | Ngôn ngữ dễ hiểu cho phụ huynh, chăm sóc sau tiêm tại nhà, cảnh báo không đắp lá/chanh/khoai tây lên vết tiêm | **Tham chiếu bổ trợ (`verified: false`)** • Cấm nguồn thương mại | [who.int/vietnam](https://www.who.int/vietnam) • [unicef.org/vietnam](https://www.unicef.org/vietnam) • [vaccinesafetynet.org](https://www.vaccinesafetynet.org/) |
| 20 | **Cảnh báo triệu chứng nguy hiểm** | IMCI – Hướng dẫn xử trí lồng ghép trẻ bệnh | WHO / Bộ Y tế | Phân loại dấu hiệu nguy hiểm toàn thân và các nhóm bệnh trẻ em | **Đã đối chiếu vào `red_flags.py` & `care_cards.yaml`** • Khả dụng: Trung bình–cao | [Truy cập](https://www.who.int/teams/maternal-newborn-child-adolescent-health-and-ageing/child-health/integrated-management-of-childhood-illness) |
| 21 | **Cảnh báo triệu chứng nguy hiểm** | Bệnh viện Nhi Trung ương | Việt Nam | Tài liệu tư vấn, dấu hiệu cần khám/cấp cứu, hướng dẫn chăm sóc trẻ | Tham khảo chuyên môn • Khả dụng: Trung bình | [Truy cập](https://benhviennhitrunguong.gov.vn/) |
| 22 | **Cảnh báo triệu chứng nguy hiểm** | Bộ test tình huống tiếng Việt do nhóm xây dựng | Nhóm dự án + bác sĩ nhi khoa | Câu mô tả triệu chứng tự nhiên của phụ huynh, nhiều cách diễn đạt, độ tuổi và mức độ khẩn cấp | **Đã có bản đầu 57 cases (`eval/datasets/golden_sample.jsonl`)** | Nội bộ repo (`eval/`) |
| 23 | **Thuốc/tương tác thuốc** | Quyết định 5948/QĐ-BYT | Bộ Y tế | Danh mục tương tác thuốc chống chỉ định trong thực hành lâm sàng | Roadmap mở rộng • Khả dụng: Trung bình | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-5948-QD-BYT-2021-Danh-muc-tuong-tac-chong-chi-dinh-trong-thuc-hanh-lam-sang-499272.aspx) |
| 24 | **Thuốc/tương tác thuốc** | Công cụ tra cứu tương tác thuốc | Trung tâm DI & ADR Quốc gia | Tra cứu tương tác thuốc chống chỉ định; kiểm tra điều khoản trước khi tích hợp | Tham khảo chính thống • Khả dụng: Trung bình | [Link 1](https://tuongtacthuoc.ehealth.gov.vn/) • [Link 2](https://canhgiacduoc.org.vn/GioiThieuChung/TrangTinHoatDong/5632/Cong-cu-tra-cuu-dien-tu-tuong-tac-thuoc-chong-chi-dinh.htm) |
| 25 | **Suy dinh dưỡng cấp tính** | Quyết định 2989/QĐ-BYT *(cần xác minh bản gốc)* | Bộ Y tế | Hướng dẫn cập nhật về chẩn đoán và điều trị suy dinh dưỡng cấp tính trẻ nhỏ 0–59 tháng tuổi | Cần xác minh bản gốc | [Truy cập](https://kcb.vn/tin-tuc/huong-dan-chan-doan-va-dieu-tri-suy-dinh-duong-cap-tinh-o-tre-em-tu-0-den-59-thang-tuoi.html?categoryId=101795265) |
| 26 | **Chuẩn hóa dữ liệu** | HL7 FHIR R4 | HL7 International | Chuẩn trao đổi dữ liệu y tế (`Patient`, `Observation`, `Immunization`, `Condition`, `Flag`, `Task`…) | Chuẩn kiến trúc mục tiêu • Khả dụng: Cao | [Truy cập](https://hl7.org/fhir/R4/) |
| 27 | **Chuẩn hóa dữ liệu** | VN Core FHIR Implementation Guide | Cộng đồng / Đơn vị phát triển IG | Profile và mapping tham chiếu cho bối cảnh Việt Nam | Tham khảo kỹ thuật • Khả dụng: Trung bình | [Truy cập](https://vietnam-core.fhir.org/) |
| 28 | **Nguồn chuyên gia Việt Nam** | Đại học Y Dược TP.HCM | Đơn vị đào tạo/nghiên cứu | Nguồn chuyên gia thẩm định, giáo trình và hướng dẫn bộ môn | Nguồn chuyên gia • Khả dụng: Thấp–trung bình | [Truy cập](https://ump.edu.vn/) |
| 29 | **Nguồn chuyên gia Việt Nam** | Đại học Y Hà Nội | Đơn vị đào tạo/nghiên cứu | Nguồn chuyên gia thẩm định, nghiên cứu và giáo trình | Nguồn chuyên gia • Khả dụng: Thấp–trung bình | [Truy cập](https://hmu.edu.vn/) |
| 30 | **Chăm sóc trẻ** | Hướng dẫn chăm sóc trẻ sơ sinh sau khi ra viện | Bệnh viện Nhi Trung ương | Chăm sóc trẻ sơ sinh sau khi ra viện | Tham khảo chuyên môn • Khả dụng: Trung bình | [Truy cập](https://benhviennhitrunguong.gov.vn/8913.html) |
| 31 | **Thuốc/tương tác thuốc** | DDInter 2.0 (Drug-Drug Interaction Database) | SCBDD | Cơ sở dữ liệu tương tác thuốc và chống chỉ định lâm sàng | Roadmap mở rộng • Khả dụng: Cao | [Truy cập](https://ddinter2.scbdd.com/) |
| 32 | **Cảnh báo triệu chứng nguy hiểm** | Quyết định 3312/QĐ-BYT | Bộ Y tế | Tài liệu chuyên môn Hướng dẫn chẩn đoán và điều trị một số bệnh thường gặp ở trẻ em | **Đã đối chiếu vào `data/care_cards.yaml`** • Khả dụng: Cao | [Truy cập](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-3312-QD-BYT-tai-lieu-chuyen-mon-Huong-dan-chan-doan-dieu-tri-benh-thuong-gap-o-tre-em-290444.aspx) |
