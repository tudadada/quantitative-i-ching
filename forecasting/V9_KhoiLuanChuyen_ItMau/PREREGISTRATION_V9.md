# Tiền đăng ký V9 — Đem khối trạng thái vào luân chuyển tài sản và bài ít dữ liệu

**Viết ngày 2026-11-27, TRƯỚC khi tính bất kỳ kết quả nào của V9.** Lưu sang máy người dùng trước khi chạy. Không sửa sau khi chạy.

Nguyên tắc chung (rút từ V7, V8):
- Khối chỉ **mã hóa lại cùng thông tin** mà mốc so sánh đang dùng, nên mọi chênh lệch là do *cách mã hóa trạng thái*.
- Cách gom trục do dữ liệu huấn luyện tự chọn, không dùng nhãn, không đặt tên trước.
- Rủi ro (hoặc tỷ lệ thắng) theo ô được làm mượt theo khoảng cách trong khối: K = exp(−d), a = 5, chỉ dùng nhãn của tập huấn luyện.

---

## Phần A — Luân chuyển tài sản
**Dữ liệu và khung kiểm định:** dùng nguyên khung của `audit_finance_deep_ablation.py` trong V3_Research (walk-forward, giữ 3 tài sản tốt nhất, đảo danh mục 20 phiên, phí 10 bps, huấn luyện lại mỗi 240 phiên trên tối đa 300 mẫu gần nhất).
- **Bộ 1:** luân chuyển ngành Mỹ (7 ETF).
- **Bộ 2:** đa tài sản toàn cầu (9 ETF).
- **Không dùng bộ chọn cổ phiếu XLF:** danh sách 10 mã là thành phần *hiện nay* (có V, MA, BRK-B), nên bị sai lệch kẻ sống sót.
- **Ghi chú dữ liệu:** bộ 1 cần `economic_radar_v3/data/macro`, nên dùng bản FRED (CPI, BAA, T10Y2Y) có trong `global_macro_rotation_v3/data/fred`.

**Thông tin trạng thái:** 6 độ thuộc μ bất đối xứng của C3/Lean12 (EMA + sigmoid một chiều trên 6 biến vĩ mô của từng bộ).

**Mô hình:**
| Tên | Cách chấm điểm mỗi tài sản |
|---|---|
| C3 (mốc) | Logistic trên 12 chiều C3 (như V3) |
| Cube27 | Tỷ lệ thắng của tài sản trong ô hiện tại của khối 3×3×3. Trục = trung bình μ của một cặp (cặp chọn theo tổng \|tương quan\| nhỏ nhất trên tập huấn luyện); tọa độ −1 (< 0.3), 0, +1 (> 0.7) |
| Hex64 | Như Cube27 nhưng ô = 6 bit (μ > 0.5), khoảng cách Hamming |
| Meta5_X | 0.40·z(X) + 0.35·z(Ridge) + 0.25·z(Sharpe-momentum), y hệt V3, với X ∈ {C3, Cube27, Hex64} |
| Meta_NoState | 0.583·z(Ridge) + 0.417·z(Sharpe-momentum): bỏ hẳn lớp trạng thái (tham chiếu) |

**Đo lường:**
- Sharpe năm hóa của lợi nhuận ngày sau phí.
- ΔSharpe kiểm bằng block bootstrap ghép cặp (khối 250 phiên, 2000 lần), p một phía.
- Gộp 2 bộ bằng phương pháp Fisher.

**Giả thuyết (Holm cho 3, α tổng 0.05).** Mỗi giả thuyết ĐẠT khi ΔSharpe > 0 ở **cả hai** bộ **và** p gộp Fisher dưới ngưỡng Holm:
- **HR1:** Meta5_Cube27 > Meta5_C3.
- **HR2:** Cube27 > C3 (đứng riêng).
- **HR3:** Cube27 > Hex64 (đứng riêng; so hình học).

**Mô tả:** đoạn 2023-01 trở đi; phí 20 bps.

---

## Phần B — Bài ít dữ liệu (SKAB, phát hiện bất thường van/bơm)
**Giao thức "ít mẫu"** như V3/V4: huấn luyện trên **3 lần chạy** (valve1/0, valve2/0, other/5), kiểm tra trên toàn bộ các lần chạy còn lại.
- Mỗi lần chạy được chuẩn hóa theo 100 điểm đầu (bình thường).
- Bỏ 100 điểm đầu khỏi đánh giá.

**Thông tin trạng thái:** z đã làm mượt EMA (α = 0.45) của 8 cảm biến.

**Mô hình:**
| Tên | Mô tả |
|---|---|
| LogReg_xml (mốc) | Logistic C = 0.05 trên 24 chiều (z, \|Δz\|, độ lệch chuẩn trượt 5) |
| HGB_xml (mốc) | HistGradientBoosting mặc định trên 24 chiều đó |
| Cube27 | 8 cảm biến gom thành 3 nhóm (3 + 3 + 2) theo tổng \|tương quan\| trong nhóm nhỏ nhất, tính trên dữ liệu huấn luyện. Trục = giá trị cực của nhóm, quy về −1 (z < −2), 0, +1 (z > 2). Điểm = rủi ro bất thường của ô, làm mượt theo khối |
| Tern8 | Không gom: mỗi cảm biến −1/0/+1, ô ∈ {−1,0,1}^8, khoảng cách L1 |

**Đo lường:**
- AUC gộp trên các lần chạy kiểm tra.
- ΔAUC kiểm bằng bootstrap theo lần chạy (2000 lần), p một phía.

**Giả thuyết (Holm cho 3).** Mỗi giả thuyết ĐẠT khi ΔAUC > 0 và p dưới ngưỡng Holm:
- **HS1:** Cube27 > HGB_xml.
- **HS2:** Cube27 > LogReg_xml.
- **HS3:** Tern8 > HGB_xml.

---

Nếu không đạt: ghi nhận trung thực, không chỉnh tham số rồi chạy lại dưới cùng tên.
