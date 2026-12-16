"""7-Year Walk-Forward Hydrology Backtest (Red River & Mekong, 2020-2026)."""

import os
from typing import Tuple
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

# 2 physical clusters x 6 axes = 12 axes for V3.0 Hierarchical Network
C1_FLOW = [
    ("c1_q_down", PolarityMode.OneSidedHigh),
    ("c1_q_down_chg1", PolarityMode.Symmetric),
    ("c1_q_down_chg3", PolarityMode.Symmetric),
    ("c1_q_up", PolarityMode.OneSidedHigh),
    ("c1_q_up_chg2", PolarityMode.Symmetric),
    ("c1_up_down_gap", PolarityMode.OneSidedHigh),
]

C2_BASIN = [
    ("c2_rain_up3", PolarityMode.OneSidedHigh),
    ("c2_rain_up7", PolarityMode.OneSidedHigh),
    ("c2_rain_down3", PolarityMode.OneSidedHigh),
    ("c2_et0_7", PolarityMode.OneSidedLow),
    ("c2_water_bal7", PolarityMode.Symmetric),
    ("c2_press_chg2", PolarityMode.Symmetric),
]

FEAT_COLS = [x[0] for x in C1_FLOW + C2_BASIN]


def load_basin_features(basin_key: str) -> Tuple[pd.DataFrame, float, float]:
    df = pd.read_csv(os.path.join(DATA_DIR, f"{basin_key}_daily.csv"))
    df = df[df["time"] <= "2026-11-26"].dropna(subset=["river_discharge", "up_discharge", "precipitation_sum"]).reset_index(drop=True)

    qd = df["river_discharge"]
    qu = df["up_discharge"]
    df["c1_q_down"] = qd
    df["c1_q_down_chg1"] = qd.pct_change(1) * 100.0
    df["c1_q_down_chg3"] = qd.pct_change(3) * 100.0
    df["c1_q_up"] = qu
    df["c1_q_up_chg2"] = qu.pct_change(2) * 100.0
    qd_ma30 = np.maximum(qd.rolling(30).mean(), 1.0)
    qu_ma30 = np.maximum(qu.rolling(30).mean(), 1.0)
    # Phase lead gap: upstream rising above its 30d norm faster than downstream
    df["c1_up_down_gap"] = (qu / qu_ma30 - qd / qd_ma30) * 100.0

    df["c2_rain_up3"] = df["up_precip"].rolling(3).sum()
    df["c2_rain_up7"] = df["up_precip"].rolling(7).sum()
    df["c2_rain_down3"] = df["precipitation_sum"].rolling(3).sum()
    df["c2_et0_7"] = df["et0_fao_evapotranspiration"].rolling(7).sum()
    df["c2_water_bal7"] = df["c2_rain_up7"] + df["precipitation_sum"].rolling(7).sum() - 2.0 * df["c2_et0_7"]
    df["c2_press_chg2"] = df["surface_pressure_mean"].diff(2)

    dt = pd.to_datetime(df["time"])
    doy = dt.dt.dayofyear.values
    df["doy_sin"] = np.sin(2.0 * np.pi * doy / 365.25)
    df["doy_cos"] = np.cos(2.0 * np.pi * doy / 365.25)
    df["temp_mean"] = df["temperature_2m_mean"]
    df["wind_max"] = df["wind_speed_10m_max"]
    df["up_rain1"] = df["up_precip"]

    df = df.dropna(subset=FEAT_COLS + ["doy_sin", "temp_mean", "wind_max"]).reset_index(drop=True)

    # Fix thresholds STRICTLY from the first 700 days (2018-2019) -> ZERO future leakage!
    q85_base = float(df["river_discharge"].iloc[:700].quantile(0.85))
    q20_base = float(df["river_discharge"].iloc[:700].quantile(0.20))

    q_arr = df["river_discharge"].values
    n = len(df)
    fwd_max3 = np.full(n, np.nan)
    fwd_min7 = np.full(n, np.nan)
    for i in range(n - 7):
        fwd_max3[i] = float(np.max(q_arr[i + 1 : i + 4]))
        fwd_min7[i] = float(np.min(q_arr[i + 1 : i + 8]))

    df["y_flood3"] = (fwd_max3 >= q85_base).astype(float)
    df["y_surge20"] = ((fwd_max3 / np.maximum(q_arr, 1.0) - 1.0) >= 0.20).astype(float)
    df["y_drought7"] = (fwd_min7 <= q20_base).astype(float)
    return df, q85_base, q20_base


def build_hydro_network(Xw: np.ndarray, dXw: np.ndarray, epochs: int = 6) -> HierarchicalHypercubeNetwork:
    subs = []
    for k, specs in enumerate([C1_FLOW, C2_BASIN]):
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
    return HierarchicalHypercubeNetwork(["River_Flow", "Basin_Rain_ET0"], subs)


def eval_basin(basin_key: str, basin_name: str) -> None:
    df, q85_base, q20_base = load_basin_features(basin_key)
    X_all = df[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    extra_cols = ["doy_sin", "doy_cos", "temp_mean", "wind_max", "up_rain1"]
    X_ml = df[FEAT_COLS + extra_cols].values.astype(float)

    n = len(df)
    WARMUP = 365
    START_EVAL = 700  # strictly after baseline quantile period!
    idx21 = list(range(0, 18)) + [42, 43, 44]

    flt = MultiScaleFilter36(0.35, 0.04, n_subsystems=2)
    net = None
    v3_risk = np.zeros(n)
    v3_tens = np.zeros(n)
    v3_feat = np.zeros((n, 63))

    for t in range(n):
        xf, dxf = flt.step(X_all[t].reshape(2, 6), 1.0)
        if t < WARMUP:
            continue
        if net is None or (t - WARMUP) % 90 == 0:
            net = build_hydro_network(X_all[t - WARMUP : t], dX_all[t - WARMUP : t], epochs=6)
        sub_res, mac_res = net.infer_network(xf[:2], dxf[:2], top_k=1)
        v3_risk[t] = mac_res.system_risk
        v3_tens[t] = mac_res.internal_tension
        v3_feat[t] = np.concatenate([
            sub_res[0][1].to_feature_vector()[idx21],
            sub_res[1][1].to_feature_vector()[idx21],
            mac_res.to_feature_vector()[idx21],
        ])

    eval_idx = np.arange(START_EVAL, n - 8)
    print(f"\n==================== {basin_name.upper()} (2020-2026 Walk-Forward, N={len(eval_idx)} days | Q85={q85_base:.0f} m3/s, Q20={q20_base:.0f} m3/s) ====================", flush=True)

    for t_col, lag, title in [
        ("y_flood3", 3, f"Flood Level Next 1-3d (>= {q85_base:.0f} m3/s)"),
        ("y_surge20", 3, "Sudden Flash Surge Next 1-3d (Q_down +20%+)"),
        ("y_drought7", 7, f"Low-Water / Drought Next 1-7d (<= {q20_base:.0f} m3/s)"),
    ]:
        y_arr = df[t_col].values.astype(int)
        p_v3s = np.zeros(len(eval_idx))
        p_log = np.zeros(len(eval_idx))
        p_gb = np.zeros(len(eval_idx))
        p_hyb = np.zeros(len(eval_idx))

        sc_v = clf_v = sc_l = clf_l = gb = None
        last_fit = -999
        for k, t in enumerate(eval_idx):
            if clf_v is None or (k - last_fit) >= 60:
                last_fit = k
                tr = np.arange(WARMUP, t - lag + 1)
                sc_v = StandardScaler()
                clf_v = LogisticRegression(C=0.1, max_iter=300).fit(sc_v.fit_transform(v3_feat[tr]), y_arr[tr])
                sc_l = StandardScaler()
                clf_l = LogisticRegression(C=0.1, max_iter=300).fit(sc_l.fit_transform(X_ml[tr]), y_arr[tr])
                gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=5.0, random_state=42)
                gb.fit(np.hstack([v3_feat[tr], X_ml[tr]]), y_arr[tr])

            p_v3s[k] = float(clf_v.predict_proba(sc_v.transform(v3_feat[t : t + 1]))[0, 1])
            p_log[k] = float(clf_l.predict_proba(sc_l.transform(X_ml[t : t + 1]))[0, 1])
            p_gb[k] = float(gb.predict_proba(np.hstack([v3_feat[t : t + 1], X_ml[t : t + 1]]))[0, 1])
            p_hyb[k] = 0.45 * p_v3s[k] + 0.55 * p_gb[k]

        y_ev = y_arr[eval_idx]
        if t_col == "y_flood3":
            pers = df["c1_q_down"].values[eval_idx]
            unsup = 0.65 * v3_risk[eval_idx] + 0.35 * v3_tens[eval_idx]
        elif t_col == "y_surge20":
            pers = df["c1_up_down_gap"].values[eval_idx]
            unsup = v3_tens[eval_idx]
        else:
            pers = -df["c1_q_down"].values[eval_idx]
            unsup = -v3_risk[eval_idx]

        print(f"\n--- Target: {title} (Base rate = {y_ev.mean()*100:.1f}%) ---", flush=True)
        for nm, sc in [
            ("Persistence / UpstreamGap", pers),
            ("Pure Unsup V3.0", unsup),
            ("V3.0 Supervised Head", p_v3s),
            ("Logistic Regression", p_log),
            ("HistGradientBoosting", p_gb),
            ("Hybrid (V3.0 + HistGB)", p_hyb),
        ]:
            auc = roc_auc_score(y_ev, sc)
            ap = average_precision_score(y_ev, sc)
            hit20 = float(y_ev[sc >= np.quantile(sc, 0.80)].mean() * 100.0)
            print(f"  {nm:<26} | AUC={auc:.4f} | AP={ap:.4f} | Top-20% Alert Hit={hit20:5.1f}%", flush=True)

        if t_col == "y_flood3":
            calm = df["c1_q_down"].values[eval_idx] < q85_base
            if calm.sum() > 100 and y_ev[calm].sum() >= 15:
                yc = y_ev[calm]
                print(f"  >> EARLY FLOOD WARNING BEFORE WATER CROSSES Q85 (Today Q < {q85_base:.0f}, N={calm.sum()}, FloodIn3d={yc.mean()*100:.1f}%):", flush=True)
                for nm, sc in [
                    ("Persistence (Q_down now)", pers[calm]),
                    ("Upstream Lead Gap", df["c1_up_down_gap"].values[eval_idx][calm]),
                    ("V3.0 Supervised", p_v3s[calm]),
                    ("Logistic Regression", p_log[calm]),
                    ("HistGradientBoosting", p_gb[calm]),
                    ("Hybrid (V3.0 + HistGB)", p_hyb[calm]),
                ]:
                    hit20c = float(yc[sc >= np.quantile(sc, 0.80)].mean() * 100.0)
                    print(f"     {nm:<24} | AUC={roc_auc_score(yc, sc):.4f} | Top-20% Hit={hit20c:5.1f}%", flush=True)


if __name__ == "__main__":
    eval_basin("red_river", "Sông Hồng (Lào Cai -> Hà Nội)")
    eval_basin("mekong", "Sông Mê Kông (Kratie -> Cần Thơ ĐBSCL)")
