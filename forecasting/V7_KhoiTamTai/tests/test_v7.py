"""Kiểm tra V7: hình học khối, tính nhân quả của tọa độ, và việc ước lượng rủi ro chỉ dùng tập huấn luyện."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from v7_cube import CUBE_D, HEX_D, cyc, smoothed_risk  # noqa: E402
from run_v7 import build, _with_risk  # noqa: E402

assert cyc(0, 3) == 1 and cyc(0, 2) == 2 and cyc(1, 2) == 1  # vòng 4 pha
assert CUBE_D.max() == 6 and (CUBE_D == CUBE_D.T).all() and (np.diag(CUBE_D) == 0).all()
assert (CUBE_D == 1).sum(axis=1).tolist() == [6] * 64  # mỗi ô có 6 ô kề (±1 pha trên 3 trục)
assert HEX_D.max() == 6

df = build("long")
T = len(df) // 2
from v6_features import add_l12, load_monthly  # noqa: E402
from v7_cube import add_cube  # noqa: E402
cut = add_cube(add_l12(load_monthly("long").iloc[: T + 1].reset_index(drop=True)))
cols = ["cell", "cube_speed6", "hex6", "p_dia", "p_nhan", "p_thien"]
assert np.allclose(np.nan_to_num(df.loc[:T, cols].values.astype(float), nan=-9), np.nan_to_num(cut.loc[:T, cols].values.astype(float), nan=-9)), "rò rỉ tương lai"

# Rủi ro chỉ dùng nhãn tập huấn luyện: đổi nhãn ngoài tập không đổi kết quả
tr = np.arange(100, 300)
a = _with_risk(df, tr)["cube_risk"].values
df2 = df.copy()
df2.loc[400:, "y"] = 1 - df2.loc[400:, "y"]
b = _with_risk(df2, tr)["cube_risk"].values
assert np.allclose(np.nan_to_num(a), np.nan_to_num(b)), "rò rỉ nhãn"
print(f"Số ô có dữ liệu: {df['cell'].nunique()}/64; N = {len(df)}")
print("TẤT CẢ ĐẠT")
