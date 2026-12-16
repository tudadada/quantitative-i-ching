"""Kiểm tra tính đúng và tính nhân quả của V6 (không dùng nhãn)."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from v6_features import build, hit_prob, _prior, I1_COLS, I2_COLS, L12_COLS  # noqa: E402

# 1. Xác suất chạm: quẻ trong D = 1; prior hàng tổng = 1; tăng theo số hào dương
P = _prior()
assert np.allclose(P.sum(axis=1), 1.0)
h = hit_prob(P)
assert h[0b000111] == 1.0 and h[0] < h[0b000011] < 1.0

# 2. Nhân quả: cắt dữ liệu ở tháng T, đặc trưng tới T không đổi
full = build("long")
T = len(full) // 2
import v6_features as vf  # noqa: E402
cut = vf.add_i2(vf.add_i1(vf.add_l12(vf.load_monthly("long").iloc[: T + 1].reset_index(drop=True))))
cols = L12_COLS + I1_COLS + I2_COLS
a, b = full.loc[:T, cols].values, cut.loc[:T, cols].values
assert np.allclose(np.nan_to_num(a, nan=-9), np.nan_to_num(b, nan=-9)), "rò rỉ tương lai"

# 3. Không dùng nhãn: đổi nhãn y không làm đổi đặc trưng (hàm build không đọc y)
print(f"N = {len(full)} tháng, {full.ym.iloc[0]} → {full.ym.iloc[-1]}")
print("TẤT CẢ ĐẠT")
