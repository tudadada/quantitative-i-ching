"""V8-KHÁM PHÁ: sửa lỗi thiết kế 'mã hóa mục tiêu không chéo' — r̂ cho hàng huấn luyện tính từ 5 khối thời gian KHÁC (out-of-fold)."""
import numpy as np, pandas as pd, run_v8, run_v7
from v8_cube27 import smoothed_risk27, choose_pairing, add_c27
from v7_cube import smoothed_risk, CUBE_D
orig = run_v8.prep
def prep_cf(df, tr, tag):
    d = orig(df, tr, tag)
    folds = np.array_split(np.sort(tr), 5)
    for col, cellcol, fn in [("c27_risk", "c27", lambda c, y: smoothed_risk27(c, y)), ("cube_risk", "cell", lambda c, y: smoothed_risk(c, y, CUBE_D))]:
        cells = d[cellcol].values.astype(float)
        for f in folds:
            yc = np.full(len(d), np.nan); keep = np.setdiff1d(tr, f); yc[keep] = d["y"].values[keep]
            r = fn(cells, yc)
            d.loc[f, col] = [r[int(c)] if np.isfinite(c) else np.nan for c in cells[f]]
    return d
run_v8.prep = prep_cf
long_df, v5_df = run_v7.build("long"), run_v7.build("v5")
rows = []
for name, pred in [("main", run_v8.realtime(long_df, "1972-01")), ("LORO", run_v8.loro(long_df)), ("V5_1990", run_v8.realtime(v5_df, "1990-01"))]:
    t, tests = run_v8.score(pred, name); rows.append(t)
    print(name, {h: (round(v["dAUC"], 3), round(v["p_one_sided"], 3)) for h, v in tests.items()})
t = pd.concat(rows); print(t.round(3).to_string(index=False)); t.to_csv("results/explore_crossfit_scores.csv", index=False)
