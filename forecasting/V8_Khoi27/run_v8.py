"""Chạy V8 đúng theo PREREGISTRATION_V8.md.   python run_v8.py"""
import json
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from v5.evaluate import block_bootstrap_auc_diff, recession_blocks
from v6_features import L12_COLS
import run_v7
from v8_cube27 import choose_pairing, add_c27, smoothed_risk27

HERE = os.path.dirname(os.path.abspath(__file__))
C27 = ["c27_risk", "c27_speed6"]
B1 = ["spread", "curve_min18"]
MODELS = {"B1_Curve": B1, "L12": L12_COLS, "Cube64_V7": ["cube_risk", "cube_speed6"], "Cube27": C27,
          "L12+Cube27": L12_COLS + C27, "B1+Cube27": B1 + C27}
TESTS = {"H8a": ("Cube27", "Cube64_V7"), "H8b": ("L12+Cube27", "L12"), "H8c": ("B1+Cube27", "B1_Curve")}
PAIR_LOG = []


def _fit(X, y):
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000)).fit(X, y)


def prep(df, tr, tag):
    P = choose_pairing(df, tr)
    PAIR_LOG.append({"at": tag, "pairing": " | ".join("+".join(p) for p in P)})
    d = run_v7._with_risk(df, tr)  # cube_risk của V7 (gom cố định)
    d = add_c27(d, P)
    yc = np.full(len(d), np.nan)
    yc[tr] = d["y"].values[tr]
    r = smoothed_risk27(d["c27"].values, yc)
    d["c27_risk"] = r[d["c27"].values]
    return d


def realtime(df, start, lag=24, refit=12, tag=""):
    out = df[["ym", "y", "in_rec"]].copy()
    for k in MODELS:
        out[k] = np.nan
    fitted, last, dd = {}, -10 ** 9, None
    for t in df.index[df["ym"] >= start]:
        if t - last >= refit:
            last = t
            tr = df.index[(df.index <= t - lag) & df["y"].notna() & (df["in_rec"] == 0)].values
            dd = prep(df, tr, f"{tag}{df.ym[t]}")
            for k, c in MODELS.items():
                d = dd.loc[tr, c + ["y"]].dropna()
                fitted[k] = _fit(d[c].values, d["y"].values.astype(int))
        for k, c in MODELS.items():
            x = dd.loc[[t], c].values
            if np.isfinite(x).all():
                out.loc[t, k] = fitted[k].predict_proba(x)[0, 1]
    return out


def loro(df, buffer=12):
    out = df[["ym", "y", "in_rec"]].copy()
    for k in MODELS:
        out[k] = np.nan
    valid = df["y"].notna() & (df["in_rec"] == 0)
    for name, lo, hi in recession_blocks(df):
        m = valid.copy()
        m.iloc[max(0, lo - buffer): hi + buffer + 1] = False
        tr = m[m].index.values
        dd = prep(df, tr, f"LORO-{name}")
        te = np.arange(lo, hi + 1)
        for k, c in MODELS.items():
            d = dd.loc[tr, c + ["y"]].dropna()
            f = _fit(d[c].values, d["y"].values.astype(int))
            X = dd.loc[te, c].values
            ok = np.isfinite(X).all(axis=1)
            p = np.full(len(te), np.nan)
            p[ok] = f.predict_proba(X[ok])[:, 1]
            out.loc[te, k] = p
    return out


def score(pred, name):
    ev = pred[pred["y"].notna() & (pred["in_rec"] == 0)].dropna(subset=list(MODELS))
    y = ev["y"].values.astype(int)
    rows = [{"protocol": name, "model": k, "AUC": roc_auc_score(y, ev[k]), "PR_AUC": average_precision_score(y, ev[k]),
             "Brier": brier_score_loss(y, ev[k]), "N": len(ev), "pos": int(y.sum())} for k in MODELS]
    tests = {}
    for h, (a, b) in TESTS.items():
        d, p, ci = block_bootstrap_auc_diff(y, ev[a].values, ev[b].values, block=24, n_boot=2000, seed=7)
        tests[h] = {"cmp": f"{a} vs {b}", "dAUC": d, "p_one_sided": p, "CI95": ci, "dBrier": brier_score_loss(y, ev[a]) - brier_score_loss(y, ev[b])}
    return pd.DataFrame(rows), tests


def main():
    long_df, v5_df = run_v7.build("long"), run_v7.build("v5")
    res, allt = [], {}
    for name, pred in [("P_main_realtime_1972", realtime(long_df, "1972-01", tag="main-")),
                       ("P_sub1_LORO_long", loro(long_df)),
                       ("P_sub2_V5data_realtime_1990", realtime(v5_df, "1990-01", tag="v5-"))]:
        pred.to_csv(os.path.join(HERE, "results", f"pred_{name}.csv"), index=False)
        tab, tests = score(pred, name)
        res.append(tab)
        allt[name] = tests
    tab = pd.concat(res)
    tab.to_csv(os.path.join(HERE, "results", "v8_scores.csv"), index=False)
    pd.DataFrame(PAIR_LOG).to_csv(os.path.join(HERE, "results", "v8_pairing_log.csv"), index=False)
    pd.set_option("display.width", 200)
    print(tab.round(4).to_string(index=False))
    print(json.dumps(allt, indent=1, default=float, ensure_ascii=False))
    m = allt["P_main_realtime_1972"]
    order = sorted(TESTS, key=lambda h: m[h]["p_one_sided"])
    holm, stop = {}, False
    for j, h in enumerate(order):
        ok = (not stop) and m[h]["p_one_sided"] < 0.05 / (3 - j)
        stop = stop or not ok
        holm[h] = ok
    verdict = {}
    for h in TESTS:
        c1 = holm[h] and m[h]["dAUC"] > 0 and m[h]["dBrier"] <= 0
        c2 = allt["P_sub1_LORO_long"][h]["dAUC"] > 0 and allt["P_sub2_V5data_realtime_1990"][h]["dAUC"] > 0
        verdict[h] = {"tieu_chi_1": bool(c1), "tieu_chi_2": bool(c2), "DAT": bool(c1 and c2)}
    print("KẾT LUẬN:", json.dumps(verdict, ensure_ascii=False))
    json.dump({"tests": allt, "verdict": verdict}, open(os.path.join(HERE, "results", "v8_verdict.json"), "w"), indent=1, default=float, ensure_ascii=False)
    print(pd.DataFrame(PAIR_LOG)["pairing"].value_counts().to_string())
    # Mô tả: tỷ lệ theo 27 ô (gom chọn trên dữ liệu trước 1972)
    pre = long_df.index[long_df.ym < "1972-01"].values
    d = add_c27(long_df, choose_pairing(long_df, pre))
    ev = d[d["y"].notna() & (d["in_rec"] == 0)]
    g = ev.groupby("c27")["y"].agg(["mean", "count"]).reset_index()
    from v8_cube27 import COORDS
    g["xyz"] = [tuple(COORDS[c]) for c in g["c27"]]
    g.sort_values("mean", ascending=False).to_csv(os.path.join(HERE, "results", "v8_cell_rates.csv"), index=False)
    print(g.sort_values("mean", ascending=False).head(10).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
