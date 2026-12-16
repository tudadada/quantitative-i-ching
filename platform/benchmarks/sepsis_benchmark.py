"""Real-World Clinical ICU Sepsis Benchmark (PhysioNet 2019: 1,500 patients, 58,275 ICU hours).

Evaluates:
  1. Zero-Label Early Warning (0 sepsis labels used):
     - Clinical Rule (SIRS / qSOFA / Lactate score)
     - Isolation Forest (fitted on early non-sepsis hours)
     - Pure Unsupervised V3.0 (Organ-system DomainProfile)
  2. 5-Fold Patient-Grouped CV (0 patient overlap)
  3. Cross-Hospital Blind Transfer (Train Hospital A -> Test Hospital B)
  4. Few-Shot Clinical Calibration (Only 100 patients ~8 sepsis cases -> Test 500 Hospital B patients)
"""

import os
import sys
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from benchmarks.sepsis_fetch import fetch_physionet_cohort
from core import (
    AxisSpec,
    ClusterSpec,
    CouplingMode,
    DomainProfile,
    PolarityMode,
    build_network_from_profile,
    extract_noncollinear_features,
)

# Normal physiological defaults for leading NaNs before first measurement (zero leakage)
CLINICAL_DEFAULTS: Dict[str, float] = {
    "HR": 80.0,
    "O2Sat": 97.0,
    "Temp": 37.0,
    "SBP": 120.0,
    "MAP": 82.0,
    "DBP": 70.0,
    "Resp": 18.0,
    "FiO2": 0.21,
    "WBC": 8.5,
    "Lactate": 1.2,
    "Creatinine": 0.9,
    "Platelets": 220.0,
    "BUN": 14.0,
    "Bilirubin_total": 0.7,
    "Glucose": 105.0,
    "HCO3": 24.0,
    "pH": 7.40,
}

V3_CLINICAL_COLS = [
    "HR", "MAP", "SBP", "ShockIndex",
    "O2Sat", "Resp", "FiO2",
    "Temp", "Lactate", "WBC", "Creatinine", "Platelets", "Bilirubin_total",
]


def build_sepsis_profile() -> DomainProfile:
    """3-organ-system Sepsis-3 / SIRS physiological profile using textbook clinical bounds."""
    return DomainProfile(
        domain_id="physionet_sepsis",
        title="ICU Sepsis Organ-System Radar",
        clusters=[
            ClusterSpec(
                name="Hemodynamic",
                axes=[
                    AxisSpec("Heart Rate", "HR", PolarityMode.Symmetric, 50.0, 130.0, 18.0),
                    AxisSpec("MAP", "MAP", PolarityMode.OneSidedLow, 55.0, 100.0, 15.0),
                    AxisSpec("SBP", "SBP", PolarityMode.OneSidedLow, 85.0, 135.0, 20.0),
                    AxisSpec("Shock Index", "ShockIndex", PolarityMode.OneSidedHigh, 0.50, 1.30, 0.20),
                ],
            ),
            ClusterSpec(
                name="Respiratory",
                axes=[
                    AxisSpec("SpO2", "O2Sat", PolarityMode.OneSidedLow, 88.0, 100.0, 4.0),
                    AxisSpec("Resp Rate", "Resp", PolarityMode.OneSidedHigh, 12.0, 32.0, 6.0),
                    AxisSpec("FiO2", "FiO2", PolarityMode.OneSidedHigh, 0.21, 0.80, 0.20),
                ],
            ),
            ClusterSpec(
                name="Organ_Inflammatory",
                axes=[
                    AxisSpec("Temperature", "Temp", PolarityMode.Symmetric, 35.5, 39.2, 0.8),
                    AxisSpec("Lactate", "Lactate", PolarityMode.OneSidedHigh, 0.8, 4.5, 0.8),
                    AxisSpec("WBC", "WBC", PolarityMode.Symmetric, 3.5, 16.0, 3.0),
                    AxisSpec("Creatinine", "Creatinine", PolarityMode.OneSidedHigh, 0.6, 2.8, 0.5),
                    AxisSpec("Platelets", "Platelets", PolarityMode.OneSidedLow, 90.0, 260.0, 35.0),
                    AxisSpec("Bilirubin", "Bilirubin_total", PolarityMode.OneSidedHigh, 0.3, 3.0, 0.6),
                ],
            ),
        ],
        alpha_fast=0.45,
        alpha_slow=0.06,
        coupling_mode=CouplingMode.StructuralPriorBlend,
    )


def prepare_causal_icu_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray, np.ndarray]:
    """Performs strictly causal per-patient imputation & feature engineering."""
    df = df.sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)

    # Measurement recency flags before ffill (informative clinical ordering signal)
    for col in ["Lactate", "WBC", "Creatinine", "Temp", "FiO2"]:
        df[f"meas_{col}"] = df[col].notna().astype(float)

    num_cols = list(CLINICAL_DEFAULTS.keys())
    # Strictly causal forward fill WITHIN each patient only
    df[num_cols] = df.groupby("patient_id", sort=False)[num_cols].ffill()
    for col, val in CLINICAL_DEFAULTS.items():
        df[col] = df[col].fillna(val)

    # Normalize FiO2 if recorded as percentage (21..100) vs fraction (0.21..1.0)
    df.loc[df["FiO2"] > 1.5, "FiO2"] = df.loc[df["FiO2"] > 1.5, "FiO2"] / 100.0
    df["ShockIndex"] = df["HR"] / np.maximum(df["SBP"], 40.0)
    df["PulsePressure"] = df["SBP"] - df["DBP"]

    # Causal within-patient 3-hour deltas for ML baselines
    g = df.groupby("patient_id", sort=False)
    for c in ["HR", "MAP", "SBP", "Resp", "Temp", "O2Sat", "ShockIndex"]:
        df[f"{c}_d3"] = g[c].diff(3).fillna(0.0)

    # Standard clinical rule proxy (SIRS + qSOFA + Lactate points, normalized 0..1)
    sirs = (
        (df["HR"] > 90).astype(float)
        + (df["Resp"] >= 22).astype(float)
        + ((df["Temp"] > 38.0) | (df["Temp"] < 36.0)).astype(float)
        + ((df["WBC"] > 12.0) | (df["WBC"] < 4.0)).astype(float)
        + (df["SBP"] <= 100.0).astype(float)
        + (df["MAP"] < 70.0).astype(float)
        + (df["Lactate"] > 2.0).astype(float)
    ) / 7.0

    ml_cols = V3_CLINICAL_COLS + [
        "DBP", "BUN", "Glucose", "HCO3", "pH", "PulsePressure", "Age", "Gender", "ICULOS",
        "HR_d3", "MAP_d3", "SBP_d3", "Resp_d3", "Temp_d3", "O2Sat_d3", "ShockIndex_d3",
        "meas_Lactate", "meas_WBC", "meas_Creatinine", "meas_Temp", "meas_FiO2",
    ]
    X_ml = np.nan_to_num(df[ml_cols].values.astype(float), nan=0.0)
    return df, sirs.values.astype(float), X_ml, df["SepsisLabel"].values.astype(int)


def extract_v3_icu_features(df: pd.DataFrame, profile: DomainProfile) -> Tuple[np.ndarray, np.ndarray]:
    """Runs V3.0 causally hour-by-hour per patient (resetting EMA filter per patient!)."""
    net = build_network_from_profile(profile, history_x=None, auto_tune=False)
    X_raw = df[V3_CLINICAL_COLS].values.astype(float)
    pids = df["patient_id"].values
    n = len(df)
    v3_feat = np.zeros((n, (len(profile.clusters) + 1) * 21), dtype=float)
    v3_unsup = np.zeros(n, dtype=float)

    flt = None
    prev_pid = None
    for t in range(n):
        pid = pids[t]
        if pid != prev_pid:
            flt = profile.create_filter()
            prev_pid = pid
        xs, dxs = flt.step_flat(X_raw[t], profile.split_sizes, dt_sec=1.0)
        sub_r, mac_r = net.infer_network(xs, dxs, top_k=1)
        v3_unsup[t] = 0.65 * float(mac_r.system_risk) + 0.35 * float(mac_r.internal_tension)
        v3_feat[t] = extract_noncollinear_features(sub_r, mac_r)
    return v3_unsup, v3_feat


def _patient_utility(labels: np.ndarray, preds: np.ndarray) -> Tuple[float, float, float]:
    """Official PhysioNet 2019 patient utility (observed, inactive-zero, best-oracle)."""
    dt_early, dt_opt, dt_late = -12.0, -6.0, 3.0
    max_u_tp, min_u_fn, u_fp, u_tn = 1.0, -2.0, -0.05, 0.0

    n = len(labels)
    if np.any(labels == 1):
        is_sepsis = True
        t_sepsis = float(np.argmax(labels == 1) - dt_opt)
    else:
        is_sepsis = False
        t_sepsis = float("inf")

    u_obs = 0.0
    u_best = 0.0
    u_inact = 0.0
    for t in range(n):
        if is_sepsis:
            if t <= t_sepsis + dt_late:
                if t >= t_sepsis + dt_opt:
                    u_fn = min_u_fn * (t - (t_sepsis + dt_opt)) / (dt_late - dt_opt)
                else:
                    u_fn = 0.0
                if t < t_sepsis + dt_early:
                    u_tp = u_fp
                elif t <= t_sepsis + dt_opt:
                    u_tp = max_u_tp * (t - (t_sepsis + dt_early)) / (dt_opt - dt_early)
                else:
                    u_tp = max_u_tp * (1.0 - (t - (t_sepsis + dt_opt)) / (dt_late - dt_opt))
            else:
                u_tp, u_fn = 0.0, 0.0
        else:
            u_tp, u_fn = u_fp, u_tn

        u_obs += u_tp if preds[t] > 0.5 else u_fn
        u_best += max(u_tp, u_fn)
        u_inact += u_fn
    return u_obs, u_inact, u_best


def normalized_utility_score(patient_slices: List[slice], y: np.ndarray, probs: np.ndarray, thr: float) -> float:
    obs_s, inact_s, best_s = 0.0, 0.0, 0.0
    preds = (probs >= thr).astype(int)
    for sl in patient_slices:
        uo, ui, ub = _patient_utility(y[sl], preds[sl])
        obs_s += uo
        inact_s += ui
        best_s += ub
    return float((obs_s - inact_s) / max(best_s - inact_s, 1e-9))


def patient_level_metrics(patient_slices: List[slice], y: np.ndarray, probs: np.ndarray) -> Tuple[float, float]:
    y_pt = np.array([int(y[sl].max() > 0) for sl in patient_slices])
    p_pt = np.array([float(probs[sl].max()) for sl in patient_slices])
    return float(roc_auc_score(y_pt, p_pt)), float(average_precision_score(y_pt, p_pt))


def best_utility_threshold(patient_slices: List[slice], y: np.ndarray, probs: np.ndarray) -> float:
    best_u, best_t = -999.0, 0.5
    for q in np.linspace(0.70, 0.98, 20):
        thr = float(np.quantile(probs, q))
        u = normalized_utility_score(patient_slices, y, probs, thr)
        if u > best_u:
            best_u, best_t = u, thr
    return best_t


def _build_slices(pids: np.ndarray) -> List[slice]:
    slices: List[slice] = []
    start = 0
    for i in range(1, len(pids)):
        if pids[i] != pids[i - 1]:
            slices.append(slice(start, i))
            start = i
    slices.append(slice(start, len(pids)))
    return slices


def run_sepsis_benchmark() -> None:
    raw_df = fetch_physionet_cohort()
    profile = build_sepsis_profile()
    df, rule_sc, X_ml, y = prepare_causal_icu_features(raw_df)
    v3_unsup, v3_feat = extract_v3_icu_features(df, profile)

    pids = df["patient_id"].values
    hosp = df["hospital"].values
    pt_slices = _build_slices(pids)
    pt_codes, _ = pd.factorize(pids)

    # 1) Zero-Label Unsupervised Comparison (train IsolationForest only on first 200 Hospital A non-sepsis rows)
    a_nonsep = (hosp == "A") & (y == 0)
    sc_iso = StandardScaler()
    X_iso_tr = sc_iso.fit_transform(X_ml[a_nonsep][:2000])
    iso = IsolationForest(n_estimators=100, random_state=42, n_jobs=1).fit(X_iso_tr)
    iso_sc = -iso.decision_function(sc_iso.transform(X_ml))

    print(f"\n=== PROTOCOL 1: ZERO-LABEL EARLY WARNING (N={len(pt_slices)} patients, {len(y)} ICU hours, SepsisRate={y.mean()*100:.2f}%) ===")
    print(f"{'Zero-Label Model':<28} | {'Hr-AUC':>7} | {'Hr-PR':>7} | {'Pt-AUC':>7} | {'Pt-PR':>7} | {'BestUtility':>11}")
    print("-" * 82)
    for nm, sc in [
        ("Clinical Rule (SIRS/qSOFA)", rule_sc),
        ("Isolation Forest (Unsup)", iso_sc),
        ("Pure Unsup V3.0 (OrganCube)", v3_unsup),
    ]:
        h_auc = float(roc_auc_score(y, sc))
        h_pr = float(average_precision_score(y, sc))
        p_auc, p_pr = patient_level_metrics(pt_slices, y, sc)
        thr = best_utility_threshold(pt_slices, y, sc)
        util = normalized_utility_score(pt_slices, y, sc, thr)
        print(f"{nm:<28} | {h_auc:7.4f} | {h_pr:7.4f} | {p_auc:7.4f} | {p_pr:7.4f} | {util:+11.4f}")

    # 2) 5-Fold Patient-Grouped Cross-Validation (1,500 patients, zero patient leakage)
    gkf = GroupKFold(n_splits=5)
    p_lg = np.zeros(len(y))
    p_gb = np.zeros(len(y))
    p_v3 = np.zeros(len(y))
    p_hy = np.zeros(len(y))

    for tr_idx, te_idx in gkf.split(X_ml, y, groups=pt_codes):
        sc_l = StandardScaler()
        clf_l = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(sc_l.fit_transform(X_ml[tr_idx]), y[tr_idx])
        sc_v = StandardScaler()
        clf_v = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(sc_v.fit_transform(v3_feat[tr_idx]), y[tr_idx])
        gb = HistGradientBoostingClassifier(
            max_depth=3, max_iter=80, learning_rate=0.05, l2_regularization=10.0, class_weight="balanced", random_state=42
        ).fit(X_ml[tr_idx], y[tr_idx])

        p_lg[te_idx] = clf_l.predict_proba(sc_l.transform(X_ml[te_idx]))[:, 1]
        p_v3[te_idx] = clf_v.predict_proba(sc_v.transform(v3_feat[te_idx]))[:, 1]
        p_gb[te_idx] = gb.predict_proba(X_ml[te_idx])[:, 1]
        p_hy[te_idx] = 0.45 * p_v3[te_idx] + 0.55 * p_gb[te_idx]

    print("\n=== PROTOCOL 2: 5-FOLD PATIENT-GROUPED CV (1,500 patients, zero patient overlap) ===")
    print(f"{'Supervised Model':<28} | {'Hr-AUC':>7} | {'Hr-PR':>7} | {'Pt-AUC':>7} | {'Pt-PR':>7} | {'Utility@thr':>11}")
    print("-" * 82)
    for nm, pr in [
        ("Raw Clinical + Logistic", p_lg),
        ("Raw Clinical + HistGB", p_gb),
        ("V3.0 OrganCube (84-dim)", p_v3),
        ("Hybrid (V3.0 + HistGB)", p_hy),
    ]:
        h_auc = float(roc_auc_score(y, pr))
        h_pr = float(average_precision_score(y, pr))
        p_auc, p_pr = patient_level_metrics(pt_slices, y, pr)
        thr = best_utility_threshold(pt_slices, y, pr)
        util = normalized_utility_score(pt_slices, y, pr, thr)
        print(f"{nm:<28} | {h_auc:7.4f} | {h_pr:7.4f} | {p_auc:7.4f} | {p_pr:7.4f} | {util:+11.4f}")

    # 3) Cross-Hospital Blind Transfer (Train Hospital A -> Test Hospital B) & Few-Shot (100 Hosp A patients -> 500 Hosp B)
    idx_a = np.where(hosp == "A")[0]
    idx_b = np.where(hosp == "B")[0]
    b_slices = _build_slices(pids[idx_b])
    y_b = y[idx_b]

    first100_a_pids = np.unique(pids[idx_a])[:100]
    idx_a_few = np.where(np.isin(pids, first100_a_pids))[0]
    n_sep_few = int(df.iloc[idx_a_few].groupby("patient_id")["SepsisLabel"].max().sum())

    for title, tr_sub in [
        ("PROTOCOL 3A: CROSS-HOSPITAL BLIND TRANSFER (Train Hosp A 1,000 pts -> Test Hosp B 500 pts)", idx_a),
        (f"PROTOCOL 3B: FEW-SHOT CROSS-HOSPITAL (Train ONLY 100 Hosp A pts [{n_sep_few} sepsis] -> Test Hosp B 500 pts)", idx_a_few),
    ]:
        sc_l = StandardScaler()
        clf_l = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(sc_l.fit_transform(X_ml[tr_sub]), y[tr_sub])
        sc_v = StandardScaler()
        clf_v = LogisticRegression(C=0.05, max_iter=400, class_weight="balanced").fit(sc_v.fit_transform(v3_feat[tr_sub]), y[tr_sub])
        gb = HistGradientBoostingClassifier(
            max_depth=3, max_iter=80, learning_rate=0.05, l2_regularization=10.0, class_weight="balanced", random_state=42
        ).fit(X_ml[tr_sub], y[tr_sub])

        pl_tr = clf_l.predict_proba(sc_l.transform(X_ml[tr_sub]))[:, 1]
        pv_tr = clf_v.predict_proba(sc_v.transform(v3_feat[tr_sub]))[:, 1]
        pg_tr = gb.predict_proba(X_ml[tr_sub])[:, 1]
        ph_tr = 0.45 * pv_tr + 0.55 * pg_tr

        pl_te = clf_l.predict_proba(sc_l.transform(X_ml[idx_b]))[:, 1]
        pv_te = clf_v.predict_proba(sc_v.transform(v3_feat[idx_b]))[:, 1]
        pg_te = gb.predict_proba(X_ml[idx_b])[:, 1]
        ph_te = 0.45 * pv_te + 0.55 * pg_te

        tr_slices = _build_slices(pids[tr_sub])
        y_tr = y[tr_sub]

        print(f"\n=== {title} ===")
        print(f"{'Model (Zero Hosp-B tuning)':<28} | {'Hr-AUC':>7} | {'Hr-PR':>7} | {'Pt-AUC':>7} | {'Pt-PR':>7} | {'OOS Utility':>11}")
        print("-" * 82)
        for nm, pr_tr, pr_te in [
            ("Raw Clinical + Logistic", pl_tr, pl_te),
            ("Raw Clinical + HistGB", pg_tr, pg_te),
            ("V3.0 OrganCube (84-dim)", pv_tr, pv_te),
            ("Hybrid (V3.0 + HistGB)", ph_tr, ph_te),
        ]:
            # Strictly causal threshold calibrated on TRAIN hospital only!
            thr_tr = best_utility_threshold(tr_slices, y_tr, pr_tr)
            h_auc = float(roc_auc_score(y_b, pr_te))
            h_pr = float(average_precision_score(y_b, pr_te))
            p_auc, p_pr = patient_level_metrics(b_slices, y_b, pr_te)
            util_b = normalized_utility_score(b_slices, y_b, pr_te, thr_tr)
            print(f"{nm:<28} | {h_auc:7.4f} | {h_pr:7.4f} | {p_auc:7.4f} | {p_pr:7.4f} | {util_b:+11.4f}")


if __name__ == "__main__":
    run_sepsis_benchmark()
