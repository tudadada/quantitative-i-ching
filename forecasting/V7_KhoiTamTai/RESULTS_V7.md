# Kết quả V7 — Khối Tam Tài 4×4×4 (chạy 2026-11-27, đúng tiền đăng ký)

## AUC
| Giao thức | Đường cong | L12 | Khối (Cube) | Siêu lập phương 6 bit (Hex) | L12+Khối |
|---|---|---|---|---|---|
| **Chính:** thời gian thực 1972–2025 | 0.873 | 0.708 | 0.696 | 0.671 | 0.711 |
| Phụ 1: LORO 1957–2020 | 0.839 | 0.651 | 0.667 | 0.612 | 0.623 |
| Phụ 2: dữ liệu V5, 1990–2025 | 0.830 | 0.839 | 0.729 | 0.709 | 0.822 |

## Kết luận theo tiêu chí
- **H7a (khối thêm giá trị cho L12): KHÔNG ĐẠT.**
  - Ở giao thức chính: Δ +0.003, p = 0.47 (Brier tốt hơn 0.011).
  - Ở hai giao thức phụ: ΔAUC âm.
- **H7b (hình học khối tốt hơn siêu lập phương): KHÔNG ĐẠT, nhưng đúng chiều ở cả 3 giao thức.**
  - ΔAUC lần lượt +0.024, +0.055, +0.020.
  - Chưa có ý nghĩa thống kê (p = 0.33 ở giao thức chính).
  - Tiêu chí 2 đạt (cùng dấu dương), tiêu chí 1 không đạt.
- Khối đứng một mình **thua rõ đường cong lợi suất** (Δ −0.18, CI95 không chứa 0).

## Phát hiện mô tả (không tính ĐẠT): hướng của Tứ Tượng có nghĩa
Tỷ lệ "suy thoái trong 12 tháng tới" theo pha của từng trục, 1957–2025 (tỷ lệ nền ≈ 13%):

| Trục | Thái âm (thấp, yên) | Thiếu dương (thấp, lên) | Thái dương (cao, lên) | Thiếu âm (cao, xuống) |
|---|---|---|---|---|
| Thiên (tiền tệ) | 7.9% | 6.0% | **48.6%** | 15.3% |
| Nhân (tín dụng, giá) | 7.9% | 13.8% | **27.6%** | 23.1% |
| Địa (kinh tế thực) | 13.3% | 20.8% | 24.4% | **6.6%** |

- **Cùng là "vượt ngưỡng"**, trục Thiên đang **lên** (Thái dương) thì rủi ro 48.6%, nhưng đang **xuống** (Thiếu âm) chỉ còn 15.3%. Cách 6 bit cũ gộp chung hai trạng thái này.
- Trục Địa ở Thiếu âm (nguy hiểm đang lui) chỉ 6.6%, tức là thường là giai đoạn phục hồi.

Đây là mô tả trong mẫu, chưa phải kiểm định ngoài mẫu.

Hình quỹ đạo: `results/trajectories_3d.png`. Các đỉnh suy thoái tập trung ở vùng trên của trục Thiên (Thái dương / Thiếu âm).
