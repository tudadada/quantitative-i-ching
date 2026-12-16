# Fuzzy_IChing_V9_KhoiLuanChuyen_ItMau
- `PREREGISTRATION_V9.md`: tiền đăng ký, lưu trước khi chạy.
- `v9_rotation.py`: Phần A, luân chuyển tài sản (ngành Mỹ, toàn cầu).
- `v9_fewshot.py`: Phần B, SKAB ít dữ liệu.
- `RESULTS_V9.md`: kết quả. Cả 6 giả thuyết KHÔNG ĐẠT.
- `results/`: bảng số, kết luận, cách gom trục được chọn.

Cách chạy lại Phần A: đặt `v9_rotation.py` cạnh các thư mục sau (lấy từ `Fuzzy_IChing_V3_Research`, không sửa):
- `audit_finance_deep_ablation.py`;
- `sector_rotation_v3/`;
- `global_macro_rotation_v3/`;
- `aiops_copilot_v3/core/`;
- `economic_radar_v3/data/macro/`: copy CPIAUCSL, BAA10YM, T10Y2Y từ `global_macro_rotation_v3/data/fred`.

Phần B cần dữ liệu SKAB (biến môi trường `SKAB_DIR`).
