# Tổng kết Kết quả Cuối cùng: Kinh Dịch Định lượng

**Tên đề tài chuẩn xác sau kiểm toán:**  
> **Kinh Dịch định lượng: Mô hình mã hóa trạng thái phi tuyến trong phân loại rủi ro vĩ mô và luân chuyển tài sản — Đánh giá thực nghiệm và giới hạn**

---

## 1. Tóm tắt Bản chất Phương pháp Thực sự Hiệu quả
Sau khi bóc tách từng thành phần và loại bỏ các tham số dư thừa, giá trị cốt lõi tạo nên hiệu quả thực tiễn gồm **2 mũi nhọn**:
1. **Nhận diện & Phân loại rủi ro vĩ mô (`V3.5 Causal`):** Chuẩn hóa đa trục không phụ thuộc ngưỡng cứng hậu nghiệm, dùng cơ chế bao lồi chống pha loãng đường cong lợi suất `10Y-3M` và luôn gắn nhãn trạng thái đi kèm bảng số liệu gốc.
2. **Xếp hạng & Luân chuyển tài sản đầu tư – phòng thủ (`Meta5_Lean12 / C4_Lean14`):** Dùng **bộ lọc đa thang `EMA` + hàm `Sigmoid` bất đối xứng (`OneSidedHigh/Low`)** (12–14 chiều tinh gọn, bỏ 24 chiều `quad_weights` dư thừa và bỏ `CPI` hồi tố) trên chu kỳ tháng `20` phiên.

---

## 2. Kết quả Kiểm toán Mới nhất (Đã lưu tái lập trong mã nguồn)

### A. Dữ liệu Thời điểm thực (`Point-in-Time RTDSM 1994–2025`) & Phân vị trượt nhân quả ([v35_causal_vintage.py](macro_risk_analyzer_v3/v35_causal_vintage.py))
- **Mỹ Point-in-Time (`1994-08 → 2025-07`):** `V3.5 Causal` đạt `ROC 0.853`, `PR-AUC 0.264` (`Base 0.104`), `Brier 0.1355`, bắt `3/3` suy thoái ở ngân sách `15 FA/10y` (`MonthRecall = 38.9%` so với `47.2%` trên số liệu đã sửa đổi); vẫn đứng sau `-10Y3M` (`ROC 0.875`, `PR-AUC 0.300`, `Brier 0.1165`, `61.1%`).
- **Mỹ dài hạn (`1960–2026`, `N=694`):** `V3.5 Causal` đạt `ROC 0.883`, `PR-AUC 0.483` (`-10Y3M`: `0.887`, `PR-AUC 0.511`).
- **OECD Quốc tế (`CA`, `GB`, `DE`) ở cùng ngân sách `15 FA/10y`:**
  - `CA`: `ROC 0.622` vs `0.602` (`9/15` vs `8/15`)
  - `GB`: `ROC 0.594` vs `0.579` (`7/11` vs `5/11`)
  - `DE`: `ROC 0.681` vs `0.664` (`7/12` vs `7/12`, `MonthRecall 29.9%` vs `21.6%`)
- **Đa tài sản không ngưỡng hậu nghiệm (`2006–2026 PIT`):** Rủi ro rơi kép tập trung vào `TRANSITIONAL_INSTABILITY` (`N=29`: `SPY_6m -2.5%`, `SPY_Min -9.0%`, `TLT_6m -2.9%`, `DBC_6m +11.8%`) và `DEFLATIONARY_SLOWDOWN` (`N=16`: `TLT +6.2%`, `GLD +9.4%`, `DBC -4.3%`).

### B. Bóc tách 7 tầng & Độ nhạy Phí/Chu kỳ Tài chính ([audit_finance_deep_ablation.py](audit_finance_deep_ablation.py), 100% thuần thị trường `No-CPI`)
- **Bước nhảy chính đến từ `C3_EMA_AsymSigmoid12` (`OneSided Polarity`):** `XLF` tăng từ `16.76%` (`SymSigmoid`) → `18.06%`; `US Sector` tăng từ `10.28%` → `11.96%`. Dùng đủ 45 chiều (`C6_V3_Full45`) làm giảm hiệu quả ở cả 3 bộ (`XLF 18.67%`, `Sector 10.09%`, `Global 4.17%`).
- **`Meta5_Lean12(C3)` vs `Meta5_V3_21d(C5)` tại `h=20d, c=10bps`:**
  - **`XLF Selector (2010–2026)`:** `Meta5_Lean12` đạt **`20.32%/năm` (`Sharpe 0.92`, `H1 1.13 / H2 0.78`)** vs `V3_21d` `18.25%` (`Sharpe 0.83`), thắng `XLF` (`11.83%`) ở mọi mức phí (`5 bps: 21.01%`, `10 bps: 20.32%`, `20 bps: 18.97%`). *(Đơn lẻ `C4_Lean14_PlusTension` đạt `20.60%`, `Sharpe 0.90`).*
  - **`US Sector (2007–2026)`:** `Meta5_Lean12` đạt **`12.22%/năm` (`Sharpe 0.84`, `MaxDD -29.6%`)** vs `V3_21d` `12.46%` (`Sharpe 0.86`, `MaxDD -29.6%`) và `SPY` (`10.90%`, `MaxDD -55.2%`).
  - **`Global Macro (2007–2026)`:** `Meta5_Lean12` đạt **`5.19%/năm` (`Sharpe 0.46`, `MaxDD -32.0%`)** — cắt `MaxDD` sâu hơn `V3_21d` (`5.16%`, `MaxDD -46.8%`).

### C. Kiểm toán Sai lệch Kẻ sống sót (Survivorship Bias) & Đoạn Cuối kỳ `2023–2026` ([audit_survivorship_and_holdout.py](audit_survivorship_and_holdout.py), `No-CPI, 10 bps`)
- **Phát hiện quan trọng trên `XLF Selector` (`2010–2026`):**
  - **Trong rổ Top-10 hiện tại (`1A`):** Thuật toán đạt `20.32%–20.49%/năm` vs `XLF 11.83%`, nhưng chính **`Equal-Weight Top-10` đã đạt `17.04%/năm` (`Sharpe 0.79`)**. Phần cộng thêm từ việc chọn mã (`+3.07%..+3.45%/năm`) có hướng dương nhưng **chưa có ý nghĩa thống kê trước `EW-10` (`p = 0.117..0.149`)** — tức hơn một nửa chênh lệch `+8.5%/năm` đến từ chính rổ 10 mã thắng cuộc hôm nay.
  - **Khi mở rộng sang 21 mã tài chính gồm cả nhóm yếu thế/từng khủng hoảng (`1B`: thêm `C, AIG, USB, PNC, STT, MET, PRU, COF, KEY, ZION, RF`; `BK` thiếu trên Yahoo; mã phá sản như `LEH/SIVB/FRC` không có trên nguồn miễn phí):** Lợi thế `~20%` **biến mất hoàn toàn** (`12.70%–14.18%/năm`), ngang/kém nhẹ **`EW-21` (`14.09%`, `p = 0.378..0.491`)**, thua `SharpeMom` (`15.30%`), và không thắng `XLF` có ý nghĩa thống kê (`p = 0.097..0.198`), chỉ giảm được phần nào độ sụt sâu (`MaxDD -40.5%..-43.2%` vs `EW-21 -48.6%`).
- **Khoanh vùng lịch sử gần nhất `2023–2026` (`N = 47–48` tháng; lưu ý đây là lát cắt cuối mẫu vì quy tắc `Lean12/Lean14` đã được biết từ bóc tách toàn kỳ):**
  - **`US Sector` (`2023–2026`):** `Meta5_Lean12` (`20.74%`, `Sh 1.52`, `MaxDD -11.9%`) và `Meta5_V3_21d` (`21.92%`, `Sh 1.71`, `MaxDD -11.9%`) bám sát `SPY` (`21.27%`, `MaxDD -18.8%`) trong khi giảm đáng kể sụt sâu và thắng `EW-7` (`16.79%`, riêng `Meta5_Lean12 p=0.001`) lẫn `SharpeMom` (`15.93%`). Tuy vậy tính cả `2007–2026` (`N=241`) thì chênh `EW-7` (`+2.21%..+2.44%/năm`) vẫn chưa đạt `p < 0.05` (`p = 0.194..0.227`).
  - **`Global Macro` (`2023–2026`):** Cả `Lean14` (`15.85%`, `p=0.000`), `Meta5_V3_21d` (`15.38%`, `p=0.012`) và `Meta5_Lean12` (`11.99%`, `p=0.018`) đều vượt `EW-9` (`9.24%`), nhưng toàn kỳ `2007–2026` thuần `No-CPI` không thắng được `EW-9` (`5.19%` vs `5.27%`, `p = 0.543`) và thua `SharpeMom` (`6.62%`).
  - **`XLF Top-10 / Broad-21` (`2023–2026`):** `Lean14` đạt `26.67%` (`vs EW-10 p=0.122`) và `22.41%` (`vs EW-21 p=0.056`), còn `Meta5_Lean12` đạt `23.69%` (`p=0.313`) và `21.01%` (`p=0.184`).

### D. Lĩnh vực Đối chứng Giới hạn
- **Bão Địa từ NASA OMNI2 (`space_weather_v3`):** `Logistic` (`0.940`) & `HistGB` (`0.824–0.833`) thắng áp đảo `V3`.
- **Ngoại hối (`fx_usdjpy_v3`) & Đảo danh mục hàng tuần (`5d`):** Không hiệu quả bằng chu kỳ tháng (`20d`).

---

## 3. Kết luận Khoa học Chân thực Sau Kiểm toán
1. **Phần tạo hiệu quả toán học** là bộ lọc đa thang `EMA` + hàm `Sigmoid` một chiều (`OneSided Polarity`, 12–14 chiều), **không phải lớp 64 quẻ hay 24 chiều `quad_weights`**; Kinh Dịch đóng vai trò **ngôn ngữ mã hóa và gọi tên trạng thái** dễ giải thích.
2. **Định vị đúng giá trị từng nhánh:**
   - **Cảnh báo suy thoái vĩ mô (`V3.5 Causal`):** Ngang chuẩn đường cong lợi suất `10Y–3M` (nhỉnh số đợt bắt ở OECD nhưng chưa chứng minh tách biệt thống kê), phù hợp làm bảng phân loại trạng thái bổ trợ hơn là mô hình thay thế `10Y–3M`.
   - **Chọn cổ phiếu ngành tài chính (`XLF Selector`):** Con số `~20.3%/năm` chứa **sai lệch kẻ sống sót đáng kể** từ rổ Top-10 hiện tại; khi kiểm trên 21 mã gồm các mã yếu thế, mô hình không vượt được bình quân đều `EW-21` dài hạn.
   - **Luân chuyển ngành Mỹ (`US Sector Rotation`):** Là mũi nhọn sạch nhất về **khả năng phòng thủ và tỷ lệ sinh lời/rủi ro** (`2007–2026`: `MaxDD -29.6%` vs `SPY -55.2%`; `2023–2026`: `MaxDD -11.9%` vs `SPY -18.8%`, thắng `EW-7` và `SharpeMom`), dù chênh lệch lợi suất dài hạn chưa đạt ngưỡng `p < 0.05` trước `EW-7`/`SPY`.

---

## 4. Báo cáo PDF & Kiểm thử liên quan
- Báo cáo khoa học đầy đủ: [Bao_Cao_Tom_Tat_De_Tai_Kinh_Dich_Dinh_Luong.pdf](Bao_Cao_Tom_Tat_De_Tai_Kinh_Dich_Dinh_Luong.pdf)
- Kiểm thử Point-in-Time & Causal-Quantile: `python macro_risk_analyzer_v3/tests/test_v35_causal_vintage.py` (`ALL CAUSAL VINTAGE TESTS PASSED`)
- Kiểm thử `Macro Risk Analyzer` cơ bản: `python macro_risk_analyzer_v3/tests/test_macro_risk_analyzer.py` (`ALL MACRO RISK ANALYZER TESTS PASSED`)
