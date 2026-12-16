"""Chạy V6 đúng theo PREREGISTRATION_V6.md.   python run_v6.py"""
import json
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from v5.evaluate import block_bootstrap_auc_diff, recession_blocks
from v5.hexagram import HAO_COLS
from v6_features import build, L12_COLS, I1_COLS, I2_COLS

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = {"B1_Curve": ["spread", "curve_min18"], "L12": L12_COLS, "L12+I1": L12_COLS + I1_COLS,
          "L12+I2": L12_COLS + I2_COLS, "L12+I1+I2": L12_COLS + I1_COLS + I2_COLS}


def _fit(X, y):
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000)).fit(X, y)


def realtime(df, start, lag=24, refit=12):
    out = df[["ym", "y", "in_rec"]].copy()
    for k in MODELS:
        out[k] = np.nan
    fitted, last = {}, -10 ** 9
    for t in df.index[df["ym"] >= start]:
        if t - last >= refit:
            last = t
            tr = df.index[(df.index <= t - lag) & df["y"].notna() & (df["in_rec"] == 0)]
            for k, c in MODELS.items():
                d = df.loc[tr, c + ["y"]].dropna()
                fitted[k] = _fit(d[c].values, d["y"].values.astype(int))
        for k, c in MODELS.items():
            x = df.loc[[t], c].values
            if np.isfinite(x).all():
                out.loc[t, k] = fitted[k].predict_proba(x)[0, 1]
    return out


def loro(df, buffer=12):
    out = df[["ym", "y", "in_rec"]].copy()
    for k in MODELS:
        out[k] = np.nan
    valid = df["y"].notna() & (df["in_rec"] == 0)
    for _, lo, hi in recession_blocks(df):
        m = valid.copy()
        m.iloc[max(0, lo - buffer): hi + buffer + 1] = False
        te = np.arange(lo, hi + 1)
        for k, c in MODELS.items():
            d = df.loc[m[m].index, c + ["y"]].dropna()
            f = _fit(d[c].values, d["y"].values.astype(int))
            X = df.loc[te, c].values
            ok = np.isfinite(X).all(axis=1)
            p = np.full(len(te), np.nan)
            p[ok] = f.predict_proba(X[ok])[:, 1]
            out.loc[te, k] = p
    return out


def score(pred, name):
    ev = pred[pred["y"].notna() & (pred["in_rec"] == 0)].dropna(subset=list(MODELS))
    y = ev["y"].values.astype(int)
    rows, tests = [], {}
    for k in MODELS:
        rows.append({"protocol": name, "model": k, "AUC": roc_auc_score(y, ev[k]), "PR_AUC": average_precision_score(y, ev[k]),
                     "Brier": brier_score_loss(y, ev[k]), "N": len(ev), "pos": int(y.sum()), "from": ev.ym.iloc[0], "to": ev.ym.iloc[-1]})
    for mod in ["L12+I1", "L12+I2", "L12+I1+I2"]:
        d, p, ci = block_bootstrap_auc_diff(y, ev[mod].values, ev["L12"].values, block=24, n_boot=2000, seed=7)
        tests[mod] = {"dAUC": d, "p_one_sided": p, "CI95": ci,
                      "dBrier": brier_score_loss(y, ev[mod]) - brier_score_loss(y, ev["L12"])}
    return pd.DataFrame(rows), tests


def onset_order(df):
    """Kiểm tra cơ chế: tháng đầu tiên mỗi hào (theo μ của L12) > 0.5 trong 24 tháng trước đỉnh."""
    rows = []
    for s in np.where(df["rec_start"].values)[0]:
        w = df.iloc[max(0, s - 24): s + 1]
        r = {"recession": df.ym.iloc[s]}
        for i, c in enumerate(HAO_COLS, 1):
            on = np.where(w[f"mu_{c}"].values > 0.5)[0]
            r[f"hao{i}"] = int(on[0]) - (len(w) - 1) if len(on) else None  # số tháng trước đỉnh (âm)
        rows.append(r)
    return pd.DataFrame(rows)


def main():
    long_df, v5_df = build("long"), build("v5")
    res, allt = [], {}
    for name, pred in [("P_main_realtime_1972", realtime(long_df, "1972-01")),
                       ("P_sub1_LORO_long", loro(long_df)),
                       ("P_sub2_V5data_realtime_1990", realtime(v5_df, "1990-01"))]:
        pred.to_csv(os.path.join(HERE, "results", f"pred_{name}.csv"), index=False)
        tab, tests = score(pred, name)
        res.append(tab)
        allt[name] = tests
    tab = pd.concat(res)
    tab.to_csv(os.path.join(HERE, "results", "v6_scores.csv"), index=False)
    onset = onset_order(long_df)
    onset.to_csv(os.path.join(HERE, "results", "v6_onset_order.csv"), index=False)
    pd.set_option("display.width", 200)
    print(tab.round(4).to_string(index=False))
    print(json.dumps(allt, indent=1, default=float))
    # Tiêu chí ĐẠT (mục 7) với Holm cho I1, I2
    m = allt["P_main_realtime_1972"]
    ps = sorted([("L12+I1", m["L12+I1"]["p_one_sided"]), ("L12+I2", m["L12+I2"]["p_one_sided"])], key=lambda x: x[1])
    holm, stop = {}, False
    for j, (k, p) in enumerate(ps):
        ok = (not stop) and p < 0.05 / (2 - j)
        stop = stop or not ok
        holm[k] = ok
    verdict = {}
    for k in ["L12+I1", "L12+I2"]:
        c1 = holm[k] and m[k]["dAUC"] > 0 and m[k]["dBrier"] <= 0
        c2 = allt["P_sub1_LORO_long"][k]["dAUC"] > 0 and allt["P_sub2_V5data_realtime_1990"][k]["dAUC"] > 0
        verdict[k] = {"tieu_chi_1": bool(c1), "tieu_chi_2": bool(c2), "DAT": bool(c1 and c2)}
    print("KẾT LUẬN:", json.dumps(verdict, ensure_ascii=False))
    json.dump({"tests": allt, "verdict": verdict}, open(os.path.join(HERE, "results", "v6_verdict.json"), "w"), indent=1, default=float, ensure_ascii=False)
    print(onset.to_string(index=False))


if __name__ == "__main__":
    main()
