# Kết quả V6 (chạy 2026-11-27, đúng theo PREREGISTRATION_V6.md, không chỉnh tham số)

Bảng dưới là AUC. ΔAUC so với L12 (bản không có Kinh Dịch); p một phía tính bằng block bootstrap 24 tháng.

| Giao thức | B1 đường cong | L12 | L12+I1 (dưới lên) | L12+I2 (quẻ biến) | L12+I1+I2 |
|---|---|---|---|---|---|
| **Chính: thời gian thực 1972–2025** (572 tháng, 7 suy thoái) | 0.873 | 0.708 | 0.683 (Δ −0.025, p = 0.84) | **0.729 (Δ +0.021, p = 0.13)** | 0.706 |
| Phụ 1: bỏ từng suy thoái (LORO, 1956–2020) | 0.835 | 0.643 | 0.602 (Δ −0.041) | 0.626 (Δ −0.017) | 0.593 |
| Phụ 2: dữ liệu V5, thời gian thực 1990–2025 | 0.830 | 0.839 | 0.806 (Δ −0.033) | 0.840 (Δ +0.002) | 0.844 |

Thay đổi Brier so với L12 (âm là tốt hơn):

| Giao thức | I1 | I2 |
|---|---|---|
| Chính | +0.019 | −0.003 |
| LORO | +0.017 | +0.002 |
| V5 1990+ | −0.022 | −0.012 |

## Kết luận theo tiêu chí tiền đăng ký
- **I1 "biến từ dưới lên": KHÔNG ĐẠT.** AUC giảm ở cả 3 giao thức.
- **I2 "quẻ biến thực nghiệm": KHÔNG ĐẠT.**
  - Ở giao thức chính có tăng (+0.021, Brier tốt hơn) nhưng chưa có ý nghĩa thống kê (p = 0.13, cần < 0.025 sau Holm).
  - Ở LORO thì giảm.

## Kiểm tra cơ chế (mục 8) — vì sao I1 thất bại
Thứ tự hào chuyển dương trước 10 cuộc suy thoái **không đi từ dưới lên**:
- 1960: hào 4, 5, 6 động trước hào 2.
- 2001 và 2020: hào 4 (tín dụng) động trước hào 1 (đường cong).
- 1957: không hào nào vượt ngưỡng.

Giả định "biến đổi lan từ hào báo trước lên hào đồng thời" không đúng với kinh tế Mỹ theo cách xếp 6 hào này. Vì vậy chỉ số dưới lên chỉ thêm nhiễu.

## Lưu ý quan trọng
- Mốc L12 (bộ lọc + sigmoid trên 6 hào) **kém xa đường cong lợi suất đơn** trên chuỗi dài: 0.708 so với 0.873. Lý do là sigmoid nén mất thông tin của đường cong.
  - Mọi mô-đun Kinh Dịch xây trên L12 đều thừa hưởng điểm yếu này.
  - Đây là phát hiện *khám phá*, không thuộc tiêu chí.
- Theo tiền đăng ký, không chỉnh tham số (α, tiên nghiệm, ngưỡng D) rồi chạy lại dưới cùng tên. Nếu thử biến thể, phải ghi là V6-khám phá.
