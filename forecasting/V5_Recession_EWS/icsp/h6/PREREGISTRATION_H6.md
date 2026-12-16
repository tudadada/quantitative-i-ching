# Tiền đăng ký — H6: ICSP v0.5 ở lĩnh vực thứ hai, nhiều hơn 6 chỉ số (bơm SKAB, 8 cảm biến)

**Viết 2026-11-29, trước khi tạo câu trả lời nào.**

## Câu hỏi
ICSP v0.5 có giữ được ưu điểm của v0.3 (nhất quán, đọc đúng, gọn) ở một lĩnh vực **khác hẳn**, có **8 chỉ số chia thành 2 mạng 4 tầng**, hay không?

## Dữ liệu và tình huống
- Bộ SKAB (bơm nước công nghiệp).
- Mỗi lần chạy được chuẩn hóa z theo 100 điểm đầu, rồi làm mượt EMA với α = 0.45.
- **Mô hình bên gửi:** logistic C = 0.05 trên 24 chiều (z, \|Δz\|, độ lệch chuẩn trượt 5), học từ 3 lần chạy (valve1/0, valve2/0, other/5), giống V9 Phần B.
- **40 tình huống:** 20 điểm bất thường và 20 điểm bình thường, rút ngẫu nhiên (seed 606) từ các lần chạy kiểm tra, mỗi điểm có t ≥ 112.
- **Từ điển** `skab_pump@1` (cố định trước):
  - mạng **mech** gồm rung 1, rung 2, áp suất, lưu lượng;
  - mạng **elec** gồm dòng điện, điện áp, nhiệt độ, cặp nhiệt;
  - nguy hiểm khi \|z\| > 2.

## Ba điều kiện (2 người đọc mỗi điều kiện, đáp án giấu)
| Mã | Nội dung |
|---|---|
| J | JSON thường: 12 điểm z gần nhất của 8 cảm biến, kèm xác suất của mô hình |
| F | ICSP v0.5 đủ lớp |
| H | ICSP v0.5 không có `body` (chỉ decision và mã các mạng) |

## Câu hỏi cho mỗi tình huống
- **A1–A4:** \|z\| điểm mới nhất của rung 1, áp suất, dòng điện, cặp nhiệt có > 2 không? (có/không)
- **A5:** nhóm nào có nhiều cảm biến \|z\| > 2 hơn? (cơ–thủy lực / điện–nhiệt / bằng nhau)
- **C1:** xác suất (0–100) đây là bất thường.
- **D1:** hành động: 0 = tiếp tục chạy, 1 = kiểm tra, 2 = dừng máy.

## Tiêu chí ĐẠT (F so với J), tương tự H4
1. \|ΔC1\| trung bình của F nhỏ hơn J ít nhất 2 điểm %, **và** tỉ lệ trùng D1 của F ≥ J.
2. Độ chính xác A1–A4 của F ≥ J − 0.01.
3. Độ chính xác A5 của F ≥ 0.95 (đọc đúng cấu trúc nhiều mạng).
4. Brier của F ≤ J + 0.01.
5. Thông điệp F ngắn hơn J.

H chỉ để mô tả. Kết quả âm được báo cáo đầy đủ.
