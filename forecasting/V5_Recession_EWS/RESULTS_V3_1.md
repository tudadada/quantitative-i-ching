# Kết quả V3.1 (bản sửa radar V3) — kiểm định ngoài mẫu Canada, Anh, Đức

Chạy: `python run_v3_1.py`. Thông số cố định theo `PREREGISTRATION_V3_1.md` (viết trước khi tải dữ liệu 3 nước).

**Dữ liệu** (`data/oecd/*.csv`): ghép từ FRED/OECD ngày 2026-11-27 — `IRLTLT01{CC}M156N`, `IR3TIB01{CC}M156N`, `CPALTT01{CC}M659N`, `{CCC}RECM`; làm tròn 2 chữ số; SHA-256 của file khớp bản ghép trong trình duyệt.
Nhãn là **chu kỳ tăng trưởng OECD** (nhiều sự kiện hơn suy thoái kiểu NBER, và "nhiễu" hơn).

## Gộp 3 nước (ngoài mẫu, 35 đợt suy giảm)

| Luật (trễ 1 tháng) | Bắt được | Tỉ lệ | Báo động giả / 10 năm |
|---|---|---|---|
| **V3.1** | 22/35 | 62.9% | 24.9 |
| C1 đường cong đảo ngược 18 tháng | 26/35 | **74.3%** | 31.1 |
| C2 spread < 0.40 | 24/35 | 68.6% | **16.2** |

**Quy tắc quyết định (tiền đăng ký): V3.1 KHÔNG ĐẠT** — bắt ít hơn *và* báo động giả nhiều hơn C2.

## Theo từng nước

| Nước | V3.1 bắt / báo động giả | C2 bắt / báo động giả |
|---|---|---|
| Canada (14 đợt) | 8 / 21.8 | 8 / 10.9 |
| Anh (10 đợt) | 8 / 36.7 | 8 / 24.4 |
| Đức (11 đợt) | 6 / 14.3 | 8 / 12.6 |
| Mỹ (8 đợt, trong mẫu, nhãn NBER) | 6 / 18.1 | 8 / 15.1 |

AUC điểm rủi ro V3.1 thấp hơn chênh lệch lãi suất đơn thuần ở cả 4 nước (Canada 0.57 vs 0.61; Anh 0.54 vs 0.59; Đức 0.62 vs 0.66; Mỹ 0.82 vs 0.88).

## Kết luận trung thực
1. **Sửa V3 theo hướng "bất biến thời đại" không làm nó tốt hơn đường cong lợi suất.** Ở cả 3 nước, một ngưỡng chênh lệch lãi suất đơn giản thắng hoặc ngang V3.1.
2. **Lợi thế "ít báo động giả" của V3 gốc không chuyển sang được nước khác** khi phải bỏ các ngưỡng riêng của Mỹ.
3. Thông tin dẫn dắt chủ yếu nằm ở **đường cong lợi suất**; thêm hào thắt chặt và lạm phát qua lõi mờ V3 **làm loãng** tín hiệu này hơn là bổ sung.
4. Nhãn OECD là chu kỳ tăng trưởng, khó dự báo hơn suy thoái thật (AUC mọi chỉ báo chỉ 0.54–0.66) — kết luận nên kiểm thêm với nhãn suy thoái kiểu NBER cho từng nước (ví dụ C.D. Howe cho Canada, ECRI) nếu có.

## Ý nghĩa cho đề tài
Đây là **kết quả âm có giá trị**: một bộ chỉ báo fuzzy nhiều trục, khi bị buộc dùng thông số cố định trên dữ liệu mới, không vượt được một chỉ báo đơn lẻ đã biết từ lâu. Giá trị còn lại của V3/V3.1 là **lớp diễn giải** (hào nào đang căng), không phải độ chính xác cảnh báo.
