# Fuzzy_IChing_V7_KhoiTamTai

64 quẻ đọc thành khối lập phương 4×4×4 theo Tam Tài (Địa, Nhân, Thiên). Mỗi trục là một chu kỳ Tứ Tượng 4 pha, mang cả mức lẫn hướng.

- `PREREGISTRATION_V7.md`: tiền đăng ký, lưu trước khi chạy.
- `v7_cube.py`: tọa độ khối, khoảng cách vòng, rủi ro làm mượt theo hình học.
- `run_v7.py`: chạy toàn bộ.
- `tests/test_v7.py`: kiểm tra hình học, không rò rỉ tương lai, không rò rỉ nhãn.
- `RESULTS_V7.md`: kết quả. Cả H7a và H7b đều KHÔNG ĐẠT. Khối tốt hơn siêu lập phương 6 bit ở cả 3 giao thức nhưng chưa có ý nghĩa thống kê.
- `results/trajectories_3d.png`: quỹ đạo 3D của các cuộc suy thoái.
- `v5/`, `v6_features.py`, `data/`: bản sao từ V5/V6 (không sửa).

Chạy:
```
python tests/test_v7.py
python run_v7.py
```
