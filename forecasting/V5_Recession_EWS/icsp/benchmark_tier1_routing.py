"""Đo hiệu năng thực tế của Định tuyến Tầng 1 ICSP v0.6 trên toàn bộ tập kiểm tra ngoài mẫu:
1) Bơm công nghiệp SKAB (toàn bộ điểm t >= 112 ngoài 3 lần chạy huấn luyện)
2) Nước cửa sông USGS Hackberry Bay (toàn bộ dữ liệu từ 2025-01 trở đi)
3) Hồi sức tích cực PhysioNet 2019 (toàn bộ các giờ nằm viện t >= 6 của các bệnh nhân > 1000)

Chạy:
    python icsp/benchmark_tier1_routing.py
"""
import json
import os
import sys
from collections import Counter
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_6 as E6  # noqa: E402
from icsp.h6 import h6_build as H6B  # noqa: E402
from icsp.h78 import h78_build as H78B  # noqa: E402
from icsp.router import RouterConfig, build_handoff, route_message  # noqa: E402


def _resolve_data_dir() -> str:
    default_data = os.path.join(os.path.dirname(ROOT), "fuzzy_hypercube_platform", "benchmarks", "data")
    return os.environ.get("BENCH_DATA", default_data)


def _evaluate_stream(
    name: str,
    reg: dict,
    samples: List[Tuple[int, dict, float, dict]],
    calibrated: bool,
    cfg: RouterConfig,
) -> dict:
    """samples: list of (y_true, values_dict, p_event, j_raw_dict)."""
    routes = Counter()
    ys, ps = [], []
    fast_total = fast_pos = 0
    fast_low_total = fast_low_pos = 0
    len_j, len_handoff, len_full_v6 = [], [], []

    for y, vals, p, j_msg in samples:
        msg = E6.encode(
            reg,
            vals,
            model={"name": f"{name}_lr", "p_event": round(float(p), 3), "calibrated": calibrated},
            as_of="T",
            with_label=False,
        )
        rr = route_message(msg, reg, config=cfg, validate=True)
        h_env = build_handoff(msg, rr)
        routes[rr["route"]] += 1
        ys.append(int(y))
        ps.append(float(p))

        if rr["route"] in ("PASS", "AUTO_ACTION"):
            fast_total += 1
            fast_pos += int(y == 1)
            if (rr["action_band"] or 0) == 0:
                fast_low_total += 1
                fast_low_pos += int(y == 1)

        len_j.append(len(json.dumps(j_msg, ensure_ascii=False)))
        len_full_v6.append(len(json.dumps(msg, ensure_ascii=False)))
        len_handoff.append(len(json.dumps(h_env["payload"], ensure_ascii=False)))

    n = len(samples)
    ys_arr, ps_arr = np.array(ys), np.array(ps)
    avg_j = float(np.mean(len_j))
    avg_v6 = float(np.mean(len_full_v6))
    avg_two_phase = float(np.mean(len_handoff))
    pos_total = int(ys_arr.sum())

    return {
        "domain": name,
        "N": n,
        "pos": pos_total,
        "pos_rate": round(float(ys_arr.mean()), 4),
        "AUC": round(float(roc_auc_score(ys_arr, ps_arr)), 3),
        "Brier": round(float(np.mean((ps_arr - ys_arr) ** 2)), 4),
        "routes": dict(routes),
        "tier1_handled_pct": round(100.0 * (routes["PASS"] + routes["AUTO_ACTION"]) / n, 1),
        "inspect_pct": round(100.0 * routes["LLM_DEEP_INSPECT"] / n, 1),
        "escalate_missing_pct": round(100.0 * routes["ESCALATE_MISSING"] / n, 1),
        "fast_low_n": fast_low_total,
        "fast_low_fn": fast_low_pos,
        "fast_low_fn_rate": round(fast_low_pos / fast_low_total, 4) if fast_low_total else 0.0,
        "len_J_avg": round(avg_j, 1),
        "len_v6_full_avg": round(avg_v6, 1),
        "len_v6_2phase_avg": round(avg_two_phase, 1),
        "bytes_saved_vs_J_pct": round(100.0 * (1.0 - avg_two_phase / avg_j), 1),
    }


def eval_skab(data_dir: str, cfg: RouterConfig) -> dict:
    H6B.SKAB = os.path.join(data_dir, "skab")
    reg = E6.load_registry("skab_pump@2")
    runs = H6B.load_runs()
    tr = [r for r in runs if r["id"] in H6B.FEW]
    Xtr = np.vstack([r["xml"][H6B.W :] for r in tr])
    ytr = np.concatenate([r["y"][H6B.W :] for r in tr])
    sc = StandardScaler().fit(Xtr)
    lr = LogisticRegression(C=0.05, max_iter=2000).fit(sc.transform(Xtr), ytr)

    samples = []
    for r in runs:
        if r["id"] in H6B.FEW:
            continue
        probs = lr.predict_proba(sc.transform(r["xml"]))[:, 1]
        ze_vals = {k: r["ze"][col].values for k, col in H6B.COLS.items()}
        for t in range(112, len(r["y"])):
            vals = {k: float(ze_vals[k][t]) for k in H6B.COLS}
            p = float(probs[t])
            j_msg = {
                "source": "SKAB pump sensors",
                "as_of": "T",
                "model": {"name": "logreg_fewshot", "p_anomaly": round(p, 2)},
                "z_scores": {c: [round(float(v), 3) for v in ze_vals[k][t - 11 : t + 1]] for k, c in H6B.COLS.items()},
            }
            samples.append((int(r["y"][t]), vals, p, j_msg))
    return _evaluate_stream("SKAB_pump_full_OOS", reg, samples, calibrated=True, cfg=cfg)


def eval_water(data_dir: str, cfg: RouterConfig) -> dict:
    reg = E6.load_registry("usgs_estuary@2")
    df = pd.read_csv(os.path.join(data_dir, "usgs_water", "hackberry_073802512_hourly.csv"))
    for c in H78B.WATER_COLS.values():
        df[c] = df[c].ffill(limit=6)
    df["do_chg6"] = df["do_mgl"] - df["do_mgl"].shift(6)
    df["do_chg24"] = df["do_mgl"] - df["do_mgl"].shift(24)
    df["do_range24"] = df["do_mgl"].rolling(24).max() - df["do_mgl"].rolling(24).min()
    ts = pd.to_datetime(df["time"])
    for nm, v, per in [("hod", ts.dt.hour, 24.0), ("doy", ts.dt.dayofyear, 365.25)]:
        df[f"{nm}_sin"], df[f"{nm}_cos"] = np.sin(2 * np.pi * v / per), np.cos(2 * np.pi * v / per)
    do = df["do_mgl"].values
    y = np.full(len(df), np.nan)
    for i in range(len(df) - 12):
        seg = do[i + 1 : i + 13]
        if np.all(np.isfinite(seg)):
            y[i] = float(seg.min() < 5.0)
    df["y"] = y
    feats = list(H78B.WATER_COLS.values()) + ["do_chg6", "do_chg24", "do_range24", "hod_sin", "hod_cos", "doy_sin", "doy_cos"]
    ok = df[feats + ["y"]].notna().all(axis=1)
    tr = df[ok & (df["time"] < "2025-01-01")]
    sc = StandardScaler().fit(tr[feats])
    lr = LogisticRegression(C=0.2, max_iter=3000).fit(sc.transform(tr[feats]), tr["y"].astype(int))
    te_idx = df.index[ok & (df["time"] >= "2025-01-01") & (df.index >= 24)]

    probs = lr.predict_proba(sc.transform(df.loc[te_idx, feats]))[:, 1]
    col_arrays = {c: df[c].values for c in H78B.WATER_COLS.values()}
    samples = []
    for pos_i, t in enumerate(te_idx):
        vals = {k: float(col_arrays[c][t]) for k, c in H78B.WATER_COLS.items()}
        p = float(probs[pos_i])
        j_msg = {
            "source": "USGS 073802512",
            "as_of": "T",
            "model": {"name": "logreg_hypoxia12h", "p_hypoxia_12h": round(p, 2)},
            "series": {c: [None if not np.isfinite(v) else round(float(v), 2) for v in col_arrays[c][t - 11 : t + 1]] for c in H78B.WATER_COLS.values()},
        }
        samples.append((int(df.at[t, "y"]), vals, p, j_msg))
    return _evaluate_stream("USGS_water_2025_OOS", reg, samples, calibrated=True, cfg=cfg)


def eval_sepsis(data_dir: str, cfg: RouterConfig) -> dict:
    reg = E6.load_registry("icu_sepsis@2")
    df = pd.read_csv(os.path.join(data_dir, "physionet2019", "icu_cohort_1500.csv")).sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)
    raw = [c for c in H78B.SEPSIS_MAP.values() if c] + ["Temp", "WBC"]
    df[raw] = df.groupby("patient_id")[raw].ffill(limit=24)
    df["temp_dev"] = df["Temp"] - 37.0
    df["wbc_dev"] = df["WBC"] - 8.0
    col = {k: (v or k) for k, v in H78B.SEPSIS_MAP.items()}
    X18 = df[[col[k] for k in H78B.SEPSIS_MAP]]
    pids = sorted(df["patient_id"].unique())
    trm = df["patient_id"].isin(pids[:1000])
    med = X18[trm].median()
    Xf = pd.concat([X18.fillna(med), X18.isna().astype(float).add_suffix("_miss"), df[["ICULOS"]]], axis=1)
    sc = StandardScaler().fit(Xf[trm])
    lr = LogisticRegression(C=0.1, max_iter=5000).fit(sc.transform(Xf[trm]), df.loc[trm, "SepsisLabel"])
    pid_first = df.groupby("patient_id").cumcount()
    te_idx = df.index[(~trm) & (pid_first >= 6)]

    probs = lr.predict_proba(sc.transform(Xf.loc[te_idx]))[:, 1]
    ys_col = df["SepsisLabel"].values
    val_cols = {k: df[col[k]].values for k in H78B.SEPSIS_MAP}
    raw_cols = {k: df[H78B.SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC")].values for k in H78B.SEPSIS_MAP}

    samples = []
    for pos_i, t in enumerate(te_idx):
        vals = {k: (None if pd.isna(val_cols[k][t]) else float(val_cols[k][t])) for k in H78B.SEPSIS_MAP}
        p = float(probs[pos_i])
        j_msg = {
            "source": "PhysioNet 2019",
            "as_of": "T",
            "model": {"name": "logreg_sepsis", "p_sepsis": round(p, 3)},
            "series": {
                (H78B.SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC")): [
                    None if pd.isna(v) else round(float(v), 2) for v in raw_cols[k][t - 5 : t + 1]
                ]
                for k in H78B.SEPSIS_MAP
            },
        }
        samples.append((int(ys_col[t]), vals, p, j_msg))
    return _evaluate_stream("PhysioNet_ICU_500pt_OOS", reg, samples, calibrated=True, cfg=cfg)


def main() -> None:
    data_dir = _resolve_data_dir()
    cfg = RouterConfig()
    results = []
    if os.path.exists(os.path.join(data_dir, "skab")):
        results.append(eval_skab(data_dir, cfg))
    if os.path.exists(os.path.join(data_dir, "usgs_water", "hackberry_073802512_hourly.csv")):
        results.append(eval_water(data_dir, cfg))
    if os.path.exists(os.path.join(data_dir, "physionet2019", "icu_cohort_1500.csv")):
        results.append(eval_sepsis(data_dir, cfg))

    for res in results:
        print(f"\n=== {res['domain']} (N={res['N']}, pos={res['pos']} [{res['pos_rate']*100:.2f}%], AUC={res['AUC']}, Brier={res['Brier']}) ===")
        print(f"  Tuyến: {res['routes']}")
        print(f"  Tầng 1 xử lý (PASS+AUTO): {res['tier1_handled_pct']}% | Đẩy LLM (pull_body): {res['inspect_pct']}% | Escalate thiếu: {res['escalate_missing_pct']}%")
        print(f"  An toàn fast-path mức 0 (PASS / AUTO=0): {res['fast_low_fn']}/{res['fast_low_n']} dương tính ({res['fast_low_fn_rate']*100:.2f}%)")
        print(f"  Độ dài TB (ký tự): J={res['len_J_avg']} | v0.6 full={res['len_v6_full_avg']} | v0.6 2-pha={res['len_v6_2phase_avg']} (giảm {res['bytes_saved_vs_J_pct']}% so với J)")


if __name__ == "__main__":
    main()
