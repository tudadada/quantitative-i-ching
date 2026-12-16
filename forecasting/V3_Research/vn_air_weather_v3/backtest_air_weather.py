"""Walk-Forward Backtest of V3.0 Atmospheric & Air-Quality Radar for Hanoi & HCMC (2022-2026)."""

import os
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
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

C1_SPECS = [
    ("c1_pm25", PolarityMode.OneSidedHigh),
    ("c1_pm25_24m", PolarityMode.OneSidedHigh),
    ("c1_pm25_chg24", PolarityMode.OneSidedHigh),
    ("c1_no2", PolarityMode.OneSidedHigh),
    ("c1_co", PolarityMode.OneSidedHigh),
    ("c1_pm10_ratio", PolarityMode.Symmetric),
]

C2_SPECS = [
    ("c2_wind10", PolarityMode.OneSidedLow),
    ("c2_wind_shear", PolarityMode.OneSidedHigh),
    ("c2_dew_spread", PolarityMode.OneSidedLow),
    ("c2_press_chg24", PolarityMode.Symmetric),
    ("c2_rain24", PolarityMode.OneSidedLow),
    ("c2_vpd", PolarityMode.OneSidedLow),
]

FEAT_COLS = [x[0] for x in C1_SPECS + C2_SPECS]


def build_daily_snapshots(city_key: str, pm_thr: float) -> pd.DataFrame:
    """Create strictly causal 08:00 daily snapshots from hourly Open-Meteo observations."""
    df = pd.read_csv(os.path.join(DATA_DIR, f"{city_key}_hourly_full.csv"))
    df = df[df["time"] <= "2026-11-26T18:00"].dropna(subset=["pm2_5", "temperature_2m", "wind_speed_10m"]).reset_index(drop=True)

    # Hourly causal rolling stats BEFORE slicing 08:00 snapshots
    df["c1_pm25"] = df["pm2_5"]
    df["c1_pm25_24m"] = df["pm2_5"].rolling(24).mean()
    df["c1_pm25_chg24"] = df["pm2_5"] - df["pm2_5"].shift(24)
    df["c1_no2"] = df["nitrogen_dioxide"].rolling(6).mean()
    df["c1_co"] = df["carbon_monoxide"].rolling(6).mean()
    df["c1_pm10_ratio"] = df["pm10"] / np.maximum(df["pm2_5"], 1.0)

    df["c2_wind10"] = df["wind_speed_10m"].rolling(6).mean()
    df["c2_wind_shear"] = (df["wind_speed_100m"] - df["wind_speed_10m"]).rolling(6).mean()
    df["c2_dew_spread"] = (df["temperature_2m"] - df["dew_point_2m"]).rolling(6).mean()
    df["c2_press_chg24"] = df["surface_pressure"] - df["surface_pressure"].shift(24)
    df["c2_rain24"] = df["precipitation"].rolling(24).sum()
    df["c2_vpd"] = df["vapour_pressure_deficit"].rolling(6).mean()

    # Extra seasonal/time & meteorology features for ML baselines
    dt = pd.to_datetime(df["time"])
    doy = dt.dt.dayofyear.values
    df["doy_sin"] = np.sin(2.0 * np.pi * doy / 365.25)
    df["doy_cos"] = np.cos(2.0 * np.pi * doy / 365.25)
    df["temp_24m"] = df["temperature_2m"].rolling(24).mean()
    df["rh_24m"] = df["relative_humidity_2m"].rolling(24).mean()
    df["cloud_6m"] = df["cloud_cover"].rolling(6).mean()
    df["press_lvl"] = df["surface_pressure"]

    # Future 24h / 48h / 72h ground-truth targets (ONLY for evaluation & past training)
    pm_s = df["pm2_5"].values
    rain_s = df["precipitation"].values
    n = len(df)
    fwd_pm_24 = np.full(n, np.nan)
    fwd_pm_72max = np.full(n, np.nan)
    fwd_rain_24 = np.full(n, np.nan)
    for i in range(n - 72):
        fwd_pm_24[i] = float(np.mean(pm_s[i + 1 : i + 25]))
        fwd_pm_72max[i] = float(np.max([np.mean(pm_s[i + 1 : i + 25]), np.mean(pm_s[i + 25 : i + 49]), np.mean(pm_s[i + 49 : i + 73])]))
        fwd_rain_24[i] = float(np.sum(rain_s[i + 1 : i + 25]))

    df["fwd_pm_24"] = fwd_pm_24
    df["fwd_pm_72max"] = fwd_pm_72max
    df["fwd_rain_24"] = fwd_rain_24
    df["y_pm24"] = (df["fwd_pm_24"] >= pm_thr).astype(float)
    df["y_pm72"] = (df["fwd_pm_72max"] >= pm_thr).astype(float)
    df["y_rain24"] = (df["fwd_rain_24"] >= 5.0).astype(float)

    # Slice 08:00 AM daily snapshots
    daily = df[df["time"].str.endswith("T08:00")].dropna(subset=FEAT_COLS + ["temp_24m"]).reset_index(drop=True)
    return daily


def build_air_network(Xw: np.ndarray, dXw: np.ndarray, epochs: int = 6) -> HierarchicalHypercubeNetwork:
    subs = []
    for k, specs in enumerate([C1_SPECS, C2_SPECS]):
        Xk = Xw[:, k * 6 : (k + 1) * 6]
        dXk = dXw[:, k * 6 : (k + 1) * 6]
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
    return HierarchicalHypercubeNetwork(["Pollutant_Accum", "Atmosphere_Trap"], subs)


def evaluate_city(city_key: str, city_name: str, pm_thr: float) -> None:
    daily = build_daily_snapshots(city_key, pm_thr)
    X_all = daily[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    extra_cols = ["doy_sin", "doy_cos", "temp_24m", "rh_24m", "cloud_6m", "press_lvl"]
    X_ml_raw = daily[FEAT_COLS + extra_cols].values.astype(float)

    n = len(daily)
    WARMUP = 240
    START_EVAL = 365

    # Step 1: Strictly causal walk-forward V3.0 Network extraction
    flt = MultiScaleFilter36(0.35, 0.04, n_subsystems=2)
    net = None
    v3_risk = np.zeros(n)
    v3_tens = np.zeros(n)
    c1_risk = np.zeros(n)
    c2_risk = np.zeros(n)
    v3_feat = np.zeros((n, 2 * 21 + 21))  # compact 21 dims per sub + 21 macro = 63 dims
    idx21 = list(range(0, 18)) + [42, 43, 44]

    for t in range(n):
        xf, dxf = flt.step(X_all[t].reshape(2, 6), 1.0)
        if t < WARMUP:
            continue
        if net is None or (t - WARMUP) % 60 == 0:
            net = build_air_network(X_all[t - WARMUP : t], dX_all[t - WARMUP : t], epochs=6)
        sub_res, mac_res = net.infer_network(xf[:2], dxf[:2], top_k=1)
        c1_risk[t] = sub_res[0][1].system_risk
        c2_risk[t] = sub_res[1][1].system_risk
        v3_risk[t] = mac_res.system_risk
        v3_tens[t] = mac_res.internal_tension
        v3_feat[t] = np.concatenate([
            sub_res[0][1].to_feature_vector()[idx21],
            sub_res[1][1].to_feature_vector()[idx21],
            mac_res.to_feature_vector()[idx21],
        ])

    eval_idx = np.arange(START_EVAL, n - 4)
    print(f"\n==================== {city_name.upper()} (PM2.5 Thr >= {pm_thr:.1f} ug/m3, {daily['time'].iloc[START_EVAL][:10]} -> {daily['time'].iloc[n-5][:10]}, N={len(eval_idx)} days) ====================", flush=True)

    for target_col, horizon_lag, t_label in [
        ("y_pm24", 1, "Next 24h Mean PM2.5 >= Thr"),
        ("y_pm72", 3, "Next 24-72h Max Daily PM2.5 >= Thr"),
        ("y_rain24", 1, "Next 24h Heavy Rain >= 5.0mm"),
    ]:
        y_arr = daily[target_col].values.astype(int)
        p_v3s = np.zeros(len(eval_idx))
        p_log = np.zeros(len(eval_idx))
        p_gb = np.zeros(len(eval_idx))
        p_hyb = np.zeros(len(eval_idx))

        sc_v = clf_v = sc_l = clf_l = gb = None
        last_fit = -999
        for k, t in enumerate(eval_idx):
            if clf_v is None or (k - last_fit) >= 30:
                last_fit = k
                tr = np.arange(WARMUP, t - horizon_lag + 1)
                sc_v = StandardScaler()
                clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_arr[tr])
                sc_l = StandardScaler()
                clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml_raw[tr]), y_arr[tr])
                gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=5.0, random_state=42)
                gb.fit(np.hstack([v3_feat[tr], X_ml_raw[tr]]), y_arr[tr])

            p_v3s[k] = float(clf_v.predict_proba(sc_v.transform(v3_feat[t : t + 1]))[0, 1])
            p_log[k] = float(clf_l.predict_proba(sc_l.transform(X_ml_raw[t : t + 1]))[0, 1])
            p_gb[k] = float(gb.predict_proba(np.hstack([v3_feat[t : t + 1], X_ml_raw[t : t + 1]]))[0, 1])
            p_hyb[k] = 0.45 * p_v3s[k] + 0.55 * p_gb[k]

        y_ev = y_arr[eval_idx]
        pers = daily["c1_pm25_24m"].values[eval_idx] if "pm" in target_col else daily["c2_rain24"].values[eval_idx]
        unsup_v3 = 0.65 * v3_risk[eval_idx] + 0.35 * c2_risk[eval_idx]

        print(f"\n--- Target: {t_label} (Positive rate = {y_ev.mean()*100:.1f}%) ---", flush=True)
        for nm, sc in [
            ("Persistence (Today=Tmrw)", pers),
            ("Pure Unsup V3.0 Radar", unsup_v3),
            ("V3.0 Supervised Head", p_v3s),
            ("Logistic Regression", p_log),
            ("HistGradientBoosting", p_gb),
            ("Hybrid (V3.0 + HistGB)", p_hyb),
        ]:
            auc = roc_auc_score(y_ev, sc)
            ap = average_precision_score(y_ev, sc)
            # Hit rate at Top-20% highest alert days vs base rate
            top_m = sc >= np.quantile(sc, 0.80)
            prec_top20 = float(y_ev[top_m].mean() * 100.0)
            print(f"  {nm:<25} | AUC={auc:.4f} | AP={ap:.4f} | Top-20% Alert Precision={prec_top20:5.1f}% (vs Base {y_ev.mean()*100:4.1f}%)", flush=True)

        # Calm-Morning Early Warning sub-test (ONLY days where today's PM2.5 is STILL BELOW threshold!)
        if target_col == "y_pm24":
            calm_mask = daily["c1_pm25"].values[eval_idx] < pm_thr
            if calm_mask.sum() > 50 and y_ev[calm_mask].sum() > 10:
                yc = y_ev[calm_mask]
                print(f"  >> EARLY WARNING ON CALM MORNINGS (Today PM2.5 < {pm_thr}, N={calm_mask.sum()}, SpikeTmrw={yc.mean()*100:.1f}%):", flush=True)
                for nm, sc in [
                    ("Persistence (PM2.5 now)", pers[calm_mask]),
                    ("Pure Unsup V3.0 Trap", unsup_v3[calm_mask]),
                    ("V3.0 Supervised", p_v3s[calm_mask]),
                    ("HistGradientBoosting", p_gb[calm_mask]),
                    ("Hybrid (V3.0 + HistGB)", p_hyb[calm_mask]),
                ]:
                    print(f"     {nm:<24} | AUC={roc_auc_score(yc, sc):.4f} | Top-20% Alert Hit={yc[sc >= np.quantile(sc, 0.80)].mean()*100:5.1f}%", flush=True)


if __name__ == "__main__":
    evaluate_city("hanoi", "Hà Nội", pm_thr=55.5)
    evaluate_city("hcmc", "TP.HCM", pm_thr=35.5)
