# Tiền đăng ký V7 — "Khối Tam Tài": 64 quẻ như khối lập phương 4×4×4

**Viết ngày 2026-11-27, TRƯỚC khi tính bất kỳ kết quả nào của V7.** File này được lưu sang máy người dùng trước khi chạy. Không sửa sau khi chạy.

## 1. Ý tưởng (do người dùng đề xuất)
64 quẻ = 4³ ô của khối lập phương. Mỗi trục là một cặp hào (Tam Tài), mỗi cặp là một trong Tứ Tượng, tức 4 pha xếp theo vòng:

Thái âm (thấp, yên) → Thiếu dương (thấp, đang lên) → Thái dương (cao, đang lên) → Thiếu âm (cao, đang xuống) → quay lại Thái âm.

## 2. Ba trục (cố định trước, dùng 6 biến của V5)
| Trục | Cặp hào | Biến | Ý nghĩa |
|---|---|---|---|
| Địa | 1–2 | Sahm, sản xuất CN YoY | Kinh tế thực |
| Nhân | 3–4 | BAA Δ6, CPI YoY | Tín dụng và giá |
| Thiên | 5–6 | Đường cong (min 18 tháng), thắt chặt Fed 12 tháng | Tiền tệ |

- **Điểm trục:** s = max(μ hai biến). μ là hàm thuộc V5 trên số liệu trễ 1 tháng, không làm mượt.
- **Hào dưới (mức):** L = 1{s > 0.5}.
- **Hào trên (hướng):** D = 1{s(t) − s(t−6) > 0}.
- **Pha:** (L, D) = (0,0) → 0 Thái âm; (0,1) → 1 Thiếu dương; (1,1) → 2 Thái dương; (1,0) → 3 Thiếu âm.
- **Ô của khối:** (pha Địa, pha Nhân, pha Thiên).
- **Khoảng cách giữa hai ô:** tổng khoảng cách vòng trên 3 trục, mỗi trục từ 0 đến 2.

## 3. Phép tính trên khối
- `cube_risk`: rủi ro của ô hiện tại, ước lượng **có làm mượt theo hình học khối** từ các tháng huấn luyện (chỉ những nhãn được phép thấy).
  - Công thức: r̂(c) = (Σ_{c'} K(c, c')·pos(c') + a·p̄) / (Σ_{c'} K(c, c')·n(c') + a).
  - Với K = exp(−khoảng cách), a = 5, p̄ = tỷ lệ dương chung.
- `cube_speed6`: tổng số bước pha đã di chuyển trong 6 tháng gần nhất (vận tốc trong khối).

## 4. Đối chứng hình học: siêu lập phương 6 bit (V5)
- `hex_risk`: cùng công thức, nhưng ô là quẻ 6 bit V5 (chỉ mức, không có hướng) và khoảng cách là số hào khác nhau (Hamming).

## 5. Mô hình (logistic như V5/V6)
- B1: đường cong lợi suất.
- L12: như V6.
- **Cube** = [cube_risk, cube_speed6].
- **Hex** = [hex_risk].
- **L12+Cube.**

## 6. Giao thức (giống V6)
- **Chính:** dữ liệu dài hạn (GS10 − TB3MS), thời gian thực từ 1972-01; nhãn s ≤ t − 24; huấn luyện lại 12 tháng một lần. `cube_risk` và `hex_risk` được ước lượng lại mỗi lần huấn luyện, chỉ từ tập huấn luyện.
- **Phụ 1:** LORO trên dữ liệu dài hạn.
- **Phụ 2:** dữ liệu V5 (T10Y2Y), thời gian thực từ 1990-01.

## 7. Tiêu chí ĐẠT
- **H7a (khối thêm giá trị):** L12+Cube so với L12.
  - Ở P-chính: ΔAUC > 0, p một phía < ngưỡng Holm (2 giả thuyết, α = 0.05), **và** ΔBrier ≤ 0.
  - Ở P-phụ 1 và 2: ΔAUC > 0.
- **H7b (hình học khối tốt hơn siêu lập phương):** Cube so với Hex, cùng tiêu chí như H7a.

## 8. Mô tả (không tính ĐẠT)
- Quỹ đạo 3D của các cuộc suy thoái trong 24 tháng trước đỉnh: hình `results/trajectories_3d.png`.
- Bảng tỷ lệ suy thoái theo ô, để nhìn xem vùng nguy hiểm nằm ở đâu trong khối.
