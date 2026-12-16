"""Strict A/B Benchmark: V3.0 vs V4.0 on SKAB (34 industrial pump/valve runs, 37,401 ticks)."""

import os
import sys
from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from benchmarks.skab_benchmark import SKAB_ORDER, _best_f1, _event_metrics, build_skab_profile
from benchmarks.skab_fetch import DATA_DIR, GROUPS, fetch_all_skab
from core import (
    AxisConfigV4,
    CalibrationMode,
    CouplingMode,
    FuzzyHypercubeV4,
    HierarchicalNetworkV4,
    IncidentManager,
    IncidentManagerV4,
    MultiScaleFilter36V4,
    PolarityMode,
    build_network_from_profile,
    extract_noncollinear_features,
)


def _build_skab_net_v4(X_warm: np.ndarray) -> HierarchicalNetworkV4:
    c1_axes = [
        AxisConfigV4("Accel 1 RMS", polarity=PolarityMode.OneSidedHigh, calibration_mode=CalibrationMode.AdaptiveBaseline),
        AxisConfigV4("Accel 2 RMS", polarity=PolarityMode.OneSidedHigh, calibration_mode=CalibrationMode.AdaptiveBaseline),
        AxisConfigV4("Pressure", polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        AxisConfigV4("Flow Rate", polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
    ]
    c2_axes = [
        AxisConfigV4("Current", polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        AxisConfigV4("Voltage", polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        AxisConfigV4("Temperature", polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        AxisConfigV4("Thermocouple", polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
    ]
    net = HierarchicalNetworkV4(
        ["Mechanical_Hydraulics", "Electrical_Thermal"],
        [
            FuzzyHypercubeV4(c1_axes, CouplingMode.StructuralPriorBlend),
            FuzzyHypercubeV4(c2_axes, CouplingMode.StructuralPriorBlend),
        ],
        split_sizes=[4, 4],
    )
    dXw = np.zeros_like(X_warm)
    if len(X_warm) > 1:
        dXw[1:] = X_warm[1:] - X_warm[:-1]
    net.calibrate_all(X_warm, dXw)
    return net


def run_ab_skab(warmup: int = 100) -> None:
    fetch_all_skab()
    prof_v3 = build_skab_profile()
    runs_eval: List[Dict] = []

    for grp in ("valve1", "valve2", "other"):
        for fname in GROUPS[grp]:
            df = pd.read_csv(os.path.join(DATA_DIR, grp, fname), sep=";")
            X_raw = df[SKAB_ORDER].values.astype(float)
            y_all = (df["anomaly"] > 0.5).astype(int).values

            X_base = X_raw[:warmup]
            mu0 = X_base.mean(axis=0)
            sd0 = np.maximum(X_base.std(axis=0), 1e-6)
            X_norm = (X_raw - mu0) / sd0
            dX_norm = np.zeros_like(X_norm)
            dX_norm[1:] = X_norm[1:] - X_norm[:-1]
            roll_std = pd.DataFrame(X_norm).rolling(5, min_periods=1).std().fillna(0.0).values
            X_ml_full = np.hstack([X_norm, np.abs(dX_norm), roll_std])

            # --- V3.0 ---
            net3 = build_network_from_profile(prof_v3, history_x=X_raw[:warmup], auto_tune=True, tune_epochs=5)
            flt3 = prof_v3.create_filter()
            mgr3 = IncidentManager(high_threshold=0.52, low_threshold=0.30, open_streak_required=3, resolve_streak_required=4)
            cal3 = []
            for t in range(warmup):
                xs, dxs = flt3.step_flat(X_raw[t], prof_v3.split_sizes, dt_sec=1.0)
                _, mac3 = net3.infer_network(xs, dxs, top_k=1)
                if t >= 15:
                    cal3.append(float(mac3.system_risk))
            mgr3.auto_calibrate_thresholds(cal3)

            flt3 = prof_v3.create_filter()
            v3_unsup = np.zeros(len(X_raw))
            v3_alert = np.zeros(len(X_raw), dtype=bool)
            v3_feat = np.zeros((len(X_raw), 63))
            for t in range(len(X_raw)):
                xs, dxs = flt3.step_flat(X_raw[t], prof_v3.split_sizes, dt_sec=1.0)
                sr3, mr3 = net3.infer_network(xs, dxs, top_k=1)
                v3_unsup[t] = 0.70 * float(mr3.system_risk) + 0.30 * float(mr3.internal_tension)
                v3_feat[t] = extract_noncollinear_features(sr3, mr3)
                if t >= warmup:
                    ev3 = mgr3.process_tick(f"{grp}-{fname}", net3, sr3, mr3)
                    v3_alert[t] = ev3["event"] in ("NEW_INCIDENT", "ONGOING")

            # --- V4.0 ---
            net4 = _build_skab_net_v4(X_raw[:warmup])
            flt4 = MultiScaleFilter36V4(alpha_fast=0.45, alpha_slow=0.04, n_subsystems=2)
            mgr4 = IncidentManagerV4(open_streak_required=3, resolve_streak_required=4)
            cal4 = []
            for t in range(warmup):
                xs, dxs, st = flt4.step_flat(X_raw[t], net4.split_sizes, dt_sec=1.0)
                _, mac4 = net4.infer_network(xs, dxs, stales=st, top_k=1)
                if t >= 15:
                    cal4.append(float(mac4.system_risk))
            mgr4.auto_calibrate_thresholds(cal4, min_high_floor=0.48)

            flt4 = MultiScaleFilter36V4(alpha_fast=0.45, alpha_slow=0.04, n_subsystems=2)
            v4_unsup = np.zeros(len(X_raw))
            v4_alert = np.zeros(len(X_raw), dtype=bool)
            v4_feat = np.zeros((len(X_raw), 3 * 28))
            v4_dense = np.zeros((len(X_raw), 3 * 16))
            for t in range(len(X_raw)):
                xs, dxs, st = flt4.step_flat(X_raw[t], net4.split_sizes, dt_sec=1.0)
                sr4, mr4 = net4.infer_network(xs, dxs, stales=st, top_k=1)
                v4_unsup[t] = 0.65 * float(mr4.system_risk) + 0.35 * float(mr4.peak_delta)
                v4_feat[t] = net4.extract_features(sr4, mr4, mode="full")
                v4_dense[t] = net4.extract_features(sr4, mr4, mode="dense")
                if t >= warmup:
                    ev4 = mgr4.process_tick(f"{grp}-{fname}", net4, sr4, mr4)
                    v4_alert[t] = ev4["event"] in ("NEW_INCIDENT", "ONGOING")

            sl = slice(warmup, len(X_raw))
            runs_eval.append({
                "id": f"{grp}/{fname}",
                "y": y_all[sl],
                "v3_unsup": v3_unsup[sl],
                "v4_unsup": v4_unsup[sl],
                "v3_alert": v3_alert[sl],
                "v4_alert": v4_alert[sl],
                "v3_feat": v3_feat[sl],
                "v4_feat": v4_feat[sl],
                "v4_dense": v4_dense[sl],
                "x_ml": X_ml_full[sl],
            })

    y_all_ev = np.concatenate([r["y"] for r in runs_eval])
    print("=== SKAB A/B BENCHMARK: V3.0 vs V4.0 (34 runs, 34,001 eval ticks) ===")
    print("--- 1. PURE UNSUPERVISED (0 LABELS) ---")
    for nm, key, is_bin in [
        ("V3.0 Unsup Score", "v3_unsup", False),
        ("V4.0 Unsup Score", "v4_unsup", False),
        ("V3.0 + Hysteresis", "v3_alert", True),
        ("V4.0 + MAD Hysteresis", "v4_alert", True),
    ]:
        if not is_bin:
            sc = np.concatenate([r[key] for r in runs_eval])
            auc = float(roc_auc_score(y_all_ev, sc))
            ap = float(average_precision_score(y_all_ev, sc))
            bf1, bthr = _best_f1(y_all_ev, sc)
            em = _event_metrics(runs_eval, key, lambda _r, s, t=bthr: s >= t)
            print(f"  {nm:<24} | AUC={auc:.4f} | PR={ap:.4f} | F1={bf1:.4f} | Ep={em['detected']}/{em['total_ep']} | FAR/1k={em['far_per_1k']:5.1f} | Lag={em['med_lag']:.1f}s")
        else:
            sc = np.concatenate([r[key].astype(int) for r in runs_eval])
            f1 = float(f1_score(y_all_ev, sc, zero_division=0))
            em = _event_metrics(runs_eval, key, lambda r, _s, k=key: r[k])
            print(f"  {nm:<24} | AUC=  --   | PR=  --   | F1={f1:.4f} | Ep={em['detected']}/{em['total_ep']} | FAR/1k={em['far_per_1k']:5.1f} | Lag={em['med_lag']:.1f}s")

    # 2. 5-Fold GroupCV
    X_v3 = np.vstack([r["v3_feat"] for r in runs_eval])
    X_v4 = np.vstack([r["v4_feat"] for r in runs_eval])
    X_v4d = np.vstack([r["v4_dense"] for r in runs_eval])
    X_ml = np.vstack([r["x_ml"] for r in runs_eval])
    run_ids = np.concatenate([np.full(len(r["y"]), i) for i, r in enumerate(runs_eval)])
    gkf = GroupKFold(n_splits=5)

    p3 = np.zeros(len(y_all_ev))
    p4 = np.zeros(len(y_all_ev))
    p4d = np.zeros(len(y_all_ev))
    pg = np.zeros(len(y_all_ev))
    ph4 = np.zeros(len(y_all_ev))

    for tr, te in gkf.split(X_ml, y_all_ev, groups=run_ids):
        s3 = StandardScaler(); c3 = LogisticRegression(C=0.05, max_iter=400).fit(s3.fit_transform(X_v3[tr]), y_all_ev[tr])
        s4 = StandardScaler(); c4 = LogisticRegression(C=0.05, max_iter=400).fit(s4.fit_transform(X_v4[tr]), y_all_ev[tr])
        s4d = StandardScaler(); c4d = LogisticRegression(C=0.05, max_iter=400).fit(s4d.fit_transform(X_v4d[tr]), y_all_ev[tr])
        gb = HistGradientBoostingClassifier(max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=10.0, random_state=42).fit(X_ml[tr], y_all_ev[tr])
        p3[te] = c3.predict_proba(s3.transform(X_v3[te]))[:, 1]
        p4[te] = c4.predict_proba(s4.transform(X_v4[te]))[:, 1]
        p4d[te] = c4d.predict_proba(s4d.transform(X_v4d[te]))[:, 1]
        pg[te] = gb.predict_proba(X_ml[te])[:, 1]
        ph4[te] = 0.5 * p4d[te] + 0.5 * pg[te]

    print("\n--- 2. FULL 5-FOLD GROUP CV ---")
    for nm, pr in [("HistGB (Raw Norm)", pg), ("V3.0 Supervised (63d)", p3), ("V4.0 Dense (48d)", p4d), ("V4.0 Full (84d)", p4), ("Hybrid (V4_Dense + GB)", ph4)]:
        print(f"  {nm:<24} | AUC={roc_auc_score(y_all_ev, pr):.4f} | PR={average_precision_score(y_all_ev, pr):.4f} | BestF1={_best_f1(y_all_ev, pr)[0]:.4f}")

    # 3. Few-Shot (3 runs -> 31 unseen runs)
    few_ids = [i for i, r in enumerate(runs_eval) if r["id"] in ("valve1/0.csv", "valve2/0.csv", "other/5.csv")]
    tr_fs = np.isin(run_ids, few_ids); te_fs = ~tr_fs
    s3 = StandardScaler(); c3 = LogisticRegression(C=0.05, max_iter=400).fit(s3.fit_transform(X_v3[tr_fs]), y_all_ev[tr_fs])
    s4 = StandardScaler(); c4 = LogisticRegression(C=0.05, max_iter=400).fit(s4.fit_transform(X_v4[tr_fs]), y_all_ev[tr_fs])
    s4d = StandardScaler(); c4d = LogisticRegression(C=0.05, max_iter=400).fit(s4d.fit_transform(X_v4d[tr_fs]), y_all_ev[tr_fs])
    gb = HistGradientBoostingClassifier(max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=10.0, random_state=42).fit(X_ml[tr_fs], y_all_ev[tr_fs])
    p3f = c3.predict_proba(s3.transform(X_v3[te_fs]))[:, 1]
    p4f = c4.predict_proba(s4.transform(X_v4[te_fs]))[:, 1]
    p4df = c4d.predict_proba(s4d.transform(X_v4d[te_fs]))[:, 1]
    pgf = gb.predict_proba(X_ml[te_fs])[:, 1]
    ph4f = 0.5 * p4df + 0.5 * pgf
    yf = y_all_ev[te_fs]
    print("\n--- 3. FEW-SHOT TRANSFER (3 runs -> 31 unseen runs) ---")
    for nm, pr in [("HistGB (Raw Norm)", pgf), ("V3.0 Supervised (63d)", p3f), ("V4.0 Dense (48d)", p4df), ("V4.0 Full (84d)", p4f), ("Hybrid (V4_Dense + GB)", ph4f)]:
        print(f"  {nm:<24} | AUC={roc_auc_score(yf, pr):.4f} | PR={average_precision_score(yf, pr):.4f} | BestF1={_best_f1(yf, pr)[0]:.4f}")


if __name__ == "__main__":
    run_ab_skab()
