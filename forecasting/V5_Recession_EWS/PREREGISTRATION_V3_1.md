# Tiền đăng ký — V3.1 (bản sửa radar kinh tế V3)

**Viết 2026-11-27, TRƯỚC khi tải hoặc xem bất kỳ dữ liệu nào của Canada, Anh, Đức.**
Dữ liệu Mỹ 1955–2026 đã được dùng để chẩn đoán lỗi → mọi kết quả trên Mỹ của V3.1 là **trong mẫu**, chỉ để tham khảo.
Kiểm định thật là **Canada, Anh, Đức** với đúng thông số dưới đây, không chỉnh.

## 1. Lỗi của V3 đã chẩn đoán (từ RESULTS_V3_OOS.md)
1. **Ngưỡng tuyệt đối phụ thuộc thời đại:** trục lạm phát dùng mức CPI tuyệt đối (1.5–6.5%) — hợp với thập niên 1970–1980, sai với thập niên 1950–1960 lạm phát thấp.
2. **Trung bình làm loãng tín hiệu mạnh:** một trục rất xấu (đường cong) bị 3 trục bình thường kéo xuống.
3. **Luật phụ dùng ngưỡng tuyệt đối riêng của Mỹ:** `UNRATE ≥ 4.4`.
4. **Đường cong 10Y−2Y** chỉ có từ 1976 và không có ở nhiều nước.

## 2. Sửa đổi (cố định)
Lõi V3 (`v3_frozen/core/engine_v3.py`) **giữ nguyên** — chỉ đổi đầu vào các trục và luật cảnh báo.

| Hào | Biến | Chiều | Bounds (min, max) của V3 | Lý do |
|---|---|---|---|---|
| 1 | Đường cong: min 18 tháng của (lãi suất dài hạn − lãi suất 3 tháng) | thấp | (−1.0, 2.0) | Có ở mọi nước, từ thập niên 1950; giữ ý "hậu đảo ngược" của V3 |
| 2 | Thắt chặt: thay đổi 12 tháng của lãi suất 3 tháng (điểm %) | cao | (0.0, 3.0) | Thay FEDFUNDS (chỉ có ở Mỹ) |
| 3 | Lạm phát bất thường: CPI YoY − trung vị CPI YoY 120 tháng trước (tối thiểu 60 tháng) | cao | (−1.0, 3.0) | So với "chuẩn" của chính thời đại/quốc gia, không dùng mức tuyệt đối |
| 4 | Tín dụng: Δ6 tháng BAA10YM — **chỉ Mỹ** | cao | (−0.5, 1.5) | Như V3; các nước khác không có dữ liệu → hào này tắt |

Các tham số khác của AxisBounds giữ mặc định V3 (steepness 6, weight_extreme 0.88, weight_rate 0.35); `max_rate` = 1.0 cho mọi trục. Coupling: `StructuralPriorBlend` như V3.

**Luật cảnh báo V3.1:**
`system_risk ≥ 0.45`  **HOẶC**  (`δ_đường cong ≥ 0.45` **VÀ** có ít nhất một hào khác `δ ≥ 0.45`).
(Thay luật phụ "post-inversion & UNRATE ≥ 4.4" bằng "đường cong + một xác nhận" — không còn ngưỡng tuyệt đối riêng của Mỹ.)
Mọi đặc trưng trễ 1 tháng.

## 3. Dữ liệu kiểm định (OECD qua FRED)
Lãi suất dài hạn `IRLTLT01{CC}M156N`, lãi suất 3 tháng `IR3TIB01{CC}M156N`, CPI YoY `CPALTT01{CC}M659N`, chỉ báo suy thoái OECD `{CCC}RECM` (CC = CA, GB, DE).
Nhãn: suy thoái OECD bắt đầu trong 12 tháng tới (và tháng hiện tại chưa suy thoái).
Lưu ý: chỉ báo OECD dựa trên **chu kỳ tăng trưởng** (đỉnh→đáy của chỉ báo tổng hợp), nhiều sự kiện hơn suy thoái kiểu NBER.

## 4. Đối chứng (cố định)
- **C1** Đường cong (dài − 3 tháng) từng âm trong 18 tháng.
- **C2** Đường cong (dài − 3 tháng) < +0.40 (quy đổi từ ngưỡng +0.16 của T10Y2Y: (0.16 + 0.083)/0.598 ≈ 0.40).
- **V3 gốc không áp dụng được** cho nước khác (cần T10Y2Y, FEDFUNDS, BAA, UNRATE Mỹ).

## 5. Quy tắc quyết định
V3.1 được coi là **cải tiến thật** nếu, gộp cả 3 nước: tỉ lệ bắt được suy thoái (báo trước ≥ 1 tháng trong 12 tháng trước đỉnh) **không thấp hơn C2**, **và** số tháng báo động giả / 10 năm **thấp hơn C2**.
Ngược lại báo cáo là không cải tiến. Kết quả âm được báo cáo đầy đủ.
