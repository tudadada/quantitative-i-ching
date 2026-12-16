# Tiền đăng ký nghiên cứu — Fuzzy I Ching V5 (Cảnh báo sớm suy thoái Mỹ)

**Thời điểm viết:** 2026-11-27, viết TRƯỚC khi chạy bất kỳ đánh giá nào trên dữ liệu.
Mọi thông số dưới đây được cố định; nếu sau này có thay đổi, phải ghi rõ trong mục "Sai lệch so với tiền đăng ký" ở RESULTS.md.

## 1. Câu hỏi nghiên cứu
Mã hóa trạng thái kinh tế vĩ mô Mỹ thành 6 hào (64 quẻ), với "hào động" và "biến quẻ", có giúp cảnh báo sớm suy thoái tốt hơn các chuẩn đã có không?

## 2. Giả thuyết
- **H1 (Chập chờn / hào động):** Số lần đổi hào trong 12 tháng gần nhất (`flips12`) cao hơn trong 12 tháng trước suy thoái so với các tháng bình thường, và phân biệt tốt hơn chỉ báo cảnh báo sớm kinh điển (độ lệch chuẩn và tự tương quan trượt 24 tháng).
- **H2 (Giá trị cộng thêm):** Thêm đặc trưng quẻ (`n_danger`, `flips12`, `n_near`) vào mô hình đường cong lợi suất (B1) làm tăng AUC ngoài mẫu (thử nghiệm thời gian thực giả lập), một phía, p < 0.05 bằng bootstrap khối 24 tháng.
- **H3 (Dễ hiểu cho con người/LLM):** chưa kiểm định trong V5 — cần thử nghiệm với người đọc.

## 3. Dữ liệu (bản sao từ `Fuzzy_IChing_V3_Research/economic_radar_v3/data/macro`)
FRED hàng tháng: `T10Y2Y`, `FEDFUNDS`, `CPIAUCSL`, `BAA10YM`, `UNRATE`, `INDPRO`, `USREC`. Mẫu bắt đầu khi `T10Y2Y` có đủ (1976-06) cộng cửa sổ khởi động.
Hạn chế đã biết: số liệu là bản đã sửa (không phải vintage ALFRED); không có 10Y–3M; không có NFCI.

## 4. Nhãn
`y_t = 1` nếu `USREC_t = 0` và có ít nhất một tháng `USREC = 1` trong `t+1 … t+12`. Các tháng đang suy thoái bị loại khỏi đánh giá.
Mọi đặc trưng trễ 1 tháng (mô phỏng độ trễ công bố số liệu).

## 5. Sáu hào (tâm ngưỡng cố định, kế thừa V3 `macro_leading.py` + quy tắc đã công bố)
| Hào | Biến | Chiều nguy hiểm | Tâm (μ=0.5) | scale_low / scale_high |
|---|---|---|---|---|
| 1 | `curve_min18` = min 18 tháng của T10Y2Y (kế thừa phát hiện "hậu đảo ngược" của V3) | thấp | 0.0 | 0.5 / 1.0 |
| 2 | `fed_tight12` = thay đổi FEDFUNDS 12 tháng | cao | 1.5 | 1.5 / 1.5 |
| 3 | `cpi_yoy` | cao | 4.0 | 2.0 / 2.0 |
| 4 | `baa_chg6` = thay đổi BAA10YM 6 tháng | cao | 0.3 | 0.4 / 0.6 |
| 5 | `sahm` = TB 3 tháng UNRATE − min 12 tháng trước của TB 3 tháng | cao | 0.5 | 0.3 / 0.5 |
| 6 | `indpro_yoy` | thấp | 0.0 | 2.0 / 3.0 |

Hàm thành viên kế thừa V4: sigmoid bất đối xứng quanh tâm, độ dốc 3.0, `FixedPhysical` (không hiệu chuẩn lại). μ được quy đổi sao cho μ cao = nguy hiểm ở mọi hào. Hào "dương/nguy hiểm" khi μ > 0.5.

## 6. Đặc trưng quẻ
- `mu1..mu6`, `n_danger` (số hào nguy hiểm), `n_near` (số hào động: 0.3 < μ < 0.7), `flips12` (tổng số lần đổi bit của 6 hào trong 12 tháng), `pressure` (TB μ — điểm không cần nhãn).

## 7. Mô hình so sánh (cố định)
- **B1** Đường cong lợi suất: logistic trên `T10Y2Y`, `curve_min18`.
- **B2** Quy tắc Sahm: điểm `sahm` thô, không huấn luyện.
- **B3** EMA + logistic trên 6 biến thô (α = 0.5), không có lớp mờ.
- **B4** HistGradientBoosting (max_iter=200, lr=0.05, mặc định khác) trên 6 biến thô + `T10Y2Y`.
- **B5** Cảnh báo sớm kinh điển: logistic trên độ lệch chuẩn và tự tương quan bậc 1 trượt 24 tháng của ΔUNRATE và ΔBAA10YM.
- **M0** Điểm quẻ không nhãn: `pressure`.
- **M1** Chỉ quẻ: logistic trên `mu1..6`, `n_danger`, `n_near`, `flips12`.
- **M2** B1 + quẻ: logistic trên `T10Y2Y`, `curve_min18`, `n_danger`, `n_near`, `flips12` (kiểm định H2).
Logistic: chuẩn hóa, C = 1.0, class_weight="balanced".

## 8. Giao thức đánh giá
- **P1 — Thời gian thực giả lập (chính):** đánh giá từ 1990-01. Tại tháng t, chỉ huấn luyện với nhãn của các tháng s ≤ t − 24 (12 tháng nhãn tương lai + ~12 tháng NBER công bố trễ). Huấn luyện lại mỗi 12 tháng.
- **P2 — Bỏ ra từng cuộc suy thoái (LORO):** khối kiểm tra = [đỉnh − 24 tháng, đáy + 6 tháng]; 1980 và 1981–82 gộp thành một khối; loại vùng đệm 12 tháng quanh khối khỏi tập huấn luyện.
- **Chỉ số:** AUC, Brier; với mỗi cuộc suy thoái: xác suất cao nhất trong 12 tháng trước đỉnh, thời gian báo trước tại ngưỡng chọn trên tập huấn luyện (tỉ lệ báo động giả 10% trên tập huấn luyện), số tháng báo động giả mỗi 10 năm.
- **COVID 2020** được báo cáo riêng như một cú sốc ngoại sinh.

## 9. Quy tắc quyết định
- H1 đạt nếu AUC của `flips12` (pre-recession so với bình thường) > 0.5 với CI 95% bootstrap khối không chứa 0.5 **và** cao hơn chỉ báo B5 tốt nhất.
- H2 đạt nếu ΔAUC(M2 − B1) trên P1 > 0 với p một phía < 0.05.
- Kết quả âm được báo cáo đầy đủ.
