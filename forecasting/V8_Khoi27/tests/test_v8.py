"""Kiểm tra V8: hình học 27 ô, quy tắc gom không dùng nhãn, không rò rỉ tương lai/nhãn."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from v8_cube27 import D27, COORDS, ALL_PAIRINGS, choose_pairing, add_c27, tern  # noqa: E402
import run_v7  # noqa: E402
from run_v8 import prep  # noqa: E402

assert len(ALL_PAIRINGS) == 15 and D27.shape == (27, 27) and D27.max() == 6
assert (COORDS[13] == 0).all()  # ô 13 = tâm (0,0,0)
assert tern(np.array([0.1, 0.3, 0.5, 0.7, 0.9])).tolist() == [-1, 0, 0, 0, 1]

df = run_v7.build("long")
tr = df.index[df.ym < "1990-01"].values
P1 = choose_pairing(df, tr)
df2 = df.copy()
df2["y"] = 1 - df2["y"]
assert choose_pairing(df2, tr) == P1, "quy tắc gom không được phụ thuộc nhãn"
df3 = df.copy()
df3.loc[len(df) - 100:, "curve_min18"] = 99.0
assert choose_pairing(df3, tr) == P1, "quy tắc gom không được nhìn dữ liệu tương lai"
a = prep(df, tr, "t")["c27_risk"].values
df4 = df.copy()
df4.loc[tr.max() + 1:, "y"] = 1 - df4.loc[tr.max() + 1:, "y"]
b = prep(df4, tr, "t")["c27_risk"].values
assert np.allclose(a, b), "rò rỉ nhãn"
print("Cách gom (dữ liệu < 1990):", P1)
print("TẤT CẢ ĐẠT")
