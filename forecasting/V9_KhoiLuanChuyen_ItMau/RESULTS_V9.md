# Kết quả V9 — Khối trạng thái trong luân chuyển tài sản và bài ít dữ liệu (2026-11-27, đúng tiền đăng ký)

**Kiểm tra khung:** mốc C3 và Meta5_C3 tái lập **đúng từng con số** của báo cáo V3_Research:
- Ngành Mỹ: 11.96% và 12.22%/năm.
- Toàn cầu: 4.00% và 5.19%/năm.

Vậy khung kiểm định giống hệt bản gốc.

## Phần A — Luân chuyển tài sản (phí 10 bps, đảo 20 phiên)
| Mô hình | Ngành Mỹ CAGR / Sharpe / MaxDD | Toàn cầu CAGR / Sharpe / MaxDD |
|---|---|---|
| SPY | 10.9% / 0.63 / −55% | 10.6% / 0.61 / −54% |
| C3 (mốc) | 12.0% / 0.76 / −32% | 4.0% / 0.34 / −38% |
| Cube27 | 12.1% / 0.72 / −36% | 4.9% / 0.38 / −38% |
| Hex64 | 13.1% / 0.76 / −37% | 4.8% / 0.39 / −38% |
| Meta5_C3 (mốc) | 12.2% / **0.84** / **−30%** | 5.2% / **0.46** / **−32%** |
| Meta5_Cube27 | 12.4% / 0.80 / −38% | 5.2% / 0.43 / −35% |
| Meta5_Hex64 | 14.2% / 0.90 / −38% | 4.8% / 0.42 / −34% |
| Meta không lớp trạng thái | 11.7% / 0.82 / −30% | 3.9% / 0.37 / −32% |

**Giả thuyết (ΔSharpe, p một phía):**
- **HR1** Meta5_Cube27 > Meta5_C3: Ngành −0.036 (p 0.60), Toàn cầu −0.034 (p 0.58). **KHÔNG ĐẠT.**
- **HR2** Cube27 > C3: Ngành −0.038, Toàn cầu +0.041 (p 0.35). **KHÔNG ĐẠT.**
- **HR3** Cube27 > Hex64: Ngành −0.042, Toàn cầu −0.005. **KHÔNG ĐẠT.**

**Mô tả (không tính ĐẠT):**
- Meta5_Hex64 cao nhất ở bộ Ngành (Sharpe 0.90), nhưng thấp hơn mốc ở bộ Toàn cầu và sụt giảm sâu hơn (−38% so với −30%). Không ổn định qua hai bộ.
- Đoạn 2023+, bộ Ngành: Meta5_Cube27 có Sharpe 1.90 so với 1.54 của mốc. Bộ Toàn cầu thì ngang mốc. Đây là đoạn ngắn, chỉ để tham khảo.
- Các bản khối đều có sụt giảm tối đa sâu hơn C3. Logistic liên tục phòng thủ tốt hơn bảng tra theo ô.

## Phần B — Ít dữ liệu SKAB (3 lần chạy huấn luyện → 31 lần chạy kiểm tra)
| Mô hình | AUC gộp | AUC trung bình mỗi lần chạy |
|---|---|---|
| **LogReg_xml** | **0.792** | **0.831** |
| HGB_xml | 0.745 | 0.789 |
| Tern8 (8 cảm biến, −1/0/+1) | 0.761 | 0.798 |
| Cube27 (3 nhóm tự gom) | 0.722 | 0.740 |

- **HS1** Cube27 > HGB: −0.023 (p 0.73). **KHÔNG ĐẠT.**
- **HS2** Cube27 > LogReg: −0.071 (p 0.89). **KHÔNG ĐẠT.**
- **HS3** Tern8 > HGB: +0.017 (p 0.28). **KHÔNG ĐẠT** (đúng chiều nhưng chưa có ý nghĩa thống kê).

**Phát hiện mô tả:** khi ít dữ liệu, **logistic đơn giản thắng mọi mô hình**, kể cả HGB. Lợi thế "ít mẫu" trước đây của V3/V4 (0.859 so với HGB 0.753) phần lớn có thể giải thích bằng việc *mô hình đơn giản ít học thuộc hơn HGB*, chứ không riêng gì logic mờ hay khối trạng thái.

## Kết luận chung
Cả 6 giả thuyết của V9 đều KHÔNG ĐẠT. Khối trạng thái (27 hay 64 ô) không thắng phiên bản liên tục C3 trong luân chuyển tài sản, và không thắng logistic đơn giản trong bài ít dữ liệu.
