# Kiểm thử lịch sử radar kinh tế V3 gốc (tầng vĩ mô)

Chạy: `python run_v3_radar_backtest.py`. Lõi V3 chạy **nguyên văn** (bản sao trong `v3_frozen/`, MD5 trùng khớp bản gốc — xem `v3_frozen/README_FROZEN.md`).
Mẫu 1977-07 → 2026-10, 6 cuộc suy thoái. Tầng thị trường hàng ngày của V3 không kiểm thử được (dữ liệu chỉ từ 2016, 1 cuộc suy thoái).

## 1. Điểm `leading_risk` (AUC: 12 tháng trước suy thoái vs tháng bình thường)

| Chỉ báo | Toàn mẫu | 1990 → nay |
|---|---|---|
| V3 leading_risk (trễ 1 tháng, thực tế) | 0.844 [0.71; 0.95] | 0.801 [0.64; 0.93] |
| Chỉ T10Y2Y đảo dấu (trễ 1 tháng) | **0.886** [0.79; 0.96] | **0.850** [0.72; 0.96] |
| V5 M2 đường cong + quẻ (thời gian thực) | — | 0.847 |

→ Dạng điểm số liên tục, V3 **thua** chính chỉ số đường cong lợi suất đứng một mình.

## 2. Luật cảnh báo `MACRO_EARLY_WARNING` của V3 (trễ 1 tháng)
Luật: `leading_risk ≥ 0.45` HOẶC (`đường cong từng đảo ngược 18 tháng` VÀ `UNRATE ≥ 4.4`).

| Luật | 1980 | 1981 | 1990 | 2001 | 2008 | 2020 | Tháng báo động giả / 10 năm |
|---|---|---|---|---|---|---|---|
| **Luật V3** | 12 | 12 | 12 | 11 | 9 | 0 | **15.9** |
| Đối chứng: từng đảo ngược trong 18 tháng | 12 | 12 | 12 | 12 | 12 | 0 | 23.7 |
| Đối chứng: T10Y2Y < +0.16 (cùng mức báo động giả với V3) | 12 | 10 | 11 | 12 | 12 | 6* | 15.9 |

Ô = số tháng báo trước (0 = không báo). *2020 là cú sốc COVID — coi như trùng hợp.

## Kết luận
- **Luật V3 hoạt động tốt trong thực tế:** báo trước 5/6 cuộc suy thoái (trừ COVID) với 9–12 tháng, và **giảm khoảng 1/3 báo động giả** so với luật kinh điển "đường cong từng đảo ngược" (15.9 so với 23.7 tháng/10 năm).
- **Nhưng không hơn một ngưỡng đường cong được chọn khéo:** luật "T10Y2Y < +0.16" cho kết quả ngang V3 ở cùng mức báo động giả. Giá trị cộng thêm của V3 so với đường cong lợi suất **chưa được chứng minh**.
- **Lợi thế thật của V3 ở đây là diễn giải:** nó nói được *hào nào* (lạm phát, thắt chặt Fed, tín dụng, đường cong) đang đẩy rủi ro — đường cong một mình không làm được.
- **Thiên lệch cần ghi rõ:** cả ngưỡng của V3 (min/max các trục, 0.45, 4.4) lẫn ngưỡng đối chứng +0.16 đều được chọn khi đã biết lịch sử → kết quả của cả hai đều lạc quan.

## Trạng thái hiện tại (2026-10)
`leading_risk = 0.205`, luật cảnh báo V3 **TẮT**.
