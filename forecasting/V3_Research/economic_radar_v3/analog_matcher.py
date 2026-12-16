"""Historical Analog Matcher for both Daily Market Radar and Monthly Real-Economy Macro."""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd


def _fwd_spy_metrics(spy_arr: np.ndarray, t_idx: int) -> Dict[str, float]:
    p0 = spy_arr[t_idx]
    out: Dict[str, float] = {}
    for h in (20, 60, 120):
        if t_idx + h < len(spy_arr):
            seg = spy_arr[t_idx + 1 : t_idx + h + 1]
            out[f"ret_{h}"] = float((spy_arr[t_idx + h] / p0 - 1.0) * 100.0)
            out[f"min_dd_{h}"] = float((np.min(seg) / p0 - 1.0) * 100.0)
        else:
            out[f"ret_{h}"] = float("nan")
            out[f"min_dd_{h}"] = float("nan")
    return out


def find_market_analogs(
    walk_df: pd.DataFrame,
    f_df: pd.DataFrame,
    latest_snap: Dict,
    min_gap: int = 25,
) -> Dict:
    """Extract past Market Radar episodes matching current financial cluster profile."""
    spy_arr = f_df["SPY_c"].values.astype(float)
    cred_now = latest_snap["clusters"][3]["risk"]
    rate_now = latest_snap["clusters"][2]["risk"]
    eq_now = latest_snap["clusters"][0]["risk"]
    vol_now = latest_snap["clusters"][1]["risk"]

    if eq_now >= 0.55 and vol_now >= 0.45 and cred_now < 0.45 and rate_now < 0.45:
        pattern_name = "Hoảng loạn Cổ phiếu + Biến động, Tín dụng & Lãi suất vẫn êm"
        mask = (
            (walk_df["us_risk"] >= 0.55)
            & (walk_df["eq_risk"] >= 0.55)
            & (walk_df["vol_risk"] >= 0.45)
            & (walk_df["rate_risk"] < 0.45)
            & (walk_df["cred_risk"] < 0.45)
        )
    elif latest_snap["us_risk"] >= 0.55:
        pattern_name = "Căng thẳng hệ thống (Tín dụng hoặc Lãi suất cùng đỏ >= 55%)"
        mask = (walk_df["us_risk"] >= 0.55) & ((walk_df["cred_risk"] >= 0.55) | (walk_df["rate_risk"] >= 0.55))
    else:
        pattern_name = "Trạng thái bình ổn (US Risk < 45%)"
        mask = walk_df["us_risk"] < 0.45

    # Exclude the last 10 trading days (ongoing current episode) from historical analogs
    hist_mask = mask & (walk_df["t"] < len(f_df) - 10)
    episodes: List[Dict] = []
    last_t = -999
    for idx in walk_df.index[hist_mask]:
        t = int(walk_df.loc[idx, "t"])
        if t - last_t >= min_gap:
            row = walk_df.loc[idx].to_dict()
            row.update(_fwd_spy_metrics(spy_arr, t))
            episodes.append(row)
            last_t = t

    ep_df = pd.DataFrame(episodes)
    summary = {}
    if len(ep_df) > 0:
        for h in (20, 60, 120):
            sub = ep_df.dropna(subset=[f"ret_{h}"])
            if len(sub) > 0:
                summary[f"{h}d"] = {
                    "n": int(len(sub)),
                    "avg_ret": float(sub[f"ret_{h}"].mean()),
                    "median_ret": float(sub[f"ret_{h}"].median()),
                    "win_rate": float((sub[f"ret_{h}"] > 0).mean() * 100.0),
                    "avg_max_further_dd": float(sub[f"min_dd_{h}"].mean()),
                }

    return {
        "pattern_name": pattern_name,
        "episodes": episodes,
        "summary": summary,
    }


def _enrich_recession_outcomes(m: pd.DataFrame) -> pd.DataFrame:
    df = m.copy()
    usrec = df["USREC"].values
    n = len(df)
    rec12 = np.full(n, np.nan)
    rec24 = np.full(n, np.nan)
    m_to_rec = np.full(n, np.nan)
    for i in range(n):
        if i + 12 < n:
            rec12[i] = float(np.max(usrec[i + 1 : i + 13]) > 0.5)
        if i + 24 < n:
            rec24[i] = float(np.max(usrec[i + 1 : i + 25]) > 0.5)
        fut = np.where(usrec[i + 1 :] > 0.5)[0]
        if len(fut) > 0:
            m_to_rec[i] = float(fut[0] + 1)
    df["rec_12m"] = rec12
    df["rec_24m"] = rec24
    df["months_to_rec"] = m_to_rec
    df["cpi_12m_later"] = df["cpi_yoy"].shift(-12)
    df["unrate_12m_later"] = df["UNRATE"].shift(-12)
    df["fed_12m_later"] = df["FEDFUNDS"].shift(-12)
    return df


def find_macro_analogs(
    m_df: pd.DataFrame,
    latest_macro: Dict,
    cutoff_ym: str = "2025-01",
    top_k: int = 8,
) -> Dict:
    """Find historical US macro episodes matching current inflation, yield curve, and Fed cycle."""
    df = _enrich_recession_outcomes(m_df)
    hist = df[(df["ym"] < cutoff_ym) & (df["USREC"] == 0)].copy()

    # 1. Rule-matched structural analogs (non-recession, CPI>=3.3%, thin curve, calm credit)
    cpi_thr = 3.3 if latest_macro["cpi_yoy"] >= 3.3 else 2.0
    rule_cand = hist[
        (hist["cpi_yoy"] >= cpi_thr)
        & (hist["T10Y2Y"] >= -0.10)
        & (hist["T10Y2Y"] <= 0.75)
        & (hist["BAA10YM"] <= 2.30)
        & (hist["fed_tight12"] <= 0.60)
    ]
    rule_episodes: List[Dict] = []
    last_i = -999
    for idx, r in rule_cand.iterrows():
        if idx - last_i >= 6:
            last_i = idx
            rule_episodes.append({
                "ym": str(r["ym"]),
                "t10y2y": float(r["T10Y2Y"]),
                "fed_tight12": float(r["fed_tight12"]),
                "cpi_yoy": float(r["cpi_yoy"]),
                "unrate": float(r["UNRATE"]),
                "indpro_yoy": float(r["indpro_yoy"]),
                "baa10ym": float(r["BAA10YM"]),
                "rec_12m": None if pd.isna(r["rec_12m"]) else bool(r["rec_12m"] > 0.5),
                "rec_24m": None if pd.isna(r["rec_24m"]) else bool(r["rec_24m"] > 0.5),
                "months_to_rec": None if pd.isna(r["months_to_rec"]) else int(r["months_to_rec"]),
                "cpi_12m_later": None if pd.isna(r["cpi_12m_later"]) else float(r["cpi_12m_later"]),
                "unrate_12m_later": None if pd.isna(r["unrate_12m_later"]) else float(r["unrate_12m_later"]),
            })

    # 2. Nearest standardized 6-factor macro neighbors
    cols = ["T10Y2Y", "fed_tight12", "cpi_yoy", "UNRATE", "indpro_yoy", "BAA10YM"]
    mu, sd = hist[cols].mean(), hist[cols].std()
    target = pd.Series({
        "T10Y2Y": latest_macro["t10y2y_latest"],
        "fed_tight12": latest_macro["fed_tight12"],
        "cpi_yoy": latest_macro["cpi_yoy"],
        "UNRATE": latest_macro["unrate"],
        "indpro_yoy": latest_macro["indpro_yoy"],
        "BAA10YM": latest_macro["baa10ym"],
    })
    hist["dist"] = np.sqrt((((hist[cols] - mu) / sd - (target - mu) / sd) ** 2).sum(axis=1))
    nearest: List[Dict] = []
    picked_idx: List[int] = []
    for idx, r in hist.sort_values("dist").iterrows():
        if all(abs(idx - p) >= 8 for p in picked_idx):
            picked_idx.append(idx)
            nearest.append({
                "ym": str(r["ym"]),
                "dist": float(r["dist"]),
                "t10y2y": float(r["T10Y2Y"]),
                "cpi_yoy": float(r["cpi_yoy"]),
                "unrate": float(r["UNRATE"]),
                "rec_12m": None if pd.isna(r["rec_12m"]) else bool(r["rec_12m"] > 0.5),
                "rec_24m": None if pd.isna(r["rec_24m"]) else bool(r["rec_24m"] > 0.5),
                "months_to_rec": None if pd.isna(r["months_to_rec"]) else int(r["months_to_rec"]),
            })
        if len(nearest) >= top_k:
            break

    return {
        "rule_episodes": rule_episodes,
        "nearest_neighbors": nearest,
    }
