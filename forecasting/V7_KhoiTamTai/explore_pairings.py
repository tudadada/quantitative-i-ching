"""V7-KHÁM PHÁ (không thuộc tiền đăng ký): thử cả 15 cách ghép 6 biến thành 3 cặp Tam Tài,
và cả 2 cách gán trong cặp không ảnh hưởng (điểm trục = max). Mục đích: xem vấn đề có nằm ở cách gán hào không."""
import itertools
import os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import v7_cube
import run_v7
from v5.hexagram import HAO_COLS

HERE = os.path.dirname(os.path.abspath(__file__))


def pairings(items):
    if not items:
        yield []
        return
    a = items[0]
    for i in range(1, len(items)):
        rest = items[1:i] + items[i + 1:]
        for p in pairings(rest):
            yield [(a, items[i])] + p


def auc_of(pred, k):
    ev = pred[pred["y"].notna() & (pred["in_rec"] == 0)].dropna(subset=[k])
    return roc_auc_score(ev["y"].astype(int), ev[k])


def main():
    run_v7.MODELS = {"Cube": ["cube_risk", "cube_speed6"], "Hex": ["hex_risk"]}
    rows = []
    for P in pairings(list(HAO_COLS)):
        v7_cube.AXES = {"a": list(P[0]), "b": list(P[1]), "c": list(P[2])}
        v7_cube.AXIS_NAMES = list(v7_cube.AXES)
        df = run_v7.build("long")
        rt = run_v7.realtime(df, "1972-01")
        lo = run_v7.loro(df)
        rows.append({"pairing": " | ".join("+".join(p) for p in P),
                     "AUC_realtime": auc_of(rt, "Cube"), "AUC_LORO": auc_of(lo, "Cube"),
                     "Hex_realtime": auc_of(rt, "Hex"), "Hex_LORO": auc_of(lo, "Hex")})
        print(rows[-1], flush=True)
    t = pd.DataFrame(rows).sort_values("AUC_realtime", ascending=False)
    t.to_csv(os.path.join(HERE, "results", "explore_15_pairings.csv"), index=False)
    print(t.round(3).to_string(index=False))
    print("Tương quan xếp hạng realtime vs LORO:", t[["AUC_realtime", "AUC_LORO"]].corr(method="spearman").iloc[0, 1].round(3))


if __name__ == "__main__":
    main()
