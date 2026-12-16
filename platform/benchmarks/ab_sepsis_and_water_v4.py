"""Strict A/B Benchmark: V3.0 vs V4.0 on PhysioNet 2019 ICU Sepsis & USGS Water Quality."""

import os
import sys
from typing import Dict, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from benchmarks.sepsis_benchmark import (
    CLINICAL_DEFAULTS,
    V3_CLINICAL_COLS,
    _build_slices,
    best_utility_threshold,
    build_sepsis_profile,
    extract_v3_icu_features,
    normalized_utility_score,
    patient_level_metrics,
    prepare_causal_icu_features,
)
from benchmarks.sepsis_fetch import fetch_physionet_cohort
from benchmarks.water_benchmark import CUBE_COLS as WATER_CUBE_COLS, load_water_dataset
from core import (
    AxisConfigV4,
    CalibrationMode,
    CouplingMode,
    FuzzyHypercubeV4,
    HierarchicalNetworkV4,
    MultiScaleFilter36V4,
    PolarityMode,
)


def _build_sepsis_net_v4() -> HierarchicalNetworkV4:
    c1 = [
        AxisConfigV4("Heart Rate", center=82.0, scale_low=32.0, scale_high=32.0, max_rate=18.0, polarity=PolarityMode.Symmetric),
        AxisConfigV4("MAP", center=68.0, scale_low=15.0, scale_high=25.0, max_rate=15.0, polarity=PolarityMode.OneSidedLow),
        AxisConfigV4("SBP", center=98.0, scale_low=18.0, scale_high=25.0, max_rate=20.0, polarity=PolarityMode.OneSidedLow),
        AxisConfigV4("Shock Index", center=0.90, scale_low=0.30, scale_high=0.35, max_rate=0.20, polarity=PolarityMode.OneSidedHigh),
    ]
    c2 = [
        AxisConfigV4("SpO2", center=92.0, scale_low=5.0, scale_high=6.0, max_rate=4.0, polarity=PolarityMode.OneSidedLow),
        AxisConfigV4("Resp Rate", center=22.0, scale_low=6.0, scale_high=10.0, max_rate=6.0, polarity=PolarityMode.OneSidedHigh),
        AxisConfigV4("FiO2", center=0.40, scale_low=0.19, scale_high=0.40, max_rate=0.20, polarity=PolarityMode.OneSidedHigh),
    ]
    c3 = [
        AxisConfigV4("Temp", center=37.0, scale_low=1.2, scale_high=1.4, max_rate=0.8, polarity=PolarityMode.Symmetric),
        AxisConfigV4("Lactate", center=2.0, scale_low=1.0, scale_high=2.5, max_rate=0.8, polarity=PolarityMode.OneSidedHigh, recency_tau=12.0),
        AxisConfigV4("WBC", center=8.5, scale_low=4.5, scale_high=5.5, max_rate=3.0, polarity=PolarityMode.Symmetric, recency_tau=18.0),
        AxisConfigV4("Creatinine", center=1.3, scale_low=0.5, scale_high=1.5, max_rate=0.5, polarity=PolarityMode.OneSidedHigh, recency_tau=18.0),
        AxisConfigV4("Platelets", center=150.0, scale_low=60.0, scale_high=80.0, max_rate=35.0, polarity=PolarityMode.OneSidedLow, recency_tau=18.0),
        AxisConfigV4("Bilirubin", center=1.2, scale_low=0.6, scale_high=1.8, max_rate=0.6, polarity=PolarityMode.OneSidedHigh, recency_tau=24.0),
    ]
    return HierarchicalNetworkV4(
        ["Hemodynamic", "Respiratory", "Organ_Inflammatory"],
        [
            FuzzyHypercubeV4(c1, CouplingMode.StructuralPriorBlend),
            FuzzyHypercubeV4(c2, CouplingMode.StructuralPriorBlend),
            FuzzyHypercubeV4(c3, CouplingMode.StructuralPriorBlend),
        ],
        split_sizes=[4, 3, 6],
    )


def run_ab_sepsis() -> None:
    raw_df = fetch_physionet_cohort().sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)
    # Record real observation mask BEFORE ffill
    obs_cols = []
    for c in V3_CLINICAL_COLS:
        if c == "ShockIndex":
            obs_cols.append((raw_df["HR"].notna() & raw_df["SBP"].notna()).values)
        else:
            obs_cols.append(raw_df[c].notna().values)
    obs_mat = np.column_stack(obs_cols)

    df, rule_sc, X_ml, y = prepare_causal_icu_features(raw_df.copy())
    prof_v3 = build_sepsis_profile()
    v3_unsup, v3_feat = extract_v3_icu_features(df, prof_v3)

    net4 = _build_sepsis_net_v4()
    X_v4_raw = df[V3_CLINICAL_COLS].values.astype(float)
    pids = df["patient_id"].values
    hosp = df["hospital"].values
    n = len(df)
    v4_unsup = np.zeros(n)
    v4_feat = np.zeros((n, 4 * 28))

    flt4 = None
    prev_pid = None
    for t in range(n):
        if pids[t] != prev_pid:
            flt4 = MultiScaleFilter36V4(alpha_fast=0.45, alpha_slow=0.06, n_subsystems=3)
            prev_pid = pids[t]
        xs, dxs, st = flt4.step_flat(X_v4_raw[t], net4.split_sizes, obs_mask_flat=obs_mat[t], dt_sec=1.0)
        sr4, mr4 = net4.infer_network(xs, dxs, stales=st, top_k=1)
        v4_unsup[t] = 0.65 * float(mr4.system_risk) + 0.35 * float(mr4.internal_tension)
        v4_feat[t] = net4.extract_features(sr4, mr4)

    pt_slices = _build_slices(pids)
    pt_codes, _ = pd.factorize(pids)

    print("\n================ PHYSIONET 2019 ICU SEPSIS: V3.0 vs V4.0 (1,500 patients, 58,275 hrs) ================")
    print("--- 1. ZERO-LABEL EARLY WARNING ---")
    for nm, sc in [
        ("Clinical Rule (SIRS/qSOFA)", rule_sc),
        ("Pure Unsup V3.0", v3_unsup),
        ("Pure Unsup V4.0 (Centered)", v4_unsup),
    ]:
        thr = best_utility_threshold(pt_slices, y, sc)
        u = normalized_utility_score(pt_slices, y, sc, thr)
        pa, pp = patient_level_metrics(pt_slices, y, sc)
        print(f"  {nm:<28} | Hr-AUC={roc_auc_score(y, sc):.4f} | Hr-PR={average_precision_score(y, sc):.4f} | Pt-AUC={pa:.4f} | Pt-PR={pp:.4f} | Util={u:+.4f}")

    # 5-Fold Patient-Grouped CV
    gkf = GroupKFold(n_splits=5)
    p3 = np.zeros(n); p4 = np.zeros(n); pg = np.zeros(n); ph4 = np.zeros(n)
    for tr, te in gkf.split(X_ml, y, groups=pt_codes):
        s3 = StandardScaler(); c3 = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(s3.fit_transform(v3_feat[tr]), y[tr])
        s4 = StandardScaler(); c4 = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(s4.fit_transform(v4_feat[tr]), y[tr])
        gb = HistGradientBoostingClassifier(max_depth=3, max_iter=80, learning_rate=0.05, l2_regularization=10.0, class_weight="balanced", random_state=42).fit(X_ml[tr], y[tr])
        p3[te] = c3.predict_proba(s3.transform(v3_feat[te]))[:, 1]
        p4[te] = c4.predict_proba(s4.transform(v4_feat[te]))[:, 1]
        pg[te] = gb.predict_proba(X_ml[te])[:, 1]
        ph4[te] = 0.40 * p4[te] + 0.60 * pg[te]

    print("\n--- 2. 5-FOLD PATIENT-GROUPED CV ---")
    for nm, pr in [("HistGB (34 Raw+Flags)", pg), ("V3.0 Supervised (84d)", p3), ("V4.0 Supervised (112d)", p4), ("Hybrid (V4.0 + HistGB)", ph4)]:
        thr = best_utility_threshold(pt_slices, y, pr)
        u = normalized_utility_score(pt_slices, y, pr, thr)
        pa, pp = patient_level_metrics(pt_slices, y, pr)
        print(f"  {nm:<28} | Hr-AUC={roc_auc_score(y, pr):.4f} | Hr-PR={average_precision_score(y, pr):.4f} | Pt-AUC={pa:.4f} | Pt-PR={pp:.4f} | Util={u:+.4f}")

    # Cross-Hospital Transfer (A -> B)
    idx_a = np.where(hosp == "A")[0]
    idx_b = np.where(hosp == "B")[0]
    a_slices = _build_slices(pids[idx_a])
    b_slices = _build_slices(pids[idx_b])
    s3 = StandardScaler(); c3 = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(s3.fit_transform(v3_feat[idx_a]), y[idx_a])
    s4 = StandardScaler(); c4 = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(s4.fit_transform(v4_feat[idx_a]), y[idx_a])
    gb = HistGradientBoostingClassifier(max_depth=3, max_iter=80, learning_rate=0.05, l2_regularization=10.0, class_weight="balanced", random_state=42).fit(X_ml[idx_a], y[idx_a])
    print("\n--- 3. CROSS-HOSPITAL TRANSFER (Train A -> Test B) ---")
    for nm, tr_p, te_p in [
        ("HistGB (34 Raw+Flags)", gb.predict_proba(X_ml[idx_a])[:, 1], gb.predict_proba(X_ml[idx_b])[:, 1]),
        ("V3.0 Supervised (84d)", c3.predict_proba(s3.transform(v3_feat[idx_a]))[:, 1], c3.predict_proba(s3.transform(v3_feat[idx_b]))[:, 1]),
        ("V4.0 Supervised (112d)", c4.predict_proba(s4.transform(v4_feat[idx_a]))[:, 1], c4.predict_proba(s4.transform(v4_feat[idx_b]))[:, 1]),
    ]:
        thr_a = best_utility_threshold(a_slices, y[idx_a], tr_p)
        u_b = normalized_utility_score(b_slices, y[idx_b], te_p, thr_a)
        pa, pp = patient_level_metrics(b_slices, y[idx_b], te_p)
        print(f"  {nm:<28} | Hr-AUC={roc_auc_score(y[idx_b], te_p):.4f} | Hr-PR={average_precision_score(y[idx_b], te_p):.4f} | Pt-AUC={pa:.4f} | Pt-PR={pp:.4f} | OOS Util={u_b:+.4f}")


def run_ab_water() -> None:
    df, X_ml = load_water_dataset(hypox_thr=5.0)
    c1 = [
        AxisConfigV4("DO", center=5.3, scale_low=1.3, scale_high=2.2, max_rate=1.2, polarity=PolarityMode.OneSidedLow),
        AxisConfigV4("dDO6", center=-0.8, scale_low=1.5, scale_high=1.2, max_rate=0.8, polarity=PolarityMode.OneSidedLow),
        AxisConfigV4("dDO24", center=-1.2, scale_low=2.0, scale_high=1.5, max_rate=1.2, polarity=PolarityMode.OneSidedLow),
        AxisConfigV4("Swing24", center=2.4, scale_low=1.5, scale_high=2.2, max_rate=1.0, polarity=PolarityMode.OneSidedHigh),
    ]
    c2 = [
        AxisConfigV4("Temp", center=26.0, scale_low=8.0, scale_high=6.0, max_rate=2.0, polarity=PolarityMode.OneSidedHigh),
        AxisConfigV4("pH", center=7.8, scale_low=1.0, scale_high=1.0, max_rate=0.4, polarity=PolarityMode.Symmetric),
        AxisConfigV4("Cond", center=15000.0, scale_low=12000.0, scale_high=18000.0, max_rate=5000.0, polarity=PolarityMode.Symmetric),
        AxisConfigV4("Turb", center=35.0, scale_low=25.0, scale_high=45.0, max_rate=15.0, polarity=PolarityMode.OneSidedHigh),
    ]
    net4 = HierarchicalNetworkV4(
        ["Oxygen_Dynamics", "PhysChem_Stress"],
        [FuzzyHypercubeV4(c1, CouplingMode.StructuralPriorBlend), FuzzyHypercubeV4(c2, CouplingMode.StructuralPriorBlend)],
        split_sizes=[4, 4],
    )
    flt4 = MultiScaleFilter36V4(alpha_fast=0.45, alpha_slow=0.05, n_subsystems=2)
    Xc = df[WATER_CUBE_COLS].values.astype(float)
    n = len(df)
    v4_unsup = np.zeros(n)
    v4_feat = np.zeros((n, 3 * 28))
    for t in range(n):
        xs, dxs, st = flt4.step_flat(Xc[t], net4.split_sizes, dt_sec=1.0)
        sr4, mr4 = net4.infer_network(xs, dxs, stales=st, top_k=1)
        v4_unsup[t] = 0.70 * float(mr4.system_risk) + 0.30 * float(mr4.internal_tension)
        v4_feat[t] = net4.extract_features(sr4, mr4)

    eval_idx = np.arange(1440, n - 24, 3)
    y12 = df["y_hypox_12h"].values.astype(int)
    p4 = np.zeros(len(eval_idx)); pg = np.zeros(len(eval_idx)); pl = np.zeros(len(eval_idx))
    for b_start in range(0, len(eval_idx), 240):
        b_end = min(b_start + 240, len(eval_idx))
        t0 = eval_idx[b_start]
        tr = np.arange(max(720, t0 - 8760), t0 - 11, 2)
        if y12[tr].sum() < 3:
            continue
        sl = eval_idx[b_start:b_end]
        s4 = StandardScaler(); c4 = LogisticRegression(C=0.1, max_iter=300).fit(s4.fit_transform(v4_feat[tr]), y12[tr])
        s_l = StandardScaler(); c_l = LogisticRegression(C=0.1, max_iter=300).fit(s_l.fit_transform(X_ml[tr]), y12[tr])
        gb = HistGradientBoostingClassifier(max_depth=3, max_iter=50, learning_rate=0.05, l2_regularization=10.0, random_state=42).fit(X_ml[tr], y12[tr])
        p4[b_start:b_end] = c4.predict_proba(s4.transform(v4_feat[sl]))[:, 1]
        pl[b_start:b_end] = c_l.predict_proba(s_l.transform(X_ml[sl]))[:, 1]
        pg[b_start:b_end] = gb.predict_proba(X_ml[sl])[:, 1]

    ph4 = 0.45 * p4 + 0.55 * pg
    ye = y12[eval_idx]
    safe = df["do_mgl"].values[eval_idx] >= 5.5
    print("\n================ USGS WATER QUALITY (12h Hypoxia): V4.0 FIXED vs BASELINES ================")
    for nm, sc in [
        ("Persistence (-DO_now)", -df["do_mgl"].values[eval_idx]),
        ("Pure Unsup V4.0 (Fixed)", v4_unsup[eval_idx]),
        ("Logistic (Raw + Clock)", pl),
        ("HistGradientBoosting", pg),
        ("V4.0 Supervised (84d)", p4),
        ("Hybrid (V4.0 + HistGB)", ph4),
    ]:
        print(
            f"  {nm:<26} | All: AUC={roc_auc_score(ye, sc):.4f} PR={average_precision_score(ye, sc):.4f} | "
            f"SafeWater(DO>=5.5): AUC={roc_auc_score(ye[safe], sc[safe]):.4f} PR={average_precision_score(ye[safe], sc[safe]):.4f}"
        )


if __name__ == "__main__":
    run_ab_sepsis()
    run_ab_water()
