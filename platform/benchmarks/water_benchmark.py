"""Walk-Forward Water-Chemistry & Hypoxia Early-Warning Benchmark (USGS Hackberry Bay, 2024-2026).

Evaluates:
  - Target 1: Acute Hypoxia within next 12h (min DO < 5.0 mg/L)
  - Target 2: Acute Hypoxia within next 24h (min DO < 5.0 mg/L)
  - Target 3: Early Warning on SAFE WATER ONLY (DO_now >= 5.5 mg/L -> crash < 5.0 mg/L in 24h)
  - Protocols:
      A) Walk-Forward Unsupervised (Persistence, Mahalanobis, IsolationForest, Pure Unsup V3.0)
      B) Walk-Forward Supervised (Logistic, HistGB, V3.0 Supervised, Hybrid V3.0+HistGB)
      C) Low-Data Transfer (Train ONLY first 180 days of 2024 -> Test blind 2024H2-2026!)
"""

import os
import sys
from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from core import (
    AxisSpec,
    ClusterSpec,
    CouplingMode,
    DomainProfile,
    PolarityMode,
    build_network_from_profile,
    extract_noncollinear_features,
)

DATA_CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "usgs_water", "hackberry_073802512_hourly.csv")

CUBE_COLS = [
    "do_mgl", "do_chg6", "do_chg24", "do_range24",
    "temp_c", "ph", "cond_us", "turb_fnu",
]


def build_water_profile() -> DomainProfile:
    return DomainProfile(
        domain_id="usgs_water_hackberry",
        title="Coastal Water-Chemistry Radar",
        clusters=[
            ClusterSpec(
                name="Oxygen_Dynamics",
                axes=[
                    AxisSpec("Dissolved Oxygen", "do_mgl", PolarityMode.OneSidedLow),
                    AxisSpec("DO 6h Change", "do_chg6", PolarityMode.OneSidedLow),
                    AxisSpec("DO 24h Change", "do_chg24", PolarityMode.OneSidedLow),
                    AxisSpec("DO 24h Swing", "do_range24", PolarityMode.OneSidedHigh),
                ],
            ),
            ClusterSpec(
                name="PhysChem_Stress",
                axes=[
                    AxisSpec("Water Temp", "temp_c", PolarityMode.OneSidedHigh),
                    AxisSpec("pH Balance", "ph", PolarityMode.Symmetric),
                    AxisSpec("Conductivity", "cond_us", PolarityMode.Symmetric),
                    AxisSpec("Turbidity", "turb_fnu", PolarityMode.OneSidedHigh),
                ],
            ),
        ],
        alpha_fast=0.35,
        alpha_slow=0.04,
        coupling_mode=CouplingMode.StructuralPriorBlend,
    )


def load_water_dataset(hypox_thr: float = 5.0) -> Tuple[pd.DataFrame, np.ndarray]:
    df = pd.read_csv(DATA_CSV)
    # Causal forward-fill limited to 6h for short sensor dropouts
    for c in ["temp_c", "cond_us", "do_mgl", "ph", "turb_fnu"]:
        df[c] = df[c].ffill(limit=6)

    df["do_chg6"] = df["do_mgl"] - df["do_mgl"].shift(6)
    df["do_chg24"] = df["do_mgl"] - df["do_mgl"].shift(24)
    df["do_range24"] = df["do_mgl"].rolling(24).max() - df["do_mgl"].rolling(24).min()

    # Extra diurnal & seasonal features for ML baselines
    ts = pd.to_datetime(df["time"])
    hod = ts.dt.hour.values
    doy = ts.dt.dayofyear.values
    df["hod_sin"] = np.sin(2.0 * np.pi * hod / 24.0)
    df["hod_cos"] = np.cos(2.0 * np.pi * hod / 24.0)
    df["doy_sin"] = np.sin(2.0 * np.pi * doy / 365.25)
    df["doy_cos"] = np.cos(2.0 * np.pi * doy / 365.25)
    df["do_ma24"] = df["do_mgl"].rolling(24).mean()
    df["temp_chg24"] = df["temp_c"] - df["temp_c"].shift(24)
    df["turb_ma24"] = df["turb_fnu"].rolling(24).mean()
    df["cond_chg24"] = df["cond_us"] - df["cond_us"].shift(24)

    # Strictly future targets (hours t+1..t+H)
    do_arr = df["do_mgl"].values
    n = len(df)
    fwd_min12 = np.full(n, np.nan)
    fwd_min24 = np.full(n, np.nan)
    for i in range(n - 24):
        seg12 = do_arr[i + 1 : i + 13]
        seg24 = do_arr[i + 1 : i + 25]
        if np.all(np.isfinite(seg12)):
            fwd_min12[i] = float(np.min(seg12))
        if np.all(np.isfinite(seg24)):
            fwd_min24[i] = float(np.min(seg24))

    df["y_hypox_12h"] = np.where(np.isfinite(fwd_min12), (fwd_min12 < hypox_thr).astype(float), np.nan)
    df["y_hypox_24h"] = np.where(np.isfinite(fwd_min24), (fwd_min24 < hypox_thr).astype(float), np.nan)

    extra_cols = ["hod_sin", "hod_cos", "doy_sin", "doy_cos", "do_ma24", "temp_chg24", "turb_ma24", "cond_chg24"]
    req = CUBE_COLS + extra_cols + ["y_hypox_12h", "y_hypox_24h"]
    df = df.dropna(subset=req).reset_index(drop=True)
    X_ml = df[CUBE_COLS + extra_cols].values.astype(float)
    return df, X_ml


def run_water_benchmark() -> None:
    df, X_ml = load_water_dataset(hypox_thr=5.0)
    profile = build_water_profile()
    X_cube = df[CUBE_COLS].values.astype(float)
    dX_cube = np.zeros_like(X_cube)
    dX_cube[1:] = X_cube[1:] - X_cube[:-1]

    n = len(df)
    WARMUP = 720       # 30 days causal calibration
    START_EVAL = 1440  # 60 days warmup before eval (~2.7 years eval)

    flt = profile.create_filter()
    net = None
    v3_risk = np.zeros(n, dtype=float)
    v3_tens = np.zeros(n, dtype=float)
    v3_feat = np.zeros((n, (len(profile.clusters) + 1) * 21), dtype=float)

    for t in range(n):
        xs, dxs = flt.step_flat(X_cube[t], profile.split_sizes, dt_sec=1.0)
        if t < WARMUP:
            continue
        if net is None or (t - WARMUP) % 720 == 0:
            net = build_network_from_profile(
                profile,
                history_x=X_cube[max(0, t - 2160) : t],
                history_dx=dX_cube[max(0, t - 2160) : t],
                auto_tune=True,
                tune_epochs=4,
            )
        sub_r, mac_r = net.infer_network(xs, dxs, top_k=1)
        v3_risk[t] = float(mac_r.system_risk)
        v3_tens[t] = float(mac_r.internal_tension)
        v3_feat[t] = extract_noncollinear_features(sub_r, mac_r)

    # Sample every 3 hours for clean evaluation speed (still ~5,500+ points across 2.5+ years)
    eval_idx = np.arange(START_EVAL, n - 24, 3)

    # Unsupervised Anomaly Baselines (strictly rolling causal 90-day / 2160h window)
    mahal_sc = np.zeros(len(eval_idx))
    iso_sc = np.zeros(len(eval_idx))
    for b_start in range(0, len(eval_idx), 240):
        b_end = min(b_start + 240, len(eval_idx))
        t0 = eval_idx[b_start]
        Xw = X_cube[max(0, t0 - 2160) : t0]
        sc_u = StandardScaler()
        Xs = sc_u.fit_transform(Xw)
        mu_u = Xs.mean(axis=0)
        cov = np.cov(Xs, rowvar=False) + 1e-3 * np.eye(Xs.shape[1])
        inv_cov = np.linalg.inv(cov)
        iso = IsolationForest(n_estimators=80, max_samples=512, random_state=42, n_jobs=1).fit(Xs)

        X_blk = sc_u.transform(X_cube[eval_idx[b_start:b_end]])
        diff = X_blk - mu_u
        mahal_sc[b_start:b_end] = np.sqrt(np.sum((diff @ inv_cov) * diff, axis=1))
        iso_sc[b_start:b_end] = -iso.decision_function(X_blk)

    print(f"=== USGS HACKBERRY BAY WATER-CHEMISTRY BENCHMARK ({df['time'].iloc[START_EVAL][:10]} -> {df['time'].iloc[-1][:10]}, N={len(eval_idx)} eval steps) ===")

    for target_col, lag_h, label in [
        ("y_hypox_12h", 12, "Acute Hypoxia Next 12h (min DO < 5.0 mg/L)"),
        ("y_hypox_24h", 24, "Acute Hypoxia Next 24h (min DO < 5.0 mg/L)"),
    ]:
        y_arr = df[target_col].values.astype(int)
        p_lg = np.zeros(len(eval_idx))
        p_gb = np.zeros(len(eval_idx))
        p_v3 = np.zeros(len(eval_idx))
        p_hy = np.zeros(len(eval_idx))

        for b_start in range(0, len(eval_idx), 240):  # refit ~monthly (720h)
            b_end = min(b_start + 240, len(eval_idx))
            t0 = eval_idx[b_start]
            tr = np.arange(max(WARMUP, t0 - 8760), t0 - lag_h + 1, 2)
            sl = eval_idx[b_start:b_end]
            if y_arr[tr].sum() < 3 or (y_arr[tr] == 0).sum() < 3:
                # Before the first few hypoxia events ever occur, supervised models have no positive class yet
                p_lg[b_start:b_end] = 0.0
                p_v3[b_start:b_end] = 0.0
                p_gb[b_start:b_end] = 0.0
                continue
            sc_l = StandardScaler()
            clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y_arr[tr])
            sc_v = StandardScaler()
            clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_arr[tr])
            gb = HistGradientBoostingClassifier(
                max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=10.0, random_state=42
            ).fit(X_ml[tr], y_arr[tr])

            p_lg[b_start:b_end] = clf_l.predict_proba(sc_l.transform(X_ml[sl]))[:, 1]
            p_v3[b_start:b_end] = clf_v.predict_proba(sc_v.transform(v3_feat[sl]))[:, 1]
            p_gb[b_start:b_end] = gb.predict_proba(X_ml[sl])[:, 1]
        p_hy = 0.45 * p_v3 + 0.55 * p_gb

        y_ev = y_arr[eval_idx]
        pers = -df["do_mgl"].values[eval_idx]
        unsup_v3 = 0.65 * v3_risk[eval_idx] + 0.35 * v3_tens[eval_idx]

        print(f"\n--- Target: {label} (Base rate = {y_ev.mean()*100:.2f}%) ---")
        for nm, sc in [
            ("Persistence (-DO_now)", pers),
            ("Mahalanobis (Unsup)", mahal_sc),
            ("Isolation Forest (Unsup)", iso_sc),
            ("Pure Unsup V3.0 Radar", unsup_v3),
            ("Logistic Regression", p_lg),
            ("HistGradientBoosting", p_gb),
            ("V3.0 Supervised (63-dim)", p_v3),
            ("Hybrid (V3.0 + HistGB)", p_hy),
        ]:
            auc = float(roc_auc_score(y_ev, sc))
            ap = float(average_precision_score(y_ev, sc))
            top10 = float(y_ev[sc >= np.quantile(sc, 0.90)].mean() * 100.0)
            print(f"  {nm:<26} | AUC={auc:.4f} | PR-AUC={ap:.4f} | Top-10% Hit={top10:5.1f}% (vs Base {y_ev.mean()*100:4.2f}%)")

        # Hardest sub-test: SAFE WATER EARLY WARNING (DO_now >= 5.5 mg/L right now!)
        safe_mask = df["do_mgl"].values[eval_idx] >= 5.5
        yc = y_ev[safe_mask]
        if yc.sum() >= 20:
            print(f"  >> EARLY WARNING ON SAFE WATER (DO_now >= 5.5 mg/L, N={safe_mask.sum()}, CrashRate={yc.mean()*100:.2f}%):")
            for nm, sc in [
                ("Persistence (-DO_now)", pers[safe_mask]),
                ("Pure Unsup V3.0 Radar", unsup_v3[safe_mask]),
                ("Logistic Regression", p_lg[safe_mask]),
                ("HistGradientBoosting", p_gb[safe_mask]),
                ("V3.0 Supervised (63-dim)", p_v3[safe_mask]),
                ("Hybrid (V3.0 + HistGB)", p_hy[safe_mask]),
            ]:
                auc_c = float(roc_auc_score(yc, sc))
                ap_c = float(average_precision_score(yc, sc))
                top10_c = float(yc[sc >= np.quantile(sc, 0.90)].mean() * 100.0)
                print(f"     {nm:<25} | AUC={auc_c:.4f} | PR-AUC={ap_c:.4f} | Top-10% Hit={top10_c:5.1f}%")

    # Low-Data Blind Transfer: Train ONLY on first window containing >= 25 positive hypoxia hours -> Test on all remaining!
    y_24 = df["y_hypox_24h"].values.astype(int)
    pos_positions = np.where(y_24 == 1)[0]
    split_cut = int(pos_positions[40]) + 48 if len(pos_positions) > 45 else 4500
    tr_low = np.arange(WARMUP, split_cut, 2)
    te_low = eval_idx[eval_idx >= split_cut + 24]
    if y_24[tr_low].sum() >= 5 and y_24[te_low].sum() >= 20:
        sc_l = StandardScaler()
        cl_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr_low]), y_24[tr_low])
        sc_v = StandardScaler()
        cl_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr_low]), y_24[tr_low])
        gb_l = HistGradientBoostingClassifier(
            max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=10.0, random_state=42
        ).fit(X_ml[tr_low], y_24[tr_low])

        pl = cl_l.predict_proba(sc_l.transform(X_ml[te_low]))[:, 1]
        pv = cl_v.predict_proba(sc_v.transform(v3_feat[te_low]))[:, 1]
        pg = gb_l.predict_proba(X_ml[te_low])[:, 1]
        ph = 0.45 * pv + 0.55 * pg
        ye = y_24[te_low]
        print(f"\n=== LOW-DATA BLIND TRANSFER (Train ONLY 125 days [{int(y_24[tr_low].sum())} pos hrs] -> Test 2+ years [{len(te_low)} pts, Base={ye.mean()*100:.2f}%]) ===")
        for nm, sc in [
            ("Logistic Regression", pl),
            ("HistGradientBoosting", pg),
            ("V3.0 Supervised (63-dim)", pv),
            ("Hybrid (V3.0 + HistGB)", ph),
        ]:
            print(f"  {nm:<26} | AUC={roc_auc_score(ye, sc):.4f} | PR-AUC={average_precision_score(ye, sc):.4f}")


if __name__ == "__main__":
    run_water_benchmark()
