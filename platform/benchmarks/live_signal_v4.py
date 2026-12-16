"""Compute latest live portfolio allocation & macro regime signals using V4.0 Dense16d + Meta5."""

import os
import sys
from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

RESEARCH_ROOT = os.path.join(os.path.dirname(ROOT_DIR), "Fuzzy_IChing_V3_Research")

from benchmarks.ab_finance_v4 import (
    ASSET_COLS,
    V4_DENSE_16,
    _build_asset_feats,
    _extract_v3_and_v4_macro,
    _load_fred,
    _z_row,
)
from core import PolarityMode


def _score_live_universe(
    label: str,
    df: pd.DataFrame,
    macro_f: pd.DataFrame,
    af: Dict[str, pd.DataFrame],
    assets: List[str],
    cube_cols: List[str],
    extra_cols: List[str],
    pols: List[PolarityMode],
    warmup_cube: int,
    has_def_valve: bool = False,
) -> None:
    _, f4 = _extract_v3_and_v4_macro(macro_f, cube_cols, pols, warmup=warmup_cube, refit=warmup_cube)
    X_v4 = f4[:, V4_DENSE_16]
    X_macro_raw = macro_f[cube_cols + extra_cols].values.astype(float)
    X_asset = np.stack([af[s][ASSET_COLS].values.astype(float) for s in assets], axis=1)
    vol20 = np.stack([af[s]["vol_20"].values.astype(float) for s in assets], axis=1)
    ma200 = np.stack([af[s]["ma_z200"].values.astype(float) for s in assets], axis=1)

    n = len(df)
    horizon = 20
    top_k = 3
    prices = df[assets].values.astype(float)
    fwd_h = np.full((n, len(assets)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd = np.full((n, 1), np.nan)
    ew_fwd[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_excess = fwd_h - ew_fwd
    y_win = (y_excess > 0.0).astype(int)

    # Strictly causal training window up to n - 1 - horizon (closed outcomes only!)
    tr = np.arange(warmup_cube, (n - 1) - horizon + 1, 5)
    tr = tr[np.isfinite(fwd_h[tr]).all(axis=1)]
    if len(tr) > 300:
        tr = tr[-300:]

    t_last = n - 1
    sh_b = 0.25 * X_asset[t_last, :, 8] + 0.45 * X_asset[t_last, :, 9] + 0.30 * X_asset[t_last, :, 10]
    p4 = np.zeros(len(assets))
    r_rd = np.zeros(len(assets))
    for j in range(len(assets)):
        s4 = StandardScaler()
        c4 = LogisticRegression(C=0.2, max_iter=300).fit(s4.fit_transform(X_v4[tr]), y_win[tr, j])
        p4[j] = float(c4.predict_proba(s4.transform(X_v4[t_last : t_last + 1]))[0, 1])

        Xj = np.hstack([X_macro_raw[tr], X_asset[tr, j]])
        sr = StandardScaler()
        rd = Ridge(alpha=150.0).fit(sr.fit_transform(Xj), y_excess[tr, j])
        r_rd[j] = float(rd.predict(sr.transform(np.hstack([X_macro_raw[t_last], X_asset[t_last, j]]).reshape(1, -1)))[0])

    meta = 0.40 * _z_row(p4) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_b)
    picks = np.argsort(meta)[-top_k:]
    w = np.zeros(len(assets))
    iv = 1.0 / vol20[t_last, picks]
    w[picks] = iv / iv.sum()

    v4_risk = float(f4[t_last, 27])
    v4_tens = float(f4[t_last, 24])
    v4_coher = float(f4[t_last, 25])

    print(f"\n=== {label} (As of {df['date'].iloc[t_last]}, Horizon = 20 trading days / ~1 month) ===")
    print(f"V4 Macro State: Risk={v4_risk*100:.1f}% | Tension={v4_tens*100:.1f}% | Coherence={v4_coher*100:.1f}%")

    w_def = w.copy()
    shy_add, gld_add = 0.0, 0.0
    if has_def_valve:
        r_scale = float(np.clip((v4_risk - 0.52) / 0.23, 0.0, 1.0))
        gld_i, shy_i = assets.index("GLD"), assets.index("SHY")
        freed = 0.0
        for j in picks:
            if j == shy_i:
                continue
            if ((sh_b[j] < 0.0) or (ma200[t_last, j] < 0.0)) and r_scale > 0.0:
                both = (sh_b[j] < 0.0) and (ma200[t_last, j] < 0.0)
                cut = min(0.75, (0.65 if both else 0.40) * r_scale)
                d = w_def[j] * cut
                w_def[j] -= d
                freed += d
            elif sh_b[j] < -0.50:
                d = w_def[j] * 0.35
                w_def[j] -= d
                freed += d
        if ma200[t_last, gld_i] > 0.0 and p4[gld_i] >= 0.55:
            shy_add, gld_add = freed * 0.65, freed * 0.35
        else:
            shy_add, gld_add = freed, 0.0
        w_def[shy_i] += shy_add
        w_def[gld_i] += gld_add

    order = np.argsort(meta)[::-1]
    hdr_def = " | DefWt%" if has_def_valve else ""
    print(f"{'Rank':<4} {'Asset':<6} {'Price':>8} | {'MetaWt%':>7}{hdr_def} | {'Meta':>6} | {'V4_P':>6} | {'Ridge20d':>8} | {'ShBlend':>7} | {'Ret60d':>7} | {'MA200z':>6} | {'Vol20':>6}")
    print("-" * (98 + (9 if has_def_valve else 0)))
    for rk, j in enumerate(order, 1):
        def_col = f" | {w_def[j]*100:5.1f}%" if has_def_valve else ""
        print(
            f"#{rk:<3} {assets[j]:<6} {prices[t_last, j]:8.2f} | {w[j]*100:6.1f}%{def_col} | "
            f"{meta[j]:+6.2f} | {p4[j]*100:5.1f}% | {r_rd[j]*100:+7.2f}% | {sh_b[j]:+7.2f} | "
            f"{X_asset[t_last, j, 2]*100:+6.2f}% | {ma200[t_last, j]:+6.2f} | {vol20[t_last, j]*100:5.1f}%"
        )


def run_all_live() -> None:
    sr_dir = os.path.join(RESEARCH_ROOT, "sector_rotation_v3", "data")
    macro_dir = os.path.join(RESEARCH_ROOT, "economic_radar_v3", "data", "macro")

    # 1. US Sector Rotation
    assets_sr = ["XLK", "XLE", "XLF", "XLU", "XLI", "GLD", "TLT"]
    df_sr = None
    for sym in ["SPY"] + assets_sr + ["VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(sr_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df_sr = sub if df_sr is None else df_sr.merge(sub, on="date", how="inner" if sym in ("SPY", "GLD", "TLT") else "left")
    df_sr = df_sr.sort_values("date").ffill().reset_index(drop=True)
    df_sr["ym"] = df_sr["date"].str.slice(0, 7)
    m = _load_fred(macro_dir, "CPIAUCSL").merge(_load_fred(macro_dir, "BAA10YM"), on="ym", how="inner").sort_values("ym").reset_index(drop=True)
    m["cpi_yoy_lag1"] = (m["CPIAUCSL"].pct_change(12) * 100.0).shift(1)
    m["baa_lag1"] = m["BAA10YM"].shift(1)
    df_sr = df_sr.merge(m[["ym", "cpi_yoy_lag1", "baa_lag1"]], on="ym", how="left").ffill()
    mf_sr = pd.DataFrame({
        "date": df_sr["date"],
        "vix_lvl": df_sr["VIX"],
        "vix_chg20": df_sr["VIX"].diff(20),
        "curve_10y_3m": df_sr["TNX"] - df_sr["IRX"],
        "tnx_chg20": df_sr["TNX"].diff(20),
        "dxy_ret20": df_sr["DXY"].pct_change(20) * 100.0,
        "spy_dd60": (df_sr["SPY"].rolling(60, min_periods=1).max() - df_sr["SPY"]) / np.maximum(df_sr["SPY"].rolling(60, min_periods=1).max(), 1e-9) * 100.0,
        "spy_ret20": df_sr["SPY"].pct_change(20) * 100.0,
        "spy_ret60": df_sr["SPY"].pct_change(60) * 100.0,
        "gld_tlt_rel20": (df_sr["GLD"] / df_sr["TLT"]).pct_change(20) * 100.0,
        "cpi_yoy_lag1": df_sr["cpi_yoy_lag1"],
        "baa_lag1": df_sr["baa_lag1"],
    })
    af_sr = _build_asset_feats(df_sr, assets_sr, df_sr["SPY"])
    cc_sr = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
    ec_sr = ["spy_ret20", "spy_ret60", "gld_tlt_rel20", "cpi_yoy_lag1", "baa_lag1"]
    pol_sr = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]
    valid = pd.Series(True, index=df_sr.index)
    for c in cc_sr + ec_sr: valid &= mf_sr[c].notna()
    for s in assets_sr: valid &= af_sr[s]["ma_z200"].notna()
    si = int(np.where(valid)[0][0])
    df_sr = df_sr.iloc[si:].reset_index(drop=True); mf_sr = mf_sr.iloc[si:].reset_index(drop=True)
    for s in assets_sr: af_sr[s] = af_sr[s].iloc[si:].reset_index(drop=True)
    _score_live_universe("1. US SECTOR ROTATION (V4_Dense16d + Meta5)", df_sr, mf_sr, af_sr, assets_sr, cc_sr, ec_sr, pol_sr, warmup_cube=252)

    # 2. Global Multi-Asset Rotation
    gm_dir = os.path.join(RESEARCH_ROOT, "global_macro_rotation_v3", "data")
    fred_dir = os.path.join(gm_dir, "fred")
    assets_gm = ["SPY", "VGK", "EWJ", "EEM", "GLD", "DBC", "TIP", "TLT", "SHY"]
    df_gm = None
    for sym in assets_gm + ["IEF", "LQD", "VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(gm_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df_gm = sub if df_gm is None else df_gm.merge(sub, on="date", how="inner" if sym in assets_gm else "left")
    df_gm = df_gm.sort_values("date").ffill().reset_index(drop=True)
    df_gm["ym"] = df_gm["date"].str.slice(0, 7)
    m2 = _load_fred(fred_dir, "CPIAUCSL").merge(_load_fred(fred_dir, "BAA10YM"), on="ym", how="inner").sort_values("ym").reset_index(drop=True)
    m2["cpi_yoy_lag1"] = (m2["CPIAUCSL"].pct_change(12) * 100.0).shift(1)
    m2["baa_lag1"] = m2["BAA10YM"].shift(1)
    t10 = pd.read_csv(os.path.join(fred_dir, "T10Y2Y.csv"))
    t10.columns = ["date", "t10y2y"]
    t10["t10y2y"] = pd.to_numeric(t10["t10y2y"], errors="coerce")
    t10 = t10.dropna().sort_values("date").reset_index(drop=True)
    t10["t10y2y_lag1"] = t10["t10y2y"].shift(1)
    df_gm = df_gm.merge(m2[["ym", "cpi_yoy_lag1", "baa_lag1"]], on="ym", how="left").merge(t10[["date", "t10y2y_lag1"]], on="date", how="left").ffill()
    mf_gm = pd.DataFrame({
        "date": df_gm["date"],
        "vix_lvl": df_gm["VIX"],
        "vix_chg20": df_gm["VIX"].diff(20),
        "curve_10y2y": df_gm["t10y2y_lag1"],
        "tip_ief_rel20": (df_gm["TIP"] / df_gm["IEF"]).pct_change(20) * 100.0,
        "dxy_ret20": df_gm["DXY"].pct_change(20) * 100.0,
        "stock_bond_corr60": df_gm["SPY"].pct_change().rolling(60, min_periods=30).corr(df_gm["TLT"].pct_change()).fillna(0.0),
        "spy_dd60": (df_gm["SPY"].rolling(60, min_periods=1).max() - df_gm["SPY"]) / np.maximum(df_gm["SPY"].rolling(60, min_periods=1).max(), 1e-9) * 100.0,
        "lqd_ief_rel20": (df_gm["LQD"] / df_gm["IEF"]).pct_change(20) * 100.0,
        "tnx_chg20": df_gm["TNX"].diff(20),
        "curve_10y3m": df_gm["TNX"] - df_gm["IRX"],
        "gld_tlt_rel20": (df_gm["GLD"] / df_gm["TLT"]).pct_change(20) * 100.0,
        "dbc_ret20": df_gm["DBC"].pct_change(20) * 100.0,
        "cpi_yoy_lag1": df_gm["cpi_yoy_lag1"],
        "baa_lag1": df_gm["baa_lag1"],
    })
    ew_idx = (1.0 + df_gm[assets_gm].pct_change().mean(axis=1).fillna(0.0)).cumprod()
    af_gm = _build_asset_feats(df_gm, assets_gm, ew_idx)
    cc_gm = ["vix_lvl", "vix_chg20", "curve_10y2y", "tip_ief_rel20", "dxy_ret20", "stock_bond_corr60"]
    ec_gm = ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20", "cpi_yoy_lag1", "baa_lag1"]
    pol_gm = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]
    valid2 = pd.Series(True, index=df_gm.index)
    for c in cc_gm + ec_gm: valid2 &= mf_gm[c].notna()
    for s in assets_gm: valid2 &= af_gm[s]["ma_z200"].notna()
    si2 = int(np.where(valid2)[0][0])
    df_gm = df_gm.iloc[si2:].reset_index(drop=True); mf_gm = mf_gm.iloc[si2:].reset_index(drop=True)
    for s in assets_gm: af_gm[s] = af_gm[s].iloc[si2:].reset_index(drop=True)
    _score_live_universe("2. GLOBAL MULTI-ASSET ROTATION (V4_Dense16d + Meta5 + DefValve)", df_gm, mf_gm, af_gm, assets_gm, cc_gm, ec_gm, pol_gm, warmup_cube=126, has_def_valve=True)

    # 3. XLF Top-10 Intra-Financial Stocks
    xlf_dir = os.path.join(RESEARCH_ROOT, "xlf_stock_selector_v3", "data")
    assets_xlf = ["BRK-B", "JPM", "V", "MA", "BAC", "WFC", "GS", "MS", "AXP", "BLK"]
    df_x = None
    for sym in ["SPY", "XLF", "VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(sr_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df_x = sub if df_x is None else df_x.merge(sub, on="date", how="inner" if sym in ("SPY", "XLF") else "left")
    for tk in assets_xlf:
        sub = pd.read_csv(os.path.join(xlf_dir, f"{tk}.csv"))[["date", "close"]].rename(columns={"close": tk})
        df_x = df_x.merge(sub, on="date", how="inner")
    df_x = df_x.sort_values("date").ffill().reset_index(drop=True)
    df_x["ym"] = df_x["date"].str.slice(0, 7)
    df_x = df_x.merge(m[["ym", "cpi_yoy_lag1", "baa_lag1"]], on="ym", how="left").ffill()
    mf_x = pd.DataFrame({
        "date": df_x["date"],
        "vix_lvl": df_x["VIX"],
        "vix_chg20": df_x["VIX"].diff(20),
        "curve_10y_3m": df_x["TNX"] - df_x["IRX"],
        "tnx_chg20": df_x["TNX"].diff(20),
        "dxy_ret20": df_x["DXY"].pct_change(20) * 100.0,
        "spy_dd60": (df_x["SPY"].rolling(60, min_periods=1).max() - df_x["SPY"]) / np.maximum(df_x["SPY"].rolling(60, min_periods=1).max(), 1e-9) * 100.0,
        "spy_ret20": df_x["SPY"].pct_change(20) * 100.0,
        "spy_ret60": df_x["SPY"].pct_change(60) * 100.0,
        "xlf_spy_rel20": (df_x["XLF"] / df_x["SPY"]).pct_change(20) * 100.0,
        "cpi_yoy_lag1": df_x["cpi_yoy_lag1"],
        "baa_lag1": df_x["baa_lag1"],
    })
    af_x = _build_asset_feats(df_x, assets_xlf, df_x["XLF"])
    ec_x = ["spy_ret20", "spy_ret60", "xlf_spy_rel20", "cpi_yoy_lag1", "baa_lag1"]
    valid3 = pd.Series(True, index=df_x.index)
    for c in cc_sr + ec_x: valid3 &= mf_x[c].notna()
    for s in assets_xlf: valid3 &= af_x[s]["ma_z200"].notna()
    si3 = int(np.where(valid3)[0][0])
    df_x = df_x.iloc[si3:].reset_index(drop=True); mf_x = mf_x.iloc[si3:].reset_index(drop=True)
    for s in assets_xlf: af_x[s] = af_x[s].iloc[si3:].reset_index(drop=True)
    _score_live_universe("3. US TOP-10 FINANCIALS (XLF Constituents - V4_Dense16d + Meta5)", df_x, mf_x, af_x, assets_xlf, cc_sr, ec_x, pol_sr, warmup_cube=252)


if __name__ == "__main__":
    run_all_live()
