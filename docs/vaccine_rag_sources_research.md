# Nghiên cứu Nguồn Dữ liệu Chuẩn (Source of Truth) cho Vaccine RAG — PediSafe AI

> **Mục tiêu:** Tổng hợp, phân tầng và thẩm định các nguồn tài liệu y khoa chính thống làm nền tảng xây dựng kho **Grounded RAG** cho nhánh chatbot tư vấn thông tin mũi tiêm (lợi ích khi tiêm, nguy cơ nếu không tiêm, tác dụng phụ theo từng mũi, phân biệt triệu chứng bình thường vs bất thường sau tiêm, sàng lọc trước tiêm và chăm sóc tại nhà).  
> **Đối chiếu codebase hiện tại:** [`data/vaccine_schedule_vn.json`](../data/vaccine_schedule_vn.json), [`docs/MEDICAL_SOURCES.md`](MEDICAL_SOURCES.md), [`docs/data_sources_catalog.csv`](data_sources_catalog.csv), [`src/agents/graph.py`](../src/agents/graph.py), [`src/pedisafe/intents.py`](../src/pedisafe/intents.py), [`src/pedisafe/red_flags.py`](../src/pedisafe/red_flags.py).

---

## 1. Phân tầng Độ tin cậy Nguồn (Source Hierarchy)

Để đảm bảo nguyên tắc **"không tự bịa số liệu y khoa"** và **"code/nguồn chính thống thắng"** của PediSafe AI, kho RAG tiêm chủng nên tuân theo 3 tầng nguồn rõ ràng:

| Tầng | Phạm vi & Vai trò | Nguyên tắc sử dụng trong RAG |
| :--- | :--- | :--- |
| **Tier 1A — Việt Nam (Pháp lý & Chuyên môn BYT)** | Lịch tiêm TCMR, khám sàng lọc trước tiêm, quy trình theo dõi 30p/24–48h, dấu hiệu tai biến nặng & phản vệ, HDSD vắc xin lưu hành tại VN. | **Nguồn chuẩn bắt buộc (Ground Truth)** cho mọi câu hỏi về lịch, quy định, sàng lọc, theo dõi sau tiêm tại Việt Nam. |
| **Tier 1B — Quốc tế (WHO, CDC, Immunize.org)** | Hiệu quả vắc xin, nguy cơ/biến chứng bệnh nếu không tiêm, **tỷ lệ phản ứng theo từng mũi**, mốc thời gian khởi phát (24–48h vs 7–12 ngày), quy tắc tiêm bù. | **Nguồn chuẩn khoa học** bổ sung chi tiết định lượng và giải thích cơ chế/tác dụng phụ mà văn bản pháp quy VN không ghi chi tiết từng vắc xin. |
| **Tier 2 — Bệnh viện Nhi tuyến cuối VN & Nguồn VSN (WHO Vaccine Safety Net)** | Ngôn ngữ tư vấn đời thường cho phụ huynh, hướng dẫn chăm sóc thực tế tại nhà, đính chính sai lầm phổ biến (đắp lá, chanh lên vết tiêm...). | **Nguồn bổ trợ diễn đạt** — chỉ trích đoạn có tác giả/chuyên khoa rõ ràng và **phải đối chiếu lại với Tier 1 + lọc bỏ liều thuốc** trước khi gắn `verified: true`. |
| **KHÔNG DÙNG làm Ground Truth** | Chuỗi phòng tiêm thương mại (VNVC, Long Châu...), báo mạng tổng hợp, blog mẹ & bé, diễn đàn. | **Cấm ingest vào RAG.** Chỉ được dùng để thu thập danh sách câu hỏi thực tế của phụ huynh cho bộ test `eval/`. |

---

## 2. Danh mục Nguồn Source of Truth Chi tiết

### 2.1. Tier 1A — Nguồn Chính thống tại Việt Nam (Bộ Y tế, Cục Phòng bệnh, NIHE, DAV)

> [!IMPORTANT]
> **Cập nhật quan trọng về hiệu lực văn bản Việt Nam (2025–2026):**  
> Trong [`docs/data_sources_catalog.csv`](data_sources_catalog.csv), dự án trước đây dùng khung **Thông tư 10/2024/TT-BYT** (nay `data/vaccine_schedule_vn.json` đã chuyển sang TT 52/2025) và đánh dấu *"Cần xác minh"* cho **Thông tư 13/2026/TT-BYT** và **Quyết định 94/QĐ-PB**. Qua rà soát:
> - **Thông tư 10/2024/TT-BYT** đã được thay thế bởi **Thông tư 52/2025/TT-BYT** (ban hành 31/12/2025, hiệu lực **15/02/2026**, bổ sung **bệnh do phế cầu** theo lộ trình vào danh mục TCMR).
> - **Thông tư 13/2026/TT-BYT** (ban hành 16/05/2026, hiệu lực **01/07/2026**) chính thức **thay thế và bãi bỏ Thông tư 34/2018/TT-BYT**, chuẩn hóa toàn diện hoạt động tiêm chủng theo Luật Phòng bệnh mới.
> - Kèm theo đó, **Cục Phòng bệnh** ban hành **QĐ 94/QĐ-PB** (lịch tiêm & cách dùng vắc xin) và **QĐ 95/QĐ-PB** (tổ chức tiêm, an toàn, giám sát tai biến nặng sau tiêm) ngày 30/06/2026, hiệu lực **01/07/2026**.  
> → Nhóm nên **tải trực tiếp bản ký gốc PDF** các văn bản 2026 này trên cổng `moh.gov.vn` / `vadp.gov.vn` / `tiemchungmorong.vn` để thay thế khung 2024 cũ và chuyển trạng thái xác minh.

| STT | Tên tài liệu / Văn bản | Cơ quan ban hành | Nội dung khai thác cho RAG | Định dạng & Nguồn truy cập |
| :---: | :--- | :--- | :--- | :--- |
| **VN-1** | **Thông tư 13/2026/TT-BYT** *(hiệu lực 01/07/2026, thay thế TT 34/2018/TT-BYT)* & **Thông tư 52/2025/TT-BYT** *(thay thế TT 10/2024/TT-BYT)* | Bộ Y tế | Danh mục 12 bệnh bắt buộc trong TCMR (bao gồm Rota, Phế cầu theo lộ trình), đối tượng, quy định theo dõi 30 phút tại điểm tiêm và theo dõi tại nhà sau tiêm. | PDF / Văn bản pháp quy — [moh.gov.vn](https://moh.gov.vn/), [tiemchungmorong.vn](https://tiemchungmorong.vn/) |
| **VN-2** | **Quyết định 94/QĐ-PB** *(30/06/2026, hiệu lực 01/07/2026)* | Cục Phòng bệnh (Bộ Y tế) | Hướng dẫn chi tiết **lịch tiêm chủng và cách dùng vắc xin** trong TCMR và tiêm chủng chống dịch (mốc sơ sinh, 2–3–4 tháng, 5–9 tháng, 12 tháng, 18 tháng, 7 tuổi, lộ trình Phế cầu). | PDF / Phụ lục bảng — [vadp.gov.vn](https://vadp.gov.vn/) |
| **VN-3** | **Quyết định 95/QĐ-PB** *(30/06/2026)* & **Quyết định 1830/QĐ-BYT** *(26/05/2014)* | Cục Phòng bệnh / Bộ Y tế | Hướng dẫn chuyên môn về **bảo đảm an toàn tiêm chủng, phân loại phản ứng thông thường vs tai biến nặng sau tiêm (AEFI)** và 5 nhóm nguyên nhân phản ứng sau tiêm. | PDF — [vadp.gov.vn](https://vadp.gov.vn/), [tiemchungmorong.vn](https://tiemchungmorong.vn/) |
| **VN-4** | **Quyết định 1575/QĐ-BYT** *(27/03/2023, thay thế QĐ 2470/2019)* | Bộ Y tế | **Hướng dẫn khám sàng lọc trước tiêm chủng đối với trẻ em** (trẻ `< 1` tháng và `≥ 1` tháng): tiêu chí đủ điều kiện tiêm, **chống chỉ định** (phản vệ độ III, tiền sử lồng ruột với Rota, suy giảm miễn dịch với OPV...), **tạm hoãn** (sốt `≥ 38°C`, bệnh cấp tính, mới dùng globulin miễn dịch 3 tháng, sơ sinh `< 2.000g` chuyển bệnh viện...). | PDF + Bảng kiểm — [moh.gov.vn](https://moh.gov.vn/), [thuvienphapluat.vn](https://thuvienphapluat.vn/van-ban/The-thao-Y-te/Quyet-dinh-1575-QD-BYT-2023-Huong-dan-kham-sang-loc-truoc-tiem-chung-tre-em-560859.aspx) |
| **VN-5** | **Thông tư 51/2017/TT-BYT** *(29/12/2017)* | Bộ Y tế | **Hướng dẫn phòng, chẩn đoán và xử trí phản vệ**: dấu hiệu nhận biết sớm phản vệ (da/niêm mạc, hô hấp, tiêu hóa, tim mạch, thần kinh) và phân độ I–IV. Nguồn chuẩn để mở rộng **cờ đỏ sau tiêm** *(chỉ lấy dấu hiệu cảnh báo & hướng dẫn gọi 115, KHÔNG đưa liều Adrenalin ra cho phụ huynh)*. | PDF — [moh.gov.vn](https://moh.gov.vn/), [canhgiacduoc.org.vn](https://canhgiacduoc.org.vn/) |
| **VN-6** | **Tài liệu "Thực hành tiêm chủng an toàn" & Hỏi–Đáp TCMR** | Viện Vệ sinh dịch tễ Trung ương (NIHE) / Chương trình TCMR Quốc gia | Chuẩn bị trước tiêm, cách theo dõi trẻ 24–48 giờ tại nhà, các triệu chứng thông thường (sốt nhẹ, sưng đỏ tại chỗ, quấy khóc) vs dấu hiệu cần đi viện ngay. | Web / PDF đào tạo — [tiemchungmorong.vn](https://tiemchungmorong.vn/), [nihe.org.vn](https://nihe.org.vn/) |
| **VN-7** | **Tờ Hướng dẫn sử dụng (HDSD / SmPC) vắc xin đã phê duyệt** | Cục Quản lý Dược (DAV — Bộ Y tế) | Thông tin đặc thù theo **từng biệt dược đang lưu hành tại VN** (5-trong-1 SII/ComBE Five, 6-trong-1 Infanrix Hexa/Hexaxim, Rotarix/Rotateq/Rotavin-M1, Synflorix/Prevenar 13, Priorix/MMR II, Jevax/Imojev, Varivax/Varilrix, BCG IVAC...): thành phần, chống chỉ định riêng, tác dụng không mong muốn phân tầng tần suất (rất thường gặp, thường gặp, hiếm gặp). | PDF HDSD gốc — [dichvucong.dav.gov.vn/congbothuoc/index](https://dichvucong.dav.gov.vn/congbothuoc/index), [drugbank.vn](https://drugbank.vn/) |

---

### 2.2. Tier 1B — Nguồn Chuẩn Quốc tế (WHO, CDC, Immunize.org, UNICEF)

> [!TIP]
> **Hai "mỏ vàng" tốt nhất để triển khai RAG nhanh và chuẩn nhất:**
> 1. **CDC Vaccine Information Statements (VIS) — Bản dịch Tiếng Việt trên Immunize.org**: Mỗi tờ đúng 2 trang, ngôn ngữ chuẩn cho phụ huynh, có sẵn đúng 4 phần *(Tại sao cần tiêm / Bệnh nếu không tiêm • Ai không nên tiêm hoặc nên chờ • Nguy cơ phản ứng thường gặp vs hiếm gặp • Khi nào cần gọi cấp cứu)*.
> 2. **WHO Information Sheets on Observed Rate of Vaccine Reactions**: Liệt kê định lượng tỷ lệ phản ứng nhẹ và nặng **theo từng loại vắc xin** (bao gồm cả **BCG** và **Viêm não Nhật Bản** — 2 mũi VIS Mỹ không có lịch phổ thông).

| STT | Tên tài liệu / Hệ thống | Tổ chức | Nội dung khai thác cho RAG | Định dạng & URL trực tiếp |
| :---: | :--- | :--- | :--- | :--- |
| **INT-1** | **CDC Vaccine Information Statements (VIS) — Tiếng Anh & Bản dịch Tiếng Việt** | CDC Hoa Kỳ & Immunize.org | Giải thích cực rõ cho phụ huynh: **tiêm để làm gì, không tiêm bị bệnh gì/biến chứng gì, tác dụng phụ nhẹ & hiếm gặp, khi nào cần cấp cứu**. Có sẵn PDF tiếng Việt cho: Multi-Vaccine VIS (DTaP, HepB, Hib, PCV, Polio), DTaP, HepB, Hib, Polio, Rotavirus, MMR, Varicella, Influenza, HepA, Meningococcal. *(Lưu ý CDC: luôn đối chiếu ngày cập nhật với bản tiếng Anh mới nhất).* | PDF song ngữ (VI + EN) — [immunize.org/vis](https://www.immunize.org/vis/) • [cdc.gov/vaccines/hcp/vis](https://www.cdc.gov/vaccines/hcp/vis) |
| **INT-2** | **WHO Information Sheets on Observed Rate of Vaccine Reactions** | WHO (Pharmacovigilance / IVB) | **Bảng tỷ lệ & diễn tiến phản ứng sau tiêm theo từng vắc xin**: BCG (diễn tiến sẩn → mủ → sẹo 2–12 tuần là bình thường), DTP (sốt `≥ 38°C` gặp 35–50%, sưng đỏ 20–50%, khóc `≥ 3h` 1/100–1/1.000), Measles/MMR (sốt/ban xuất hiện **muộn ngày 7–12** ở 5–15%), Rotavirus (rủi ro lồng ruột 1–6/100.000), HepB, Hib, Polio, JE, PCV, Varicella, Influenza. | PDF từng vắc xin — [WHO Reaction Rates Information Sheets](https://www.who.int/teams/regulation-prequalification/regulation-and-safety/pharmacovigilance/health-professionals-info/reaction-rates-information-sheets) |
| **INT-3** | **WHO Vaccine Position Papers & Summary Tables (1–4)** | WHO (SAGE) | Bằng chứng chuẩn toàn cầu cho từng bệnh: gánh nặng bệnh nếu không tiêm, hiệu lực bảo vệ của vắc xin, độ an toàn, lịch tiêm chuẩn và **bảng 3 về lịch tiêm bù khi trễ mũi** (*Interrupted or Delayed Schedules*). | PDF / HTML — [WHO Position Papers](https://www.who.int/teams/immunization-vaccines-and-biologicals/policies/position-papers) |
| **INT-4** | **WHO Global Manual on Surveillance of AEFI** & **WHO Vaccine Safety Basics** | WHO | Định nghĩa phản ứng sau tiêm (AEFI), phân biệt 5 nguyên nhân (do đặc tính vắc xin, chất lượng, sai sót thực hành, lo âu, **trùng hợp ngẫu nhiên với bệnh lý khác**), hướng dẫn truyền thông rủi ro cho phụ huynh. | PDF & E-learning — [WHO AEFI Manual (IRIS)](https://iris.who.int/handle/10665/206144) • [vaccine-safety-training.org](https://vaccine-safety-training.org/) |
| **INT-5** | **CDC Pink Book** (*Epidemiology and Prevention of Vaccine-Preventable Diseases*) | CDC Hoa Kỳ | Chiều sâu lâm sàng cho từng bệnh (triệu chứng & biến chứng nặng nếu không tiêm), Chương *General Best Practice Guidelines* (khoảng cách tối thiểu, **không tiêm lại từ đầu khi trễ lịch**, tiêm nhiều mũi cùng lúc), Chương 4 *Vaccine Safety*. | HTML / PDF theo chương — [cdc.gov/pinkbook](https://www.cdc.gov/pinkbook) • [cdc.gov/vaccines/hcp/acip-recs](https://www.cdc.gov/vaccines/hcp/acip-recs) |
| **INT-6** | **CDC Vaccine Safety & Possible Side Effects from Vaccines** | CDC Hoa Kỳ | Tóm tắt tác dụng phụ nhẹ vs nặng theo từng vắc xin, cơ chế giám sát an toàn vắc xin. | HTML — [cdc.gov/vaccine-safety](https://www.cdc.gov/vaccine-safety) |
| **INT-7** | **WHO & UNICEF Hỏi–Đáp về Vắc xin & An toàn tiêm chủng (Bản tiếng Việt)** | WHO Việt Nam & UNICEF Việt Nam | Câu trả lời trực diện bằng tiếng Việt cho các lo ngại kinh điển: vắc xin có an toàn không, không tiêm có sao không, tiêm nhiều mũi có quá tải miễn dịch không, cơ chế tạo kháng thể. | HTML (VI + EN) — [WHO Q&A](https://www.who.int/news-room/questions-and-answers/item/vaccines-and-immunization-what-is-vaccination) • [who.int/vietnam](https://www.who.int/vietnam) • [unicef.org/vietnam](https://www.unicef.org/vietnam) |

---

### 2.3. Tier 2 — Bệnh viện Nhi tuyến cuối VN & Nguồn Quốc tế chuẩn WHO Vaccine Safety Net (VSN)

| STT | Tên nguồn | Đơn vị | Giá trị bổ sung cho RAG | Lưu ý kiểm duyệt |
| :---: | :--- | :--- | :--- | :--- |
| **SUP-1** | **Hướng dẫn theo dõi & chăm sóc trẻ sau tiêm chủng** | **Bệnh viện Nhi Trung ương** (`benhviennhitrunguong.gov.vn`), **BV Nhi Đồng 1** (`nhidong.org.vn`), **BV Nhi Đồng Thành phố** (`bvndtp.org.vn`), **HCDC** (`hcdc.vn`) | Sát thực tế chăm sóc của phụ huynh VN: cách chườm mát sạch, mặc thoáng, cho bú nhiều, **cảnh báo không đắp lá/chanh/khoai tây lên vết tiêm**, giải thích vết tiêm BCG mưng mủ, dấu hiệu sốt cao/quầng đỏ `> 2 cm`/khóc thét cần đi khám ngay. | Chỉ chọn bài có chuyên khoa/ngày đăng rõ ràng; **cắt bỏ mọi câu có liều thuốc cụ thể** (mg/kg) trước khi nạp RAG. |
| **SUP-2** | **WHO Vaccine Safety Net (VSN) — Các cổng thông tin chuẩn hóa cho phụ huynh** | **NHS UK** ([nhs.uk/vaccinations](https://www.nhs.uk/vaccinations/)), **Australian Immunisation Handbook / NCIRS** ([immunisationhandbook.health.gov.au](https://immunisationhandbook.health.gov.au/), [ncirs.org.au](https://ncirs.org.au/)), **AAP HealthyChildren.org** ([healthychildren.org](https://www.healthychildren.org/)) | Danh sách nguồn được WHO thẩm định chính thức tại [vaccinesafetynet.org](https://www.vaccinesafetynet.org/). Cấu trúc cực sạch cho câu hỏi *"What to expect after vaccination"* (diễn tiến cục cứng tại vết tiêm kéo dài vài tuần vẫn bình thường; sốt/ban muộn sau vắc xin sống giảm độc lực). | Đối chiếu lại lịch tiêm theo Việt Nam (không bê lịch Anh/Úc/Mỹ sang lịch VN). |

---

## 3. Ma trận Ánh xạ Câu hỏi Phụ huynh → Nguồn Source of Truth

| Nhóm câu hỏi phụ huynh (Intent) | Ví dụ câu hỏi thực tế | Nguồn ưu tiên số 1 | Nguồn bổ sung | Lưu ý an toàn PediSafe |
| :--- | :--- | :--- | :--- | :--- |
| **1. Tiêm thì sao?** *(tác dụng, cơ chế, hiệu quả)* | "Mũi 5 trong 1 phòng bệnh gì?", "Tiêm rồi có chắc không bị bệnh không?" | **INT-1** (VIS tiếng Việt), **INT-3** (WHO Position Papers) | **INT-7** (WHO/UNICEF VN), **VN-7** (HDSD DAV) | Nêu rõ vắc xin giúp giảm rất mạnh nguy cơ mắc bệnh nặng/biến chứng/tử vong, không cam kết 100% tuyệt đối. |
| **2. Không tiêm / trễ lịch thì sao?** | "Không tiêm sởi có sao không?", "Trễ mũi 2 thì có phải tiêm lại từ đầu không?" | **INT-1** (VIS mục *Why get vaccinated?*), **INT-5** (CDC Pink Book), **INT-3** (WHO Summary Table 3) | **VN-1/VN-2** (TT 13/2026 & QĐ 94/QĐ-PB) | Giải thích biến chứng cụ thể của từng bệnh (vd: sởi gây viêm phổi/viêm não; ho gà gây ngừng thở ở nhũ nhi) + nguyên tắc tiêm bù không tiêm lại từ đầu (nhưng **lịch tiêm bù cụ thể vẫn phải để cơ sở tiêm chủng/module tất định quyết định**). |
| **3. Tác dụng phụ thường gặp vs hiếm gặp?** | "Tiêm 5 trong 1 hay bị sốt không?", "5 trong 1 TCMR và 6 trong 1 dịch vụ cái nào ít sốt hơn?" | **INT-2** (WHO Reaction Rates Sheets), **INT-1** (VIS tiếng Việt) | **VN-7** (HDSD từng loại: ho gà toàn tế bào `wP` vs vô bào `aP`) | Phân biệt rõ tỷ lệ của vắc xin toàn tế bào (DTwP — dễ sốt/sưng hơn trong 24–48h) và vô bào (DTaP — ít phản ứng tại chỗ/sốt hơn). |
| **4. Triệu chứng sau tiêm có bình thường không?** | "Sau tiêm 1 ngày bé sốt 38,2°C có bình thường không?", "Vết tiêm BCG có mủ có sao không?", "Tiêm sởi 10 ngày mới sốt nổi ban?" | **INT-2** (WHO Reaction Rates — mốc khởi phát từng mũi), **VN-3** (QĐ 95/QĐ-PB & QĐ 1830) | **SUP-1** (BV Nhi TW / Nhi Đồng 1 / HCDC), **VN-5** (TT 51/2017 phản vệ) | **CỰC QUAN TRỌNG:** Nếu xuất hiện triệu chứng **cờ đỏ** (sốt ở trẻ `< 3` tháng, co giật, li bì, bỏ bú, khó thở/tím tái, phản vệ, khóc thét `≥ 3h`, dấu hiệu lồng ruột sau Rota) → **dừng RAG, chuyển ngay cảnh báo 115!** |
| **5. Trước khi tiêm: có tiêm được không?** | "Bé đang sổ mũi nhẹ có tiêm được không?", "Bé sinh non 1,9 kg có tiêm BCG được không?", "Tiêm cùng lúc 2 mũi được không?" | **VN-4** (QĐ 1575/QĐ-BYT — Bảng kiểm khám sàng lọc trẻ em) | **INT-5** (CDC ACIP Best Practices), **VN-7** (HDSD) | Nhấn mạnh chatbot chỉ cung cấp thông tin tham khảo theo QĐ 1575; **bác sĩ khám sàng lọc trực tiếp tại điểm tiêm mới là người quyết định tiêm hay hoãn**. |
| **6. Chăm sóc bé sau tiêm tại nhà** | "Sưng chỗ tiêm nên chườm gì?", "Sau tiêm sốt cho uống bao nhiêu ml hạ sốt?" | **VN-6** (NIHE/TCMR), **SUP-1** (BV Nhi TW / Nhi Đồng 1 / HCDC) | **SUP-2** (NHS / NCIRS), [`data/care_cards.yaml`](../data/care_cards.yaml) | Giữ nguyên quy tắc **chặn 100% liều thuốc** (`dosage_guard.py`). Khuyến cáo rõ các việc **tuyệt đối không làm** (không đắp lá, khoai tây, chanh, dán cao lên vết tiêm). |

---

## 4. Phạm vi Vắc xin Nên phủ trong Kho RAG

Hiện tại [`data/vaccine_schedule_vn.json`](../data/vaccine_schedule_vn.json) từng chỉ có 7 mũi khung (5 nhóm bệnh); nay đã có 21 mũi TCMR theo TT 52/2025. Với kho **RAG hỏi đáp**, phụ huynh sẽ hỏi cả **TCMR đầy đủ** lẫn **vắc xin dịch vụ phổ biến**:

### Nhóm A — Ưu tiên P0 (Bắt buộc trong Chương trình TCMR Việt Nam)
1. **Lao (BCG)** — đặc biệt quan trọng: diễn tiến bình thường nốt sẩn → mưng mủ → sẹo (2–12 tuần), phân biệt áp-xe/hạch nách bất thường.
2. **Viêm gan B (HepB)** — liều sơ sinh trong 24 giờ đầu (câu hỏi hay gặp: mẹ dương tính HBsAg thì sao?).
3. **5-trong-1 (DPT-VGB-Hib)** *(Bạch hầu, Ho gà, Uốn ván, Viêm gan B, Hib)* + mũi nhắc **DPT 18 tháng** & **Td 7 tuổi** — câu hỏi nóng nhất về sốt, sưng đau vết tiêm, so sánh với 6-trong-1.
4. **Bại liệt (OPV uống & IPV tiêm)** — câu hỏi hay gặp: vì sao phải cả uống lẫn tiêm, trẻ nôn trớ ngay sau uống OPV thì sao?
5. **Tiêu chảy do vi rút Rota** — câu hỏi hay gặp: độ tuổi giới hạn uống, phân biệt tiêu chảy nhẹ sau uống vs dấu hiệu **lồng ruột**.
6. **Sởi đơn (9 tháng) & Sởi–Rubella / MR (18 tháng)** — câu hỏi hay gặp: sốt & phát ban xuất hiện **muộn sau 7–12 ngày**.
7. **Viêm não Nhật Bản B (JEV)** — tiêm từ 12 tháng (Jevax / Imojev).
8. **Phế cầu (PCV)** — mới vào lộ trình TCMR 2026 (TT 52/2025 & QĐ 94/QĐ-PB) và vốn là mũi dịch vụ phổ biến nhất.

### Nhóm B — Ưu tiên P1 (Vắc xin Dịch vụ Phụ huynh VN hỏi rất nhiều)
9. **6-trong-1 (DTaP-IPV-Hib-HepB — Infanrix Hexa / Hexaxim)** — so sánh phản ứng với 5-trong-1 TCMR, có thể tiêm xen kẽ không?
10. **Sởi – Quai bị – Rubella (MMR)** *(MMR II, Priorix)*
11. **Thủy đậu (Varicella)** *(Varivax, Varilrix)*
12. **Cúm mùa (Influenza)** *(Vaxigrip Tetra, Influvac Tetra)* — tiêm nhắc hằng năm từ 6 tháng tuổi.
13. **Não mô cầu (BC / ACWY / B)** & **Viêm gan A**.

---

## 5. Khuyến nghị Thiết kế RAG & Tích hợp vào Kiến trúc PediSafe AI

Qua rà soát code hiện tại, có **4 điểm kỹ thuật quan trọng** cần xử lý đồng bộ khi mở rộng nhánh chatbot hỏi đáp vắc xin:

### 5.1. Tách Intent Tiêm chủng trong [`src/pedisafe/intents.py`](../src/pedisafe/intents.py)
Hiện tại ở dòng 18–22 của `src/pedisafe/intents.py`:
- `_VACCINE_WORDS` bắt mọi từ `tiem|vac xin|vaccine`, còn `_VACCINE_EVAL` bắt cả dấu `?`.
- **Hệ quả:** Câu hỏi kiến thức như *"Tiêm 5 trong 1 có tác dụng phụ gì không?"* sẽ bị bắt nhầm thành `stats_intents("vaccine")` và trả về bảng tiến độ *"Bé đã tiêm X/7 mũi..."* thay vì trả lời câu hỏi kiến thức!
- **Đề xuất:** Tách rõ 2 luồng:
  - `vaccine_status` (tất định — `status.py`): hỏi lịch của **bé** (*đủ chưa, quá hạn, mũi tiếp theo, sắp đến lịch, khi nào tiêm tiếp*).
  - `vaccine_info` (RAG — `answer` / `vaccine_rag_node`): hỏi kiến thức (*tác dụng phụ, tiêm thì sao, không tiêm có sao không, triệu chứng sau tiêm có bình thường không, vết tiêm mưng mủ, đang sốt có tiêm được không, 5 trong 1 vs 6 trong 1*).

### 5.2. Rà soát & Mở rộng Cờ đỏ Đặc thù Sau tiêm trong [`src/pedisafe/red_flags.py`](../src/pedisafe/red_flags.py)
Pipeline hiện tại chạy `red_flag` **trước** mọi bước khác (rất đúng!). Tuy nhiên, 7 cờ đỏ hiện tại xuất phát từ WHO IMCI bệnh thường, nên cho ngữ cảnh **sau tiêm chủng** cần cân nhắc bổ sung (dựa trên **TT 51/2017/TT-BYT**, **QĐ 95/QĐ-PB**, **WHO AEFI**):
- **Dấu hiệu phản vệ sau tiêm:** mề đay/phát ban lan nhanh toàn thân, sưng mặt/môi/mi mắt, khàn tiếng, thở rít.
- **Khóc thét / quấy khóc liên tục không dỗ được `≥ 3` giờ** sau tiêm.
- **Sốt cao `≥ 39°C`** sau tiêm (đặc biệt kèm lừ đừ hoặc không đáp ứng hạ sốt).
- **Trạng thái mềm nhũn / tái nhợt / giảm đáp ứng (HHE)**, người lạnh ngắt, nổi vân tím.
- **Nghi lồng ruột sau uống Rota:** khóc thét từng cơn kèm co chân lên bụng, nôn nhiều, đi ngoài phân nhầy máu.

> [!WARNING]
> **Lưu ý xung đột tuổi `< 3` tháng + sốt sau tiêm mũi 2 tháng tuổi:**  
> `red_flags.py` hiện kích hoạt cờ đỏ `fever_under_3m` khi trẻ `< 3` tháng có sốt `≥ 38°C`. Mũi 5-trong-1 liều 1 tiêm đúng lúc **2 tháng tuổi** (`60` ngày) và tỷ lệ sốt sau tiêm là 35–50%. Nhóm cần thống nhất với bác sĩ nhi khoa: vẫn **giữ nguyên cờ đỏ thận trọng** (khuyên đi khám để loại trừ nhiễm khuẩn nặng trùng hợp ngẫu nhiên — đúng tinh thần an toàn cao hơn) và giải thích rõ cho phụ huynh thay vì nới lỏng quy tắc an toàn.

### 5.3. Quy tắc Tiền xử lý (Sanitization) khi Ingest vào RAG
- **Lọc sạch liều thuốc trước khi chunk:** Các tài liệu từ BV Nhi, NHS, CDC đôi khi có câu ví dụ liều Paracetamol (`10–15 mg/kg`). Phải chuẩn hóa thành *"dùng thuốc hạ sốt theo đúng chỉ dẫn của bác sĩ/dược sĩ"* ngay ở bước chuẩn hóa corpus, tránh để RAG sinh ra câu bị `output_guard` thay bằng `[không đưa liều — hỏi bác sĩ/dược sĩ]` gây cụt nghĩa.
- **Giữ nguyên cấu trúc "Bình thường vs Bất thường":** Với mỗi vắc xin, chunk về tác dụng phụ phải luôn đi kèm **mốc thời gian bình thường** và **ngưỡng bất thường cần đi khám**, để LLM không bao giờ trấn an quá mức (false reassurance).

### 5.4. Đề xuất Metadata Schema cho Kho Chunk RAG (khớp `pgvector` trong [`ARCHITECTURE.md`](../ARCHITECTURE.md))

```yaml
chunk_id: "vac_dtp5_side_effects_who_01"
vaccine_id: "dtp_hepb_hib"             # chuẩn hóa theo mã nội bộ / CVX
vaccine_aliases: ["5 trong 1", "DPT-VGB-Hib", "ComBE Five", "SII", "Quinvaxem"]
program: "tcmr"                        # tcmr | dich_vu | both
topic: "normal_vs_abnormal_aefi"       # benefits | no_vaccine_risk | common_side_effects | normal_vs_abnormal_aefi | red_flags | pre_screening | aftercare | catch_up | comparison
onset_window: "0_48h"                  # 0_30m | 0_48h | 7_14d | 2_12w_bcg | any
min_age_months: 2
max_age_months: 60
source_tier: "tier_1b"                 # tier_1a_vn | tier_1b_intl | tier_2_hospital
source_doc: "WHO Observed Rate of Vaccine Reactions — DTP (2020) + QĐ 95/QĐ-PB (2026)"
source_url: "https://www.who.int/teams/regulation-prequalification/regulation-and-safety/pharmacovigilance/health-professionals-info/reaction-rates-information-sheets"
effective_date: "2026-07-01"
verified: false                        # chỉ chuyển true sau khi bác sĩ/chuyên môn rà soát
```

---

## 6. Lộ trình Triển khai Đề xuất (Gọn cho MVP Mở rộng)

1. **Bước 1 — Chốt & Tải bộ tài liệu gốc (Raw Corpus):**
   - Tải bản PDF gốc **TT 13/2026/TT-BYT**, **TT 52/2025/TT-BYT**, **QĐ 94/QĐ-PB**, **QĐ 95/QĐ-PB**, **QĐ 1575/QĐ-BYT**, **TT 51/2017/TT-BYT** về thư mục `data/raw/vaccines/vn/`.
   - Tải bộ **CDC VIS bản tiếng Việt** từ `immunize.org/vis/` + **WHO Reaction Rates PDF** (BCG, DTP, HepB, Hib, Polio, Measles/MMR, Rotavirus, JE, PCV) về `data/raw/vaccines/intl/`.
   - Cập nhật [`docs/data_sources_catalog.csv`](data_sources_catalog.csv) và [`docs/MEDICAL_SOURCES.md`](MEDICAL_SOURCES.md).
2. **Bước 2 — Biên tập Tri thức Cấu trúc (Structured Knowledge Base):**
   - Tạo hồ sơ YAML/Markdown chuẩn hóa theo từng mũi tiêm (8 mũi TCMR P0 trước, 5 mũi dịch vụ P1 sau), mỗi mũi có đủ 6 mục cố định *(Phòng bệnh gì • Nguy cơ nếu không tiêm • Phản ứng bình thường & mốc thời gian • Dấu hiệu bất thường cần khám/115 • Lưu ý trước tiêm • Chăm sóc sau tiêm)*, gắn trích dẫn nguồn từng mục và `verified: false` để bác sĩ duyệt.
3. **Bước 3 — Tích hợp RAG + Safety vào Chatbot:**
   - Tách intent `vaccine_status` vs `vaccine_info` trong `src/pedisafe/intents.py`.
   - Rà soát bổ sung cờ đỏ sau tiêm trong `src/pedisafe/red_flags.py`.
   - Nối retrieval + citation vào `src/agents/graph.py` (giữ nguyên nguyên tắc mock-first / offline fallback khi không có LLM key) và thêm bộ câu hỏi tiêm chủng vào `eval/datasets/golden_sample.jsonl`.
