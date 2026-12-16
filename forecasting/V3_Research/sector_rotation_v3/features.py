"""Causal feature engineering for US Sector Rotation (2004-2026, ~22 years)."""

import os
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
MACRO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "economic_radar_v3", "data", "macro")

ASSETS: List[str] = ["XLK", "XLE", "XLF", "XLU", "XLI", "GLD", "TLT"]
ALL_SYMS: List[str] = ["SPY"] + ASSETS + ["VIX", "TNX", "IRX", "DXY"]


def _load_macro_lagged() -> pd.DataFrame:
    """Load monthly FRED series and shift by 1 month to avoid publication look-ahead."""
    def _fred(name: str) -> pd.DataFrame:
        d = pd.read_csv(os.path.join(MACRO_DIR, f"{name}.csv"))
        d.columns = ["date", "val"]
        d["val"] = pd.to_numeric(d["val"], errors="coerce")
        d["ym"] = d["date"].str.slice(0, 7)
        return d.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})

    m = _fred("CPIAUCSL").merge(_fred("BAA10YM"), on="ym", how="inner").merge(_fred("T10Y2Y"), on="ym", how="inner")
    m = m.sort_values("ym").reset_index(drop=True)
    m["cpi_yoy"] = m["CPIAUCSL"].pct_change(12) * 100.0
    # Strict 1-month publication lag: month T's macro print is only usable starting month T+1
    m["cpi_yoy_lag1"] = m["cpi_yoy"].shift(1)
    m["baa_lag1"] = m["BAA10YM"].shift(1)
    m["t10y2y_lag1"] = m["T10Y2Y"].shift(1)
    return m[["ym", "cpi_yoy_lag1", "baa_lag1", "t10y2y_lag1"]].dropna()


def load_sector_dataset() -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Load daily aligned prices (2004-11 -> 2026-11), macro drivers, and per-asset causal features."""
    df = None
    for sym in ALL_SYMS:
        sub = pd.read_csv(os.path.join(DATA_DIR, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df = sub if df is None else df.merge(sub, on="date", how="inner" if sym in ("SPY", "GLD", "TLT") else "left")

    df = df.sort_values("date").ffill().reset_index(drop=True)
    df["ym"] = df["date"].str.slice(0, 7)
    mac = _load_macro_lagged()
    df = df.merge(mac, on="ym", how="left").ffill()

    # 6 Macro/Market Hypercube features (strictly causal)
    macro_f = pd.DataFrame({"date": df["date"]})
    macro_f["vix_lvl"] = df["VIX"]
    macro_f["vix_chg20"] = df["VIX"].diff(20)
    macro_f["curve_10y_3m"] = df["TNX"] - df["IRX"]
    macro_f["tnx_chg20"] = df["TNX"].diff(20)
    macro_f["dxy_ret20"] = df["DXY"].pct_change(20) * 100.0
    spy_pk60 = df["SPY"].rolling(60, min_periods=1).max()
    macro_f["spy_dd60"] = (spy_pk60 - df["SPY"]) / np.maximum(spy_pk60, 1e-9) * 100.0

    # Extra macro context for regression/ML competitors
    macro_f["spy_ret20"] = df["SPY"].pct_change(20) * 100.0
    macro_f["spy_ret60"] = df["SPY"].pct_change(60) * 100.0
    macro_f["gld_tlt_rel20"] = (df["GLD"] / df["TLT"]).pct_change(20) * 100.0
    macro_f["cpi_yoy_lag1"] = df["cpi_yoy_lag1"]
    macro_f["baa_lag1"] = df["baa_lag1"]

    asset_feats: Dict[str, pd.DataFrame] = {}
    for sym in ASSETS:
        p = df[sym]
        af = pd.DataFrame({"date": df["date"]})
        af["ret_5"] = p.pct_change(5)
        af["ret_10"] = p.pct_change(10)
        af["ret_20"] = p.pct_change(20)
        af["ret_60"] = p.pct_change(60)
        af["ret_120"] = p.pct_change(120)
        af["rel_20"] = af["ret_20"] - df["SPY"].pct_change(20)
        af["rel_60"] = af["ret_60"] - df["SPY"].pct_change(60)
        af["rel_120"] = af["ret_120"] - df["SPY"].pct_change(120)
        vol20 = p.pct_change().rolling(20).std() * np.sqrt(252.0)
        vol60 = p.pct_change().rolling(60).std() * np.sqrt(252.0)
        af["vol_20"] = np.maximum(vol20, 0.03)
        af["vol_60"] = np.maximum(vol60, 0.03)
        af["sharpe_20"] = af["ret_20"] / (af["vol_20"] * np.sqrt(20.0 / 252.0))
        af["sharpe_60"] = af["ret_60"] / (af["vol_60"] * np.sqrt(60.0 / 252.0))
        af["sharpe_120"] = af["ret_120"] / (af["vol_60"] * np.sqrt(120.0 / 252.0))
        pk60 = p.rolling(60, min_periods=1).max()
        af["dd_60"] = (pk60 - p) / np.maximum(pk60, 1e-9)
        ma50 = p.rolling(50).mean()
        ma200 = p.rolling(200).mean()
        af["ma_z50"] = (p - ma50) / (ma50 * af["vol_20"] * np.sqrt(50.0 / 252.0))
        af["ma_z200"] = (p - ma200) / (ma200 * af["vol_60"] * np.sqrt(200.0 / 252.0))
        # Target labels (ONLY for historical training & evaluation — never leaked into t!)
        af["fwd_ret_20"] = p.shift(-20) / p - 1.0
        af["fwd_ret_10"] = p.shift(-10) / p - 1.0
        asset_feats[sym] = af

    # Valid warmup drop (200d MA + 120d lags -> start cleanly after index 210)
    valid_mask = pd.Series(True, index=df.index)
    for col in ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60", "cpi_yoy_lag1"]:
        valid_mask &= macro_f[col].notna()
    for sym in ASSETS:
        valid_mask &= asset_feats[sym]["ma_z200"].notna()

    start_idx = int(np.where(valid_mask)[0][0])
    df = df.iloc[start_idx:].reset_index(drop=True)
    macro_f = macro_f.iloc[start_idx:].reset_index(drop=True)
    for sym in ASSETS:
        asset_feats[sym] = asset_feats[sym].iloc[start_idx:].reset_index(drop=True)

    return df, macro_f, asset_feats
