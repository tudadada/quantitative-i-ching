# Fuzzy I Ching V5 — Mã hóa 6 hào cho cảnh báo sớm suy thoái kinh tế Mỹ

Thư mục mới, **độc lập**. Không sửa và không phụ thuộc lúc chạy vào `Fuzzy_IChing_V3_Research/` hay `fuzzy_hypercube_platform/`. Dữ liệu trong `data/` là **bản sao** từ `Fuzzy_IChing_V3_Research/economic_radar_v3/data/macro/`.

## Ý tưởng
Kinh Dịch được dùng như **ngôn ngữ mã hóa trạng thái**, không phải công cụ tiên tri:
- **Hào** = một chỉ báo vĩ mô đã vượt ngưỡng nguy hiểm hay chưa (6 hào → 64 quẻ).
- **Hào động** = chỉ báo đang sát ngưỡng (0.3 < μ < 0.7).
- **Biến quẻ / chập chờn** = số lần hào đổi trạng thái trong 12 tháng — nối với lý thuyết cảnh báo sớm trước điểm tới hạn (flickering).

## Kế thừa gì
| Nguồn | Giữ lại | Bỏ đi |
|---|---|---|
| V3 `economic_radar_v3` | Biến dẫn dắt (T10Y2Y, thắt chặt Fed, CPI, BAA), phát hiện "hậu đảo ngược" (min 18 tháng), quy tắc Sahm | Lõi V3 nhiều trục, tự hiệu chỉnh `target_calm` |
| V4 `fuzzy_hypercube_platform` | Sigmoid bất đối xứng quanh tâm ngưỡng thực, `FixedPhysical` | Vector 28/84 chiều, ma trận ghép trục, các định lý chưa khớp code |
| Đánh giá 2026-11-27 | Baseline mạnh cố định trước, đánh giá thời gian thực, bootstrap khối, báo cáo kết quả âm | Chọn ngưỡng sau khi xem kết quả |

## Cấu trúc
- `PREREGISTRATION.md` — giả thuyết, thông số, quy tắc quyết định (viết **trước** khi chạy).
- `RESULTS.md` — kết quả và kết luận theo tiền đăng ký.
- `v5/hexagram.py` — nạp dữ liệu, 6 hào, mã quẻ, hào động, chập chờn, chỉ báo kinh điển.
- `v5/evaluate.py` — 8 mô hình so sánh, giao thức P1 (thời gian thực) và P2 (LORO), bootstrap.
- `run_v5.py` — chạy toàn bộ, ghi `results/`.
- `results/latest_state.txt` — trạng thái quẻ tháng mới nhất (bản đọc cho người/LLM).
- `run_v3_radar_backtest.py` + `RESULTS_V3_RADAR.md` — kiểm thử lịch sử radar kinh tế V3 gốc.
- `run_v3_oos_1953.py` + `RESULTS_V3_OOS.md` — kiểm thử NGOÀI MẪU radar V3 trên 1955–1977 (dữ liệu `GS10`, `TB3MS` tải từ FRED 2026-11-27).
- `PREREGISTRATION_V3_1.md` + `v5/v3_1.py` + `run_v3_1.py` + `RESULTS_V3_1.md` — V3.1 (bản sửa V3) kiểm định ngoài mẫu trên Canada, Anh, Đức (`data/oecd/`). Kết quả: **không đạt** quy tắc tiền đăng ký.
- `h3/` — thử nghiệm H3 (V3 làm lớp diễn giải cho LLM): **không đạt** với người đọc agent-X.
- `icsp/` — ngôn ngữ dùng chung ICSP (v0.1 gốc + thử nghiệm H4 AI→AI **không đạt** với 3 lỗi đặc tả; đã nâng cấp lên **v0.2** trong `SPEC_ICSP_v0.2.md`, `schema_v0.2.json`, `encoder.py`, `test_icsp_v02.py`).
- `v3_frozen/` — bản sao **nguyên văn** lõi V3 (MD5 khớp bản gốc) để chạy kiểm thử mà không phụ thuộc thư mục gốc.

## Chạy
```powershell
pip install numpy pandas scikit-learn
python run_v5.py
```

## Kết luận ngắn
Mã hóa 6 hào **ngang** chuẩn đường cong lợi suất khi dự báo thời gian thực (AUC 0.844 so với 0.832) và dễ diễn giải hơn, nhưng **chưa hơn có ý nghĩa thống kê**; H1 và H2 theo tiền đăng ký **không đạt**. Chi tiết trong `RESULTS.md`.
