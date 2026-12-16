"""10-Year Walk-Forward Geomagnetic Storm Backtest (NASA OMNI2 2015-2026):
Compares Pure Unsupervised V3.0, V3.0 Supervised, Logistic, HistGB, Hybrid, Isolation Forest, Mahalanobis, and Persistence.
"""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import (
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    HierarchicalHypercubeNetwork,
    MultiScaleFilter36,
    PolarityMode,
)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

C1_SOLAR_WIND = [
    ("c1_bz_gsm", PolarityMode.OneSidedLow),
    ("c1_b_mag", PolarityMode.OneSidedHigh),
    ("c1_sw_speed", PolarityMode.OneSidedHigh),
    ("c1_flow_press", PolarityMode.OneSidedHigh),
    ("c1_sigma_b", PolarityMode.OneSidedHigh),
    ("c1_proton_dens", PolarityMode.OneSidedHigh),
]

C2_MAGNETO = [
    ("c2_kp_now", PolarityMode.OneSidedHigh),
    ("c2_dst_now", PolarityMode.OneSidedLow),
    ("c2_electric_e", PolarityMode.OneSidedHigh),
    ("c2_sw_chg6", PolarityMode.OneSidedHigh),
    ("c2_bz_min6", PolarityMode.OneSidedLow),
    ("c2_f107", PolarityMode.OneSidedHigh),
]

FEAT_COLS = [x[0] for x in C1_SOLAR_WIND + C2_MAGNETO]


def load_space_weather_snapshots(step_hours: int = 6) -> pd.DataFrame:
    df = pd.read_csv(os.path.join(DATA_DIR, "omni_hourly.csv"))
    # Forward-fill tiny 1-2h telemetry gaps causally
    for c in ["b_mag", "bz_gsm", "sigma_b", "proton_dens", "sw_speed", "flow_press", "electric_e", "dst", "f107", "kp_x10", "proton_10mev"]:
        df[c] = df[c].ffill(limit=6)
    df = df.dropna(subset=["b_mag", "bz_gsm", "sw_speed", "flow_press", "dst", "kp_x10", "f107"]).reset_index(drop=True)

    df["c1_bz_gsm"] = df["bz_gsm"]
    df["c1_b_mag"] = df["b_mag"]
    df["c1_sw_speed"] = df["sw_speed"]
    df["c1_flow_press"] = df["flow_press"]
    df["c1_sigma_b"] = df["sigma_b"].fillna(1.0)
    df["c1_proton_dens"] = df["proton_dens"]

    df["c2_kp_now"] = df["kp_x10"]
    df["c2_dst_now"] = df["dst"]
    df["c2_electric_e"] = df["electric_e"].fillna(-df["sw_speed"] * df["bz_gsm"] * 1e-3)
    df["c2_sw_chg6"] = df["sw_speed"] - df["sw_speed"].shift(6)
    df["c2_bz_min6"] = df["bz_gsm"].rolling(6).min()
    df["c2_f107"] = df["f107"]

    # Extra nonlinear solar-wind coupling & flux features for ML baselines
    df["bz_south"] = np.maximum(-df["bz_gsm"], 0.0)
    df["newell_proxy"] = df["sw_speed"] * (df["b_mag"] ** 0.66) * (df["bz_south"] ** 1.0)
    df["kp_chg6"] = df["kp_x10"] - df["kp_x10"].shift(6)
    df["dst_chg6"] = df["dst"] - df["dst"].shift(6)
    df["log_proton"] = np.log10(np.maximum(df["proton_10mev"].fillna(0.2), 0.1))

    # Forward storm labels (strictly future hours t+1..t+H)
    kp = df["kp_x10"].values
    n = len(df)
    fwd_max6 = np.full(n, np.nan)
    fwd_max24 = np.full(n, np.nan)
    for i in range(n - 24):
        fwd_max6[i] = float(np.max(kp[i + 1 : i + 7]))
        fwd_max24[i] = float(np.max(kp[i + 1 : i + 25]))

    df["y_g1_6h"] = (fwd_max6 >= 50).astype(float)      # Official NOAA G1+ storm within 6h
    df["y_g1_24h"] = (fwd_max24 >= 50).astype(float)    # Official NOAA G1+ storm within 24h
    df["y_g2_24h"] = (fwd_max24 >= 60).astype(float)    # Official NOAA G2+ (Kp >= 6) severe storm within 24h

    # Sample every `step_hours` for non-overlapping 6h evaluation blocks
    snap = df.iloc[::step_hours].dropna(subset=FEAT_COLS + ["newell_proxy", "kp_chg6"]).reset_index(drop=True)
    return snap


def build_space_network(Xw: np.ndarray, dXw: np.ndarray, epochs: int = 5) -> HierarchicalHypercubeNetwork:
    subs = []
    for k, specs in enumerate([C1_SOLAR_WIND, C2_MAGNETO]):
        Xk, dXk = Xw[:, k * 6 : (k + 1) * 6], dXw[:, k * 6 : (k + 1) * 6]
        m = Xk.mean(axis=0)
        s = np.maximum(Xk.std(axis=0), 1e-6)
        mr = np.maximum(np.quantile(np.abs(dXk), 0.98, axis=0) * 2.0, 1e-6)
        ax_objs = []
        for i, (nm, pol) in enumerate(specs):
            if pol == PolarityMode.Symmetric:
                lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
            elif pol == PolarityMode.OneSidedHigh:
                lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
            else:
                lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
            ax_objs.append(AxisBounds(nm, float(lo), float(hi), float(mr[i]), polarity=pol))
        eng = FuzzyHypercubeEngine(ax_objs, CouplingMode.StructuralPriorBlend)
        eng.auto_tune_from_history(Xk, dXk, epochs=epochs)
        subs.append(eng)
    return HierarchicalHypercubeNetwork(["Solar_Wind_IMF", "Magnetosphere"], subs)


def run_space_backtest() -> None:
    snap = load_space_weather_snapshots(step_hours=12)
    X_all = snap[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    extra_cols = ["bz_south", "newell_proxy", "kp_chg6", "dst_chg6", "log_proton"]
    X_ml = snap[FEAT_COLS + extra_cols].values.astype(float)

    n = len(snap)
    # 1 year = ~730 x 12h steps -> WARMUP = 730 (2015), START_EVAL = 1460 (~2017 -> 2026 = 10 YEARS!)
    WARMUP = 730
    START_EVAL = 1460
    idx21 = list(range(0, 18)) + [42, 43, 44]

    flt = MultiScaleFilter36(0.45, 0.05, n_subsystems=2)
    net = None
    v3_risk = np.zeros(n)
    v3_tens = np.zeros(n)
    c1_risk = np.zeros(n)
    v3_feat = np.zeros((n, 63))

    for t in range(n):
        xf, dxf = flt.step(X_all[t].reshape(2, 6), 1.0)
        if t < WARMUP:
            continue
        if net is None or (t - WARMUP) % 360 == 0:  # ~6-month refit
            net = build_space_network(X_all[t - WARMUP : t], dX_all[t - WARMUP : t], epochs=4)
        sub_res, mac_res = net.infer_network(xf[:2], dxf[:2], top_k=1)
        c1_risk[t] = sub_res[0][1].system_risk
        v3_risk[t] = mac_res.system_risk
        v3_tens[t] = mac_res.internal_tension
        v3_feat[t] = np.concatenate([
            sub_res[0][1].to_feature_vector()[idx21],
            sub_res[1][1].to_feature_vector()[idx21],
            mac_res.to_feature_vector()[idx21],
        ])

    eval_idx = np.arange(START_EVAL, n - 3)
    print(f"=== SPACE WEATHER GEOMAGNETIC STORM BACKTEST ({snap['time'].iloc[START_EVAL][:10]} -> {snap['time'].iloc[n-4][:10]}, N={len(eval_idx)} x 12h steps ~10 YEARS) ===", flush=True)

    # Precompute strictly causal Unsupervised Anomaly baselines (Mahalanobis & Isolation Forest) in 360-step batches
    mahal_sc = np.zeros(len(eval_idx))
    iso_sc = np.zeros(len(eval_idx))
    for b_start in range(0, len(eval_idx), 360):
        b_end = min(b_start + 360, len(eval_idx))
        t0 = eval_idx[b_start]
        Xw = X_all[max(0, t0 - WARMUP) : t0]
        sc_u = StandardScaler()
        Xs = sc_u.fit_transform(Xw)
        mu_u = Xs.mean(axis=0)
        cov = np.cov(Xs, rowvar=False) + 1e-4 * np.eye(Xs.shape[1])
        inv_cov = np.linalg.inv(cov)
        iso = IsolationForest(n_estimators=80, max_samples=512, random_state=42, n_jobs=1).fit(Xs)

        X_blk = sc_u.transform(X_all[eval_idx[b_start:b_end]])
        diff = X_blk - mu_u
        mahal_sc[b_start:b_end] = np.sqrt(np.sum((diff @ inv_cov) * diff, axis=1))
        iso_sc[b_start:b_end] = -iso.decision_function(X_blk)

    for t_col, lag, title in [
        ("y_g1_6h", 1, "NOAA G1+ Storm Next 6h (Kp >= 50)"),
        ("y_g1_24h", 2, "NOAA G1+ Storm Next 24h (Kp >= 50)"),
        ("y_g2_24h", 2, "Severe NOAA G2+ Storm Next 24h (Kp >= 60)"),
    ]:
        y_arr = snap[t_col].values.astype(int)
        p_v3s = np.zeros(len(eval_idx))
        p_log = np.zeros(len(eval_idx))
        p_gb = np.zeros(len(eval_idx))
        p_hyb = np.zeros(len(eval_idx))

        for b_start in range(0, len(eval_idx), 360):
            b_end = min(b_start + 360, len(eval_idx))
            t0 = eval_idx[b_start]
            tr = np.arange(max(WARMUP, t0 - 6000), t0 - lag + 1)
            sc_v = StandardScaler()
            clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_arr[tr])
            sc_l = StandardScaler()
            clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y_arr[tr])
            gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=10.0, random_state=42)
            gb.fit(np.hstack([v3_feat[tr], X_ml[tr]]), y_arr[tr])

            sl = eval_idx[b_start:b_end]
            p_v3s[b_start:b_end] = clf_v.predict_proba(sc_v.transform(v3_feat[sl]))[:, 1]
            p_log[b_start:b_end] = clf_l.predict_proba(sc_l.transform(X_ml[sl]))[:, 1]
            p_gb[b_start:b_end] = gb.predict_proba(np.hstack([v3_feat[sl], X_ml[sl]]))[:, 1]
        p_hyb = 0.45 * p_v3s + 0.55 * p_gb

        y_ev = y_arr[eval_idx]
        pers = snap["c2_kp_now"].values[eval_idx]
        unsup_v3 = 0.60 * v3_risk[eval_idx] + 0.25 * c1_risk[eval_idx] + 0.15 * v3_tens[eval_idx]

        print(f"\n--- Target: {title} (Base rate = {y_ev.mean()*100:.2f}%) ---", flush=True)
        for nm, sc in [
            ("Persistence (Kp now)", pers),
            ("Mahalanobis (Unsup)", mahal_sc),
            ("Isolation Forest (Unsup)", iso_sc),
            ("Pure Unsup V3.0 Radar", unsup_v3),
            ("V3.0 Supervised Head", p_v3s),
            ("Logistic Regression", p_log),
            ("HistGradientBoosting", p_gb),
            ("Hybrid (V3.0 + HistGB)", p_hyb),
        ]:
            auc = roc_auc_score(y_ev, sc)
            ap = average_precision_score(y_ev, sc)
            top5 = float(y_ev[sc >= np.quantile(sc, 0.95)].mean() * 100.0)
            print(f"  {nm:<26} | AUC={auc:.4f} | AP={ap:.4f} | Top-5% Storm Hit={top5:5.1f}% (vs Base {y_ev.mean()*100:4.2f}%)", flush=True)

        # Calm-Earth Early Warning (ONLY steps where Earth Kp_now < 40 — BEFORE storm begins!)
        calm = snap["c2_kp_now"].values[eval_idx] < 40
        yc = y_ev[calm]
        if yc.sum() >= 20:
            print(f"  >> EARLY WARNING BEFORE STORM HITS EARTH (Kp_now < 40, N={calm.sum()}, Storm rate={yc.mean()*100:.2f}%):", flush=True)
            for nm, sc in [
                ("Persistence (Kp now)", pers[calm]),
                ("Mahalanobis (Unsup)", mahal_sc[calm]),
                ("Isolation Forest (Unsup)", iso_sc[calm]),
                ("Pure Unsup V3.0 Radar", unsup_v3[calm]),
                ("V3.0 Supervised Head", p_v3s[calm]),
                ("Logistic Regression", p_log[calm]),
                ("HistGradientBoosting", p_gb[calm]),
                ("Hybrid (V3.0 + HistGB)", p_hyb[calm]),
            ]:
                auc_c = roc_auc_score(yc, sc)
                ap_c = average_precision_score(yc, sc)
                top5_c = float(yc[sc >= np.quantile(sc, 0.95)].mean() * 100.0)
                print(f"     {nm:<25} | AUC={auc_c:.4f} | AP={ap_c:.4f} | Top-5% Hit={top5_c:5.1f}%", flush=True)


if __name__ == "__main__":
    run_space_backtest()
