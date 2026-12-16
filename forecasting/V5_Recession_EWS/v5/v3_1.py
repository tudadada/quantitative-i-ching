"""V3.1 — bản sửa radar kinh tế V3, đúng theo PREREGISTRATION_V3_1.md (không chỉnh sau khi xem kết quả).

Lõi tính toán là FuzzyHypercubeEngine của V3 (bản sao nguyên văn trong v3_frozen/), chỉ đổi:
  - đầu vào 4 hào (đường cong dài−3 tháng min 18 tháng; thắt chặt Δ12 lãi suất 3 tháng;
    lạm phát bất thường so với trung vị 120 tháng; tín dụng Δ6 BAA chỉ cho Mỹ)
  - luật cảnh báo: risk ≥ 0.45 HOẶC (δ_đường cong ≥ 0.45 VÀ ≥1 hào khác δ ≥ 0.45)
"""

import os
import sys
from typing import Dict, List, Optional
import numpy as np
import pandas as pd

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_HERE, "v3_frozen"))
from core.engine_v3 import AxisBounds, CouplingMode, FuzzyHypercubeEngine, PolarityMode  # noqa: E402

RISK_THR = 0.45
DELTA_THR = 0.45
C2_THR = 0.40  # quy đổi từ +0.16 của T10Y2Y (xem PREREGISTRATION_V3_1.md mục 4)


def build_axes(with_credit: bool) -> List[AxisBounds]:
    axes = [
        AxisBounds("Curve_min18", -1.0, 2.0, 1.0, polarity=PolarityMode.OneSidedLow),
        AxisBounds("Tight12_3M", 0.0, 3.0, 1.0, polarity=PolarityMode.OneSidedHigh),
        AxisBounds("Infl_surprise", -1.0, 3.0, 1.0, polarity=PolarityMode.OneSidedHigh),
    ]
    if with_credit:
        axes.append(AxisBounds("BAA_chg6", -0.5, 1.5, 1.0, polarity=PolarityMode.OneSidedHigh))
    return axes


def make_features(df: pd.DataFrame) -> pd.DataFrame:
    """df cần: ym (YYYY-MM), long, short, cpi_yoy, rec; tuỳ chọn baa."""
    out = df.copy().sort_values("ym").reset_index(drop=True)
    out["spread"] = out["long"] - out["short"]
    out["curve_min18"] = out["spread"].rolling(18, min_periods=18).min()
    out["tight12"] = out["short"].diff(12)
    med = out["cpi_yoy"].shift(1).rolling(120, min_periods=60).median()
    out["infl_surprise"] = out["cpi_yoy"] - med
    if "baa" in out.columns:
        out["baa_chg6"] = out["baa"].diff(6)
    return out


def run_engine(feat: pd.DataFrame) -> pd.DataFrame:
    with_credit = "baa_chg6" in feat.columns
    cols = ["curve_min18", "tight12", "infl_surprise"] + (["baa_chg6"] if with_credit else [])
    eng = FuzzyHypercubeEngine(build_axes(with_credit), CouplingMode.StructuralPriorBlend)
    X = feat[cols].values.astype(float)
    n, k = X.shape
    risk = np.full(n, np.nan)
    deltas = np.full((n, k), np.nan)
    for t in range(1, n):
        if not (np.isfinite(X[t]).all() and np.isfinite(X[t - 1]).all()):
            continue
        res = eng.infer(X[t], X[t] - X[t - 1], top_k=1)
        risk[t] = float(res.system_risk)
        deltas[t] = res.delta[:k]
    out = feat.copy()
    out["v31_risk"] = risk
    for i, c in enumerate(cols):
        out[f"delta_{c}"] = deltas[:, i]
    curve_hit = deltas[:, 0] >= DELTA_THR
    other_hit = (deltas[:, 1:] >= DELTA_THR).any(axis=1)
    alarm = (risk >= RISK_THR) | (curve_hit & other_hit)
    out["v31_alarm"] = np.where(np.isfinite(risk), alarm, np.nan)
    # Đối chứng
    out["c1_alarm"] = np.where(out["curve_min18"].notna(), out["curve_min18"] < 0.0, np.nan)
    out["c2_alarm"] = np.where(out["spread"].notna(), out["spread"] < C2_THR, np.nan)
    # Trễ 1 tháng
    for c in ["v31_alarm", "c1_alarm", "c2_alarm", "v31_risk"]:
        out[f"{c}_lag1"] = out[c].shift(1)
    out["neg_spread_lag1"] = -out["spread"].shift(1)
    # Nhãn
    rec = out["rec"].values.astype(float)
    y = np.full(n, np.nan)
    for t in range(n - 12):
        fut = rec[t + 1: t + 13]
        if np.isfinite(rec[t]) and np.isfinite(fut).all():
            y[t] = 1.0 if (rec[t] == 0 and fut.max() == 1) else 0.0
    out["y"] = y
    prev = np.r_[np.nan, rec[:-1]]
    out["rec_start"] = (rec == 1) & (prev == 0)
    return out


def evaluate(out: pd.DataFrame, rules: Dict[str, str], country: str) -> List[dict]:
    valid_all = out[[c for c in rules.values()]].notna().all(axis=1)
    ev = out[out["y"].notna() & (out["rec"] == 0) & valid_all]
    years = len(ev) / 12.0
    rows = []
    starts = [s for s in np.where(out["rec_start"].values)[0]
              if s >= 12 and out.loc[s - 12: s - 1, list(rules.values())].notna().all(axis=1).all()]
    for name, col in rules.items():
        alarm = ev[col].astype(bool).values
        fa = int((alarm & (ev["y"].values == 0)).sum())
        leads = []
        for s in starts:
            win = out.loc[s - 12: s - 1, col].astype(bool).values
            hit = np.where(win)[0]
            leads.append(int(12 - hit[0]) if len(hit) else 0)
        rows.append({
            "country": country, "rule": name, "n_recessions": len(starts),
            "detected": int(sum(l > 0 for l in leads)),
            "median_lead_months": float(np.median([l for l in leads if l > 0])) if any(l > 0 for l in leads) else 0.0,
            "false_alarm_months": fa, "eval_years": years,
            "false_alarm_months_per_decade": fa / max(years, 1e-9) * 10.0,
            "recession_starts": ";".join(out["ym"].iloc[s] for s in starts),
            "leads": ";".join(str(l) for l in leads),
        })
    return rows
