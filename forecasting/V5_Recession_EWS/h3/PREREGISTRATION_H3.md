# Tiền đăng ký — Thử nghiệm H3: V3 làm lớp diễn giải trên mô hình dự báo

**Viết 2026-11-27, trước khi có bất kỳ câu trả lời nào của người đọc.**

## Câu hỏi
Khi một người đọc (LLM hoặc người) nhận **xác suất của một mô hình dự báo tốt** kèm **bản tóm tắt theo hào/quẻ của V3**, họ có hiểu tình hình kinh tế **đúng hơn, nhanh hơn (ít chữ hơn)** so với khi nhận cùng xác suất đó kèm **bảng số liệu thô** không?

## Ba điều kiện (cùng một tình huống, khác cách trình bày)
| Mã | Người đọc nhận được |
|---|---|
| **R** | Chỉ bảng số liệu thô 24 tháng gần nhất (6 chuỗi FRED) |
| **PR** | Xác suất suy thoái 12 tháng của mô hình đường cong lợi suất (V5 B1, thời gian thực) + bảng số liệu thô |
| **PV** | Xác suất của cùng mô hình + bản tóm tắt V3 (6 hào, hào động, chập chờn, quẻ) — **không** có bảng số thô |

Mô hình dự báo = V5 `B1_YieldCurve` (logistic trên T10Y2Y, min 18 tháng), dự báo thời gian thực giả lập (chỉ dùng nhãn đã biết).
Lớp V3 = mã hóa 6 hào của V5 (kế thừa hàm thành viên V3/V4, ngưỡng cố định trong `v5/hexagram.py`).

## Tình huống
40 tháng trong 1990-01 → 2024-12 (cùng cửa sổ có dự báo thời gian thực), chọn ngẫu nhiên với hạt giống 2026:
16 tháng "trước suy thoái" (y = 1; 4 tháng cho mỗi cuộc 1990, 2001, 2008, 2020) + 24 tháng bình thường.
**Ngày tháng bị che** (ghi "Tháng T, T−1, …") để giảm việc người đọc nhớ lịch sử. Hạn chế đã biết: mức số (ví dụ lãi suất 0%) vẫn có thể gợi ra thời kỳ.

## Câu hỏi cho mỗi tình huống và đáp án đúng
Đáp án **tính từ số liệu thô bằng luật cố định**, không dùng V3.

**Nhóm A, câu V3 có mã hóa (6 câu có/không):**
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không?
- A2: Lạm phát CPI so với cùng kỳ (tháng gần nhất) có > 4% không?
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không?
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không?
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không?
- A6: Chênh lệch BAA10YM có tăng > 0.3 điểm % trong 6 tháng qua không?

**Nhóm B, câu V3 KHÔNG mã hóa (đo cái giá của việc tóm tắt; 2 câu có/không):**
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không?
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không?
(Ở điều kiện PV, người đọc được phép trả lời "không đủ thông tin"; câu đó tính là sai.)

**Nhóm C, phán đoán:**
- C1: Xác suất (0–100%) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới. Chấm bằng Brier so với kết quả thật.

## Chỉ số và quy tắc quyết định
- **H3a (hiểu đúng):** độ chính xác Nhóm A của PV > PR, chênh ≥ 5 điểm %, và CI95 bootstrap theo tình huống không chứa 0.
- **H3b (gọn):** độ dài đầu vào (số ký tự) của PV < 50% của PR.
- **H3c (không làm phán đoán tệ đi):** Brier C1 của PV ≤ Brier của PR + 0.01.
- **Cái giá (báo cáo, không phải điều kiện đạt):** độ chính xác Nhóm B của PV so với PR.
- **H3 được coi là ĐẠT** nếu H3a, H3b và H3c đều đạt.

## Người đọc
- Thử nghiệm chính: một hoặc nhiều LLM. Mỗi người đọc thấy mỗi tình huống **đúng một lần**. Điều kiện được xoay vòng kiểu ô vuông Latin (người đọc k nhận điều kiện (i + k) mod 3 cho tình huống i).
- Tình huống được xáo trộn thứ tự cho từng người đọc.
- Người đọc là con người (nếu có sau này) theo cùng quy trình.
