"""Chạy V7 đúng theo PREREGISTRATION_V7.md.   python run_v7.py"""
import json
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, average_precision_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from v5.evaluate import block_bootstrap_auc_diff, recession_blocks
from v6_features import add_l12, load_monthly, L12_COLS
from v7_cube import add_cube, smoothed_risk, CUBE_D, HEX_D, AXIS_NAMES, PHASE_NAME

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = {"B1_Curve": ["spread", "curve_min18"], "L12": L12_COLS, "Cube": ["cube_risk", "cube_speed6"],
          "Hex": ["hex_risk"], "L12+Cube": L12_COLS + ["cube_risk", "cube_speed6"]}


def build(curve):
    return add_cube(add_l12(load_monthly(curve)))


def _fit(X, y):
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000)).fit(X, y)


def _with_risk(df, tr_idx):
    """Ước lượng cube_risk / hex_risk chỉ từ tập huấn luyện, gán cho mọi hàng."""
    d = df.copy()
    y = d["y"].values.astype(float)
    mask = np.zeros(len(d), bool)
    mask[tr_idx] = True
    yc = np.where(mask, y, np.nan)
    rc = smoothed_risk(d["cell"].values, yc, CUBE_D)
    rh = smoothed_risk(d["hex6"].values.astype(float), yc, HEX_D)
    d["cube_risk"] = [rc[int(c)] if np.isfinite(c) else np.nan for c in d["cell"]]
    d["hex_risk"] = rh[d["hex6"].values]
    return d


def realtime(df, start, lag=24, refit=12):
    out = df[["ym", "y", "in_rec"]].copy()
    for k in MODELS:
        out[k] = np.nan
    fitted, last, dd = {}, -10 ** 9, None
    for t in df.index[df["ym"] >= start]:
        if t - last >= refit:
            last = t
            tr = df.index[(df.index <= t - lag) & df["y"].notna() & (df["in_rec"] == 0)]
            dd = _with_risk(df, tr.values)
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
    for _, lo, hi in recession_blocks(df):
        m = valid.copy()
        m.iloc[max(0, lo - buffer): hi + buffer + 1] = False
        tr = m[m].index.values
        dd = _with_risk(df, tr)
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
             "Brier": brier_score_loss(y, ev[k]), "N": len(ev), "pos": int(y.sum()), "from": ev.ym.iloc[0], "to": ev.ym.iloc[-1]} for k in MODELS]
    tests = {}
    for a, b in [("L12+Cube", "L12"), ("Cube", "Hex"), ("Cube", "B1_Curve")]:
        d, p, ci = block_bootstrap_auc_diff(y, ev[a].values, ev[b].values, block=24, n_boot=2000, seed=7)
        tests[f"{a}_vs_{b}"] = {"dAUC": d, "p_one_sided": p, "CI95": ci, "dBrier": brier_score_loss(y, ev[a]) - brier_score_loss(y, ev[b])}
    return pd.DataFrame(rows), tests


def descriptive(df):
    """Bảng tỷ lệ suy thoái theo pha từng trục + quỹ đạo 24 tháng trước mỗi đỉnh."""
    ev = df[df["y"].notna() & (df["in_rec"] == 0) & df["cell"].notna()]
    tabs = []
    for a in AXIS_NAMES:
        g = ev.groupby(f"p_{a}")["y"].agg(["mean", "count"]).reset_index()
        g["axis"] = a
        g["phase"] = [PHASE_NAME[int(p)] for p in g[f"p_{a}"]]
        tabs.append(g[["axis", "phase", "mean", "count"]])
    traj = {}
    for s in np.where(df["rec_start"].values)[0]:
        w = df.iloc[max(0, s - 24): s + 1]
        traj[df.ym.iloc[s]] = w[[f"p_{a}" for a in AXIS_NAMES]].values.tolist()
    return pd.concat(tabs), traj


def plot_traj(traj, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(9, 8))
    ax = fig.add_subplot(111, projection="3d")
    cmap = plt.get_cmap("tab10")
    for i, (k, pts) in enumerate(traj.items()):
        P = np.array([p for p in pts if np.all(np.isfinite(p))], float)
        if len(P) == 0:
            continue
        J = P + np.random.default_rng(i).normal(0, 0.06, P.shape)
        ax.plot(J[:, 0], J[:, 1], J[:, 2], "-", color=cmap(i % 10), alpha=0.6, lw=1.2)
        ax.scatter(*J[-1], color=cmap(i % 10), s=60, marker="X", label=f"đỉnh {k}")
    for f, lab in [(ax.set_xticks, None), (ax.set_yticks, None), (ax.set_zticks, None)]:
        f(range(4))
    short = ["T.âm", "T.dương↑", "Th.dương", "T.âm↓"]
    ax.set_xticklabels(short, fontsize=7)
    ax.set_yticklabels(short, fontsize=7)
    ax.set_zticklabels(short, fontsize=7)
    ax.set_xlabel("Địa (kinh tế thực)")
    ax.set_ylabel("Nhân (tín dụng, giá)")
    ax.set_zlabel("Thiên (tiền tệ)")
    ax.set_title("Quỹ đạo 24 tháng trước mỗi cuộc suy thoái trong khối Tam Tài 4×4×4\n(Thái âm → Thiếu dương → Thái dương → Thiếu âm)", fontsize=10)
    ax.legend(fontsize=7, loc="upper left")
    plt.tight_layout()
    plt.savefig(path, dpi=140)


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
    tab.to_csv(os.path.join(HERE, "results", "v7_scores.csv"), index=False)
    pd.set_option("display.width", 200)
    print(tab.round(4).to_string(index=False))
    print(json.dumps(allt, indent=1, default=float))
    m = allt["P_main_realtime_1972"]
    keys = {"H7a": "L12+Cube_vs_L12", "H7b": "Cube_vs_Hex"}
    ps = sorted(keys.items(), key=lambda kv: m[kv[1]]["p_one_sided"])
    holm, stop = {}, False
    for j, (h, k) in enumerate(ps):
        ok = (not stop) and m[k]["p_one_sided"] < 0.05 / (2 - j)
        stop = stop or not ok
        holm[h] = ok
    verdict = {}
    for h, k in keys.items():
        c1 = holm[h] and m[k]["dAUC"] > 0 and m[k]["dBrier"] <= 0
        c2 = allt["P_sub1_LORO_long"][k]["dAUC"] > 0 and allt["P_sub2_V5data_realtime_1990"][k]["dAUC"] > 0
        verdict[h] = {"tieu_chi_1": bool(c1), "tieu_chi_2": bool(c2), "DAT": bool(c1 and c2)}
    print("KẾT LUẬN:", json.dumps(verdict, ensure_ascii=False))
    json.dump({"tests": allt, "verdict": verdict}, open(os.path.join(HERE, "results", "v7_verdict.json"), "w"), indent=1, default=float, ensure_ascii=False)
    phase_tab, traj = descriptive(long_df)
    phase_tab.to_csv(os.path.join(HERE, "results", "v7_phase_rates.csv"), index=False)
    json.dump(traj, open(os.path.join(HERE, "results", "v7_trajectories.json"), "w"), default=float)
    print(phase_tab.round(3).to_string(index=False))
    plot_traj(traj, os.path.join(HERE, "results", "trajectories_3d.png"))


if __name__ == "__main__":
    main()
