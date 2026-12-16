# Kết quả V5 — Cảnh báo sớm suy thoái Mỹ bằng mã hóa 6 hào

Chạy: `python run_v5.py` (≈1 phút). Mẫu 1977-12 → 2026-10 (586 tháng), 6 cuộc suy thoái: 1980-02, 1981-08, 1990-08, 2001-04, 2008-01, 2020-03.
Toàn bộ số liệu dưới đây lấy từ thư mục `results/`.

## Kết luận theo tiền đăng ký

| Giả thuyết | Kết quả | Đạt? |
|---|---|---|
| **H1** — Chập chờn (`flips12`) báo trước suy thoái | AUC 0.653, CI95 [0.495; 0.806] — CI chạm 0.5. Cao hơn mọi chỉ báo kinh điển (tốt nhất 0.497) | **Không đạt** (đạt vế "hơn chỉ báo kinh điển", không đạt vế "CI không chứa 0.5") |
| **H2** — Quẻ cộng thêm giá trị vào đường cong lợi suất | ΔAUC(M2 − B1) = +0.016, p một phía = 0.34; bỏ 2020: +0.007, p = 0.45 | **Không đạt** |
| **H3** — Dễ hiểu cho người/LLM | Chưa kiểm định | — |

## Bảng chính — P1 thời gian thực giả lập (1990 → nay, chỉ dùng nhãn đã biết)

| Mô hình | AUC | Tháng báo động giả / 10 năm | 1990 | 2001 | 2008 | 2020 |
|---|---|---|---|---|---|---|
| B1 Đường cong lợi suất | 0.832 | 15.6 | 7 | 12 | 12 | 0 |
| B3 EMA + logistic (6 biến thô) | 0.834 | 13.0 | 0 | 10 | 12 | 12 |
| B4 HistGB | 0.526 | 23.0 | 7 | 12 | 0 | 0 |
| B5 Cảnh báo sớm kinh điển | 0.654 | 6.0 | 0 | 12 | 0 | 4 |
| B2 Quy tắc Sahm (không nhãn) | 0.579 | 12.8 | 0 | 0 | 0 | 0 |
| M0 Áp lực quẻ (không nhãn) | 0.725 | 10.0 | 0 | 0 | 0 | 0 |
| **M1 Chỉ quẻ** | **0.844** | **11.6** | 7 | 10 | 12 | 0 |
| **M2 Đường cong + quẻ** | **0.847** | 12.1 | 7 | 12 | 12 | 6 |

Cột năm = số tháng báo trước (0 = không báo trong 12 tháng trước đỉnh). Cảnh báo 2020 của mọi mô hình được coi là trùng hợp (cú sốc COVID ngoại sinh).

## P2 — Bỏ ra từng cuộc suy thoái (LORO)

| Mô hình | AUC | Báo động giả / 10 năm | Số cuộc báo trước được (/6) |
|---|---|---|---|
| B1 Đường cong lợi suất | 0.812 | 10.4 | 5 |
| B3 EMA + logistic | **0.851** | **3.0** | 4 |
| M1 Chỉ quẻ | 0.657 | 7.4 | 4 |
| M2 Đường cong + quẻ | 0.723 | 16.3 | 5 |

Trong LORO, quẻ **kém hơn** đường cong và EMA thô.

## Phát hiện đáng giữ (trung thực, kể cả phần không như kỳ vọng)
1. **Mã hóa 6 hào với ngưỡng cố định ngang chuẩn vàng ở chế độ thời gian thực** (0.844 so với 0.832), với ít báo động giả hơn — nhưng **không hơn có ý nghĩa thống kê**.
2. **Bảng tần suất dễ diễn giải:** khi 0/6 hào nguy hiểm, tỉ lệ suy thoái trong 12 tháng tới chỉ 0.6%; khi ≥ 3 hào nguy hiểm, khoảng 22–28%. Đây là ứng viên cho H3.
3. **Chỉ báo kinh điển (phương sai, tự tương quan tăng) thất bại ở kinh tế Mỹ** — AUC < 0.5, nghĩa là trước suy thoái kinh tế thường *êm hơn*. Chập chờn hào (0.653) tốt hơn hẳn. Đây là một phát hiện phụ có giá trị riêng.
4. **Mô hình phức tạp (HistGB) sụp đổ** khi chỉ có vài sự kiện (AUC 0.53) — ủng hộ hướng mô hình đơn giản, minh bạch.
5. **Áp lực quẻ không cần nhãn** đạt AUC 0.81 trên toàn mẫu (CI [0.65; 0.94]), nhưng ngưỡng được lấy từ V3 và tài liệu — vốn đã "nhìn thấy" lịch sử — nên đây không phải bằng chứng ngoài mẫu.

## Hạn chế
- Chỉ 6 suy thoái (4 trong P1) → sức mạnh thống kê thấp; CI rất rộng.
- Số liệu đã sửa, không phải vintage ALFRED (lạc quan cho mọi mô hình như nhau).
- Không có 10Y–3M, NFCI; mẫu chỉ từ 1977 do `T10Y2Y`.
- Ngưỡng tâm 6 hào kế thừa từ V3 — V3 được xây sau khi đã xem dữ liệu lịch sử.

## Sai lệch so với tiền đăng ký
- Không đổi thông số nào. Bổ sung thêm (khám phá, không dùng để kết luận): so sánh B3/B4/M1 với B1 trong `h2_value_added.csv`, và bảng tần suất theo `n_danger`.

## Đề xuất V5.1 (để có bằng chứng mạnh hơn)
1. Thêm GS10 + TB3MS (từ 1953) → 10 cuộc suy thoái, dùng 10Y–3M chuẩn.
2. Dùng vintage ALFRED cho UNRATE, INDPRO, CPI.
3. Kiểm tra niêm phong ở quốc gia khác (Canada, Anh, Đức — dữ liệu OECD) với **cùng ngưỡng**, không chỉnh lại.
4. Thử nghiệm H3: người đọc/LLM đọc bản mô tả quẻ vs số thô, đo độ hiểu đúng.
