# Fuzzy_IChing_V6_HaoDong_QueBien

Kiểm tra hai phép tính Kinh Dịch mới ("biến từ dưới lên" I1, "quẻ biến thực nghiệm" I2) có thêm giá trị dự báo so với bộ lọc + sigmoid (L12) hay không.

- `PREREGISTRATION_V6.md`: tiền đăng ký, lưu trước khi chạy.
- `v6_features.py`: L12, I1, I2.
- `run_v6.py`: chạy toàn bộ.
- `tests/test_v6.py`: kiểm tra tính đúng và không rò rỉ tương lai.
- `RESULTS_V6.md`: kết quả. **Cả hai mô-đun KHÔNG ĐẠT.**
- `v5/`, `data/`: bản sao từ `Fuzzy_IChing_V5_Recession_EWS` (không sửa).

Chạy:
```
python tests/test_v6.py
python run_v6.py
```
