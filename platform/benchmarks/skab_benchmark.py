"""Real-World Industrial Benchmark on SKAB (34 labeled runs, 37,401 ticks).

Evaluates:
  Protocol A: Pure Unsupervised Streaming (0 fault labels, 100-tick startup baseline per run)
    - Max |Z-Score|
    - Mahalanobis Distance
    - Isolation Forest
    - Pure Unsupervised V3.0 (macro system_risk + tension)
    - Plus Operational Alarm Metrics (IncidentManager hysteresis vs raw tick thresholding)
  Protocol B: Cross-Run Generalization (5-Fold GroupCV across 34 runs + Few-Shot 3-run test)
    - Supervised V3.0 (21-dim / 63-dim non-collinear fuzzy features + Logistic)
    - Raw Normalized + LogisticRegression
    - Raw Normalized + HistGradientBoostingClassifier
    - Hybrid (V3.0 + HistGB)
"""

import os
import sys
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from benchmarks.skab_fetch import DATA_DIR, GROUPS, SENSOR_COLS, fetch_all_skab
from core import (
    AxisSpec,
    ClusterSpec,
    CouplingMode,
    DomainProfile,
    IncidentManager,
    PolarityMode,
    build_network_from_profile,
    extract_noncollinear_features,
)

# 2 physical clusters x 4 axes = 8 SKAB sensors
# Note: in SKAB, faults can push sensors both high (imbalance/temp) and low (valve close/cavitation),
# except vibration RMS which spikes upward on mechanical degradation.
SKAB_ORDER = [
    "Accelerometer1RMS",
    "Accelerometer2RMS",
    "Pressure",
    "Volume Flow RateRMS",
    "Current",
    "Voltage",
    "Temperature",
    "Thermocouple",
]


def build_skab_profile() -> DomainProfile:
    return DomainProfile(
        domain_id="skab_pump",
        title="SKAB Industrial Pump & Valve",
        clusters=[
            ClusterSpec(
                name="Mechanical_Hydraulics",
                axes=[
                    AxisSpec("Accel 1 RMS", "Accelerometer1RMS", PolarityMode.OneSidedHigh),
                    AxisSpec("Accel 2 RMS", "Accelerometer2RMS", PolarityMode.OneSidedHigh),
                    AxisSpec("Pressure", "Pressure", PolarityMode.Symmetric),
                    AxisSpec("Flow Rate", "Volume Flow RateRMS", PolarityMode.Symmetric),
                ],
            ),
            ClusterSpec(
                name="Electrical_Thermal",
                axes=[
                    AxisSpec("Current", "Current", PolarityMode.Symmetric),
                    AxisSpec("Voltage", "Voltage", PolarityMode.Symmetric),
                    AxisSpec("Temperature", "Temperature", PolarityMode.Symmetric),
                    AxisSpec("Thermocouple", "Thermocouple", PolarityMode.Symmetric),
                ],
            ),
        ],
        alpha_fast=0.35,
        alpha_slow=0.03,
        coupling_mode=CouplingMode.StructuralPriorBlend,
        high_threshold=0.52,
        low_threshold=0.30,
        open_streak_required=3,
        resolve_streak_required=4,
    )


def _best_f1(y_true: np.ndarray, scores: np.ndarray) -> Tuple[float, float]:
    best_f, best_thr = 0.0, 0.5
    for q in np.linspace(0.30, 0.92, 25):
        thr = float(np.quantile(scores, q))
        f1 = float(f1_score(y_true, (scores >= thr).astype(int), zero_division=0))
        if f1 > best_f:
            best_f, best_thr = f1, thr
    return best_f, best_thr


def _event_metrics(runs_data: List[Dict], scores_key: str, thr_fn) -> Dict[str, float]:
    """Computes episode-level recall, false alarm rate per 1,000 normal ticks, and median lead/lag."""
    total_episodes = 0
    detected_episodes = 0
    false_alarms = 0
    normal_ticks = 0
    lags = []

    for r in runs_data:
        y = r["y"]
        sc = r[scores_key]
        # Find contiguous anomaly episodes in evaluation slice
        in_ep = False
        ep_start = 0
        episodes = []
        for i, val in enumerate(y):
            if val == 1 and not in_ep:
                in_ep = True
                ep_start = i
            elif val == 0 and in_ep:
                in_ep = False
                episodes.append((ep_start, i - 1))
        if in_ep:
            episodes.append((ep_start, len(y) - 1))

        alerts = thr_fn(r, sc)
        normal_ticks += int((y == 0).sum())
        false_alarms += int((alerts & (y == 0)).sum())

        for s, e in episodes:
            total_episodes += 1
            hit_idx = np.where(alerts[s : e + 1])[0]
            if len(hit_idx) > 0:
                detected_episodes += 1
                lags.append(int(hit_idx[0]))

    return {
        "ep_recall": detected_episodes / max(total_episodes, 1) * 100.0,
        "detected": detected_episodes,
        "total_ep": total_episodes,
        "far_per_1k": false_alarms / max(normal_ticks, 1) * 1000.0,
        "med_lag": float(np.median(lags)) if lags else float("nan"),
    }


def run_skab_benchmark(warmup: int = 100) -> None:
    fetch_all_skab()
    profile = build_skab_profile()

    runs_eval: List[Dict] = []
    skipped_pre_anom = 0

    for grp in ("valve1", "valve2", "other"):
        for fname in GROUPS[grp]:
            path = os.path.join(DATA_DIR, grp, fname)
            df = pd.read_csv(path, sep=";")
            X_raw = df[SKAB_ORDER].values.astype(float)
            y_all = (df["anomaly"] > 0.5).astype(int).values
            if y_all[:warmup].sum() > 0:
                skipped_pre_anom += 1

            # Strictly causal startup baseline [0:warmup]
            X_base = X_raw[:warmup]
            mu0 = X_base.mean(axis=0)
            sd0 = np.maximum(X_base.std(axis=0), 1e-6)
            X_norm = (X_raw - mu0) / sd0
            dX_norm = np.zeros_like(X_norm)
            dX_norm[1:] = X_norm[1:] - X_norm[:-1]
            # Causal rolling 5-tick std normalized by startup std
            roll_std = pd.DataFrame(X_norm).rolling(5, min_periods=1).std().fillna(0.0).values
            X_ml_full = np.hstack([X_norm, np.abs(dX_norm), roll_std])

            # 1) Unsupervised baselines fitted ONLY on [0:warmup]
            z_sc = np.max(np.abs(X_norm), axis=1)

            cov = np.cov(X_norm[:warmup], rowvar=False) + 1e-3 * np.eye(X_norm.shape[1])
            inv_cov = np.linalg.inv(cov)
            mahal_sc = np.sqrt(np.sum((X_norm @ inv_cov) * X_norm, axis=1))

            iso = IsolationForest(n_estimators=100, random_state=42, n_jobs=1).fit(X_norm[:warmup])
            iso_sc = -iso.decision_function(X_norm)

            # 2) Pure Unsupervised V3.0 fitted ONLY on [0:warmup]
            net = build_network_from_profile(profile, history_x=X_raw[:warmup], auto_tune=True, tune_epochs=5)
            flt = profile.create_filter()
            mgr = IncidentManager(
                high_threshold=profile.high_threshold,
                low_threshold=profile.low_threshold,
                open_streak_required=profile.open_streak_required,
                resolve_streak_required=profile.resolve_streak_required,
            )
            # Auto-calibrate hysteresis thresholds strictly on normal startup tail [15:warmup]
            cal_risks = []
            for t in range(warmup):
                xs, dxs = flt.step_flat(X_raw[t], profile.split_sizes, dt_sec=1.0)
                _, mac_c = net.infer_network(xs, dxs, top_k=1)
                if t >= 15:
                    cal_risks.append(float(mac_c.system_risk))
            mgr.auto_calibrate_thresholds(cal_risks)

            # Re-init filter & run strictly causal tick-by-tick over entire run
            flt = profile.create_filter()
            v3_risk = np.zeros(len(X_raw), dtype=float)
            v3_alert = np.zeros(len(X_raw), dtype=bool)
            v3_feat = np.zeros((len(X_raw), (len(profile.clusters) + 1) * 21), dtype=float)
            for t in range(len(X_raw)):
                xs, dxs = flt.step_flat(X_raw[t], profile.split_sizes, dt_sec=1.0)
                sub_r, mac_r = net.infer_network(xs, dxs, top_k=1)
                v3_risk[t] = 0.70 * float(mac_r.system_risk) + 0.30 * float(mac_r.internal_tension)
                v3_feat[t] = extract_noncollinear_features(sub_r, mac_r)
                if t >= warmup:
                    ev = mgr.process_tick(f"{grp}-{fname}", net, sub_r, mac_r)
                    v3_alert[t] = ev["event"] in ("NEW_INCIDENT", "ONGOING")

            sl = slice(warmup, len(X_raw))
            runs_eval.append({
                "id": f"{grp}/{fname}",
                "group": grp,
                "y": y_all[sl],
                "z": z_sc[sl],
                "mahal": mahal_sc[sl],
                "iso": iso_sc[sl],
                "v3_unsup": v3_risk[sl],
                "v3_alert": v3_alert[sl],
                "v3_feat": v3_feat[sl],
                "x_ml": X_ml_full[sl],
            })

    y_all_ev = np.concatenate([r["y"] for r in runs_eval])
    print(f"=== PROTOCOL A: PURE UNSUPERVISED STREAMING (0 FAULT LABELS, warmup={warmup}s/run, pre-anom in warmup={skipped_pre_anom}) ===")
    print(f"Dataset: 34 runs | Eval ticks={len(y_all_ev)} | Positive anomaly rate={y_all_ev.mean()*100:.2f}%\n")
    print(f"{'Model (Unsupervised)':<26} | {'ROC-AUC':>7} | {'PR-AUC':>7} | {'Best-F1':>7} | {'EpRecall':>11} | {'FAR/1k':>7} | {'MedLag(s)':>9}")
    print("-" * 92)

    for name, key in [
        ("Max |Z-Score| (>3.0)", "z"),
        ("Mahalanobis Distance", "mahal"),
        ("Isolation Forest", "iso"),
        ("Pure Unsup V3.0 (Score)", "v3_unsup"),
    ]:
        sc_cat = np.concatenate([r[key] for r in runs_eval])
        auc = float(roc_auc_score(y_all_ev, sc_cat))
        ap = float(average_precision_score(y_all_ev, sc_cat))
        bf1, bthr = _best_f1(y_all_ev, sc_cat)
        if key == "z":
            em = _event_metrics(runs_eval, key, lambda _r, s: s >= 3.0)
        else:
            em = _event_metrics(runs_eval, key, lambda _r, s, t=bthr: s >= t)
        print(
            f"{name:<26} | {auc:7.4f} | {ap:7.4f} | {bf1:7.4f} | "
            f"{em['detected']:2d}/{em['total_ep']:2d} ({em['ep_recall']:4.1f}%) | {em['far_per_1k']:7.1f} | {em['med_lag']:9.1f}"
        )

    # Also evaluate V3.0 + IncidentManager Hysteresis (zero tuning on test threshold!)
    em_h = _event_metrics(runs_eval, "v3_alert", lambda r, _s: r["v3_alert"])
    al_cat = np.concatenate([r["v3_alert"].astype(float) for r in runs_eval])
    f1_h = float(f1_score(y_all_ev, al_cat.astype(int), zero_division=0))
    print(
        f"{'V3.0 + Hysteresis Debounce':<26} | {'--':>7} | {'--':>7} | {f1_h:7.4f} | "
        f"{em_h['detected']:2d}/{em_h['total_ep']:2d} ({em_h['ep_recall']:4.1f}%) | {em_h['far_per_1k']:7.1f} | {em_h['med_lag']:9.1f}"
    )

    # Breakdown by fault category (valve1, valve2, other)
    print("\n--- Unsupervised ROC-AUC / PR-AUC Breakdown by SKAB Fault Category ---")
    for grp in ("valve1", "valve2", "other"):
        sub = [r for r in runs_eval if r["group"] == grp]
        yg = np.concatenate([r["y"] for r in sub])
        parts = []
        for lbl, key in [("Z", "z"), ("Mahal", "mahal"), ("IsoF", "iso"), ("V3", "v3_unsup")]:
            sg = np.concatenate([r[key] for r in sub])
            parts.append(f"{lbl}={roc_auc_score(yg, sg):.3f}/{average_precision_score(yg, sg):.3f}")
        print(f"  {grp:<8} (N={len(yg):5d}, Anom={yg.mean()*100:4.1f}%): " + " | ".join(parts))

    # ==========================================================================
    # PROTOCOL B: CROSS-RUN SUPERVISED GENERALIZATION (5-Fold GroupCV & Few-Shot)
    # ==========================================================================
    X_v3_all = np.vstack([r["v3_feat"] for r in runs_eval])
    X_ml_all = np.vstack([r["x_ml"] for r in runs_eval])
    run_ids = np.concatenate([np.full(len(r["y"]), i) for i, r in enumerate(runs_eval)])

    gkf = GroupKFold(n_splits=5)
    p_v3 = np.zeros(len(y_all_ev))
    p_lg = np.zeros(len(y_all_ev))
    p_gb = np.zeros(len(y_all_ev))
    p_hy = np.zeros(len(y_all_ev))

    for tr_idx, te_idx in gkf.split(X_ml_all, y_all_ev, groups=run_ids):
        sc_v = StandardScaler()
        clf_v = LogisticRegression(C=0.05, max_iter=400).fit(sc_v.fit_transform(X_v3_all[tr_idx]), y_all_ev[tr_idx])
        sc_l = StandardScaler()
        clf_l = LogisticRegression(C=0.05, max_iter=400).fit(sc_l.fit_transform(X_ml_all[tr_idx]), y_all_ev[tr_idx])
        gb = HistGradientBoostingClassifier(
            max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=10.0, random_state=42
        ).fit(X_ml_all[tr_idx], y_all_ev[tr_idx])

        p_v3[te_idx] = clf_v.predict_proba(sc_v.transform(X_v3_all[te_idx]))[:, 1]
        p_lg[te_idx] = clf_l.predict_proba(sc_l.transform(X_ml_all[te_idx]))[:, 1]
        p_gb[te_idx] = gb.predict_proba(X_ml_all[te_idx])[:, 1]
        p_hy[te_idx] = 0.50 * p_v3[te_idx] + 0.50 * p_gb[te_idx]

    print("\n=== PROTOCOL B1: FULL 5-FOLD CROSS-RUN GENERALIZATION (Train ~27 runs -> Test ~7 unseen runs) ===")
    for nm, pr in [
        ("Raw Norm + Logistic", p_lg),
        ("Raw Norm + HistGB", p_gb),
        ("V3.0 Supervised (63-dim)", p_v3),
        ("Hybrid (V3.0 + HistGB)", p_hy),
    ]:
        auc = float(roc_auc_score(y_all_ev, pr))
        ap = float(average_precision_score(y_all_ev, pr))
        bf1, _ = _best_f1(y_all_ev, pr)
        print(f"  {nm:<26} | ROC-AUC={auc:.4f} | PR-AUC={ap:.4f} | Best-F1={bf1:.4f}")

    # Protocol B2: Few-Shot Test (train ONLY on 3 runs: 1 valve1 + 1 valve2 + 1 other/1.csv -> test on 31 unseen runs!)
    few_ids = [i for i, r in enumerate(runs_eval) if r["id"] in ("valve1/0.csv", "valve2/0.csv", "other/5.csv")]
    tr_fs = np.isin(run_ids, few_ids)
    te_fs = ~tr_fs

    sc_v = StandardScaler()
    clf_v_fs = LogisticRegression(C=0.05, max_iter=400).fit(sc_v.fit_transform(X_v3_all[tr_fs]), y_all_ev[tr_fs])
    sc_l = StandardScaler()
    clf_l_fs = LogisticRegression(C=0.05, max_iter=400).fit(sc_l.fit_transform(X_ml_all[tr_fs]), y_all_ev[tr_fs])
    gb_fs = HistGradientBoostingClassifier(
        max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=10.0, random_state=42
    ).fit(X_ml_all[tr_fs], y_all_ev[tr_fs])

    pv_fs = clf_v_fs.predict_proba(sc_v.transform(X_v3_all[te_fs]))[:, 1]
    pl_fs = clf_l_fs.predict_proba(sc_l.transform(X_ml_all[te_fs]))[:, 1]
    pg_fs = gb_fs.predict_proba(X_ml_all[te_fs])[:, 1]
    ph_fs = 0.50 * pv_fs + 0.50 * pg_fs
    y_fs = y_all_ev[te_fs]

    print("\n=== PROTOCOL B2: FEW-SHOT TRANSFER (Train ONLY 3 runs -> Test 31 unseen fault runs!) ===")
    for nm, pr in [
        ("Raw Norm + Logistic", pl_fs),
        ("Raw Norm + HistGB", pg_fs),
        ("V3.0 Supervised (63-dim)", pv_fs),
        ("Hybrid (V3.0 + HistGB)", ph_fs),
    ]:
        auc = float(roc_auc_score(y_fs, pr))
        ap = float(average_precision_score(y_fs, pr))
        bf1, _ = _best_f1(y_fs, pr)
        print(f"  {nm:<26} | ROC-AUC={auc:.4f} | PR-AUC={ap:.4f} | Best-F1={bf1:.4f}")


if __name__ == "__main__":
    run_skab_benchmark()
