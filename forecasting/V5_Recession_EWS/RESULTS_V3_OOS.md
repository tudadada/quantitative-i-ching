# Kiểm thử NGOÀI MẪU radar kinh tế V3: 1955–1977

Chạy: `python run_v3_oos_1953.py`. Dữ liệu mới: `data/GS10.csv`, `data/TB3MS.csv` (FRED, tải 2026-11-27; SHA-256 khớp bản gốc tải từ FRED; TB3MS cắt từ 1950).
**Không chỉnh bất kỳ ngưỡng nào**: dùng nguyên bounds/0.45/4.4 của V3 và ngưỡng đối chứng +0.16 đã chọn trên 1977–2026.

Hạn chế dữ liệu: T10Y2Y chỉ có từ 1976-06 → trước đó dùng đại diện `T10Y2Y ≈ −0.083 + 0.598 × (GS10 − TB3MS)` (R² = 0.73 trên giai đoạn trùng; chỉ quy đổi đơn vị, không dùng nhãn).

## Kết quả — 4 cuộc suy thoái V3 chưa từng "thấy"

| Luật (trễ 1 tháng) | 1957 | 1960 | 1970 | 1973 | Bắt được | Báo động giả / 10 năm |
|---|---|---|---|---|---|---|
| **Luật cảnh báo V3** | 0 | 0 | 9 | 9 | **2/4** | **12.6** |
| 10Y−3M từng đảo ngược 18 tháng | 0 | 0 | 11 | 5 | 2/4 | 23.0 |
| T10Y2Y < +0.16 (ngưỡng cố định) | 8 | 5 | 12 | 5 | **4/4** | 18.6 |

| Điểm số liên tục | AUC ngoài mẫu [CI95] |
|---|---|
| V3 leading_risk | 0.736 [0.55; 0.90] |
| −đường cong (10Y−3M) | **0.779** [0.59; 0.94] |

## So với trong mẫu (1977–2026)
| | Trong mẫu | Ngoài mẫu |
|---|---|---|
| Luật V3 bắt được | 5/6 (trừ COVID) | **2/4** |
| AUC leading_risk | 0.844 | 0.736 |

## Vì sao V3 trượt 1957 và 1960
- **1957:** đường cong chỉ phẳng (~+0.06), không đảo ngược; lạm phát 3.5% — dưới vùng nhạy của trục CPI (1.5–6.5). Rủi ro cao nhất chỉ 0.34 < 0.45.
- **1960:** Fed thắt chặt mạnh (+2.8 điểm %) nhưng lạm phát chỉ 0.9% → trục CPI kéo rủi ro xuống; đường cong +0.64. Rủi ro cao nhất 0.33.
- **1970, 1973:** lạm phát cao + Fed thắt chặt + đường cong đảo ngược → V3 bắt tốt (rủi ro 0.60, 0.78).

→ Các ngưỡng V3 **được "may đo" cho suy thoái kiểu lạm phát cao** (1980, 1981, 1990, 2008 đều có lạm phát/thắt chặt). Với suy thoái lạm phát thấp, V3 bỏ sót.

## Kết luận
- Ngoài mẫu, V3 **vẫn giữ được ít báo động giả nhất** (12.6 tháng/10 năm) nhưng **bắt được ít hơn** một ngưỡng đường cong đơn giản (2/4 so với 4/4).
- Kết quả trong mẫu (5/6) bị thổi phồng một phần do ngưỡng được chọn khi đã biết lịch sử 1977–2026.
- Hướng sửa có cơ sở: giảm trọng số trục lạm phát, cho trục đường cong "phẳng gần 0" cũng tính là nguy hiểm — nhưng **mọi chỉnh sửa phải được kiểm lại trên dữ liệu chưa dùng** (ví dụ quốc gia khác), nếu không sẽ lặp lại thiên lệch.
