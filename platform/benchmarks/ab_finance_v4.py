"""Strict A/B Benchmark on Finance/Macro: V3.0 vs V4.0 (US Sector Rotation 20y + Global Macro 19y).

Reads cached CSVs directly (read-only) without importing or writing anything into Fuzzy_IChing_V3_Research.
"""

import os
import sys
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

RESEARCH_ROOT = os.path.join(os.path.dirname(ROOT_DIR), "Fuzzy_IChing_V3_Research")

from core import (
    AxisBounds,
    AxisConfigV4,
    CalibrationMode,
    CouplingMode,
    FuzzyHypercubeEngine,
    FuzzyHypercubeV4,
    MultiScaleFilter6,
    MultiScaleFilterV4,
    PolarityMode,
)

V3_IDX_21 = list(range(0, 18)) + [42, 43, 44]
V4_DENSE_16 = list(range(0, 12)) + [24, 25, 26, 27]  # mu(6)+delta(6)+4 scalars (no recency/signed_dev)


def _perf(rets: np.ndarray) -> Dict[str, float]:
    eq = np.cumprod(1.0 + rets)
    tot = (eq[-1] - 1.0) * 100.0
    cagr = (eq[-1] ** (252.0 / max(len(rets), 1)) - 1.0) * 100.0
    vol = np.std(rets) * np.sqrt(252.0)
    sh = (np.mean(rets) * 252.0) / max(vol, 1e-9)
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    cal = cagr / max(abs(mdd), 1e-6)
    return {"tot": tot, "cagr": cagr, "sharpe": sh, "mdd": mdd, "calmar": cal}


def _z_row(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / max(float(v.std()), 1e-6)


def _extract_v3_and_v4_macro(
    macro_f: pd.DataFrame,
    cube_cols: List[str],
    pols: List[PolarityMode],
    warmup: int,
    refit: int,
) -> Tuple[np.ndarray, np.ndarray]:
    X = macro_f[cube_cols].values.astype(float)
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]

    flt3 = MultiScaleFilter6(0.30, 0.03)
    flt4 = MultiScaleFilterV4(0.30, 0.03, n_axes=6)
    f3 = np.zeros((len(X), 45), dtype=float)
    f4 = np.zeros((len(X), 28), dtype=float)
    eng3 = None
    eng4 = None

    for t in range(len(X)):
        m3 = flt3.step(X[t], 1.0)
        m4 = flt4.step(X[t], dt_sec=1.0)
        if t < warmup:
            continue
        if eng3 is None or (t - warmup) % refit == 0:
            Xw, dXw = X[t - warmup : t], dX[t - warmup : t]
            mean_x = Xw.mean(axis=0)
            std_x = np.maximum(Xw.std(axis=0), 1e-6)
            mr = np.maximum(np.quantile(np.abs(dXw), 0.98, axis=0) * 2.0, 1e-6)
            ax3 = []
            ax4 = []
            for i, (nm, pol) in enumerate(zip(cube_cols, pols)):
                if pol == PolarityMode.Symmetric:
                    lo, hi = mean_x[i] - 3.0 * std_x[i], mean_x[i] + 3.0 * std_x[i]
                elif pol == PolarityMode.OneSidedHigh:
                    lo, hi = mean_x[i] - 0.8 * std_x[i], mean_x[i] + 3.0 * std_x[i]
                else:
                    lo, hi = mean_x[i] - 3.0 * std_x[i], mean_x[i] + 0.8 * std_x[i]
                ax3.append(AxisBounds(nm, float(lo), float(hi), float(mr[i]), polarity=pol))
                ax4.append(AxisConfigV4(nm, polarity=pol, calibration_mode=CalibrationMode.AdaptiveBaseline))
            eng3 = FuzzyHypercubeEngine(ax3, CouplingMode.StructuralPriorBlend)
            eng3.auto_tune_from_history(Xw, dXw, epochs=5)
            eng4 = FuzzyHypercubeV4(ax4, CouplingMode.StructuralPriorBlend)
            eng4.calibrate_from_history(Xw, dXw)

        f3[t] = eng3.infer(m3["x_fast"], m3["dx_dt"], top_k=1).to_feature_vector()
        f4[t] = eng4.infer(m4["x_fast"], m4["dx_dt"], top_k=1).to_feature_vector()
    return f3, f4


def _load_fred(macro_dir: str, name: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(macro_dir, f"{name}.csv"))
    d.columns = ["date", "val"]
    d["val"] = pd.to_numeric(d["val"], errors="coerce")
    d["ym"] = d["date"].str.slice(0, 7)
    return d.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})


def _build_asset_feats(df: pd.DataFrame, assets: List[str], bench: pd.Series) -> Dict[str, pd.DataFrame]:
    out = {}
    for sym in assets:
        p = df[sym]
        af = pd.DataFrame({"date": df["date"]})
        af["ret_10"] = p.pct_change(10)
        af["ret_20"] = p.pct_change(20)
        af["ret_60"] = p.pct_change(60)
        af["ret_120"] = p.pct_change(120)
        af["rel_20"] = af["ret_20"] - bench.pct_change(20)
        af["rel_60"] = af["ret_60"] - bench.pct_change(60)
        af["rel_120"] = af["ret_120"] - bench.pct_change(120)
        v20 = np.maximum(p.pct_change().rolling(20).std() * np.sqrt(252.0), 0.025)
        v60 = np.maximum(p.pct_change().rolling(60).std() * np.sqrt(252.0), 0.025)
        af["vol_20"] = v20
        af["sharpe_20"] = af["ret_20"] / (v20 * np.sqrt(20.0 / 252.0))
        af["sharpe_60"] = af["ret_60"] / (v60 * np.sqrt(60.0 / 252.0))
        af["sharpe_120"] = af["ret_120"] / (v60 * np.sqrt(120.0 / 252.0))
        pk60 = p.rolling(60, min_periods=1).max()
        af["dd_60"] = (pk60 - p) / np.maximum(pk60, 1e-9)
        ma50, ma200 = p.rolling(50).mean(), p.rolling(200).mean()
        af["ma_z50"] = (p - ma50) / (ma50 * v20 * np.sqrt(50.0 / 252.0))
        af["ma_z200"] = (p - ma200) / (ma200 * v60 * np.sqrt(200.0 / 252.0))
        out[sym] = af
    return out


ASSET_COLS = [
    "ret_10", "ret_20", "ret_60", "ret_120",
    "rel_20", "rel_60", "rel_120",
    "vol_20", "sharpe_20", "sharpe_60", "sharpe_120",
    "dd_60", "ma_z50", "ma_z200",
]


def _run_rotation_ab(
    title: str,
    df: pd.DataFrame,
    macro_f: pd.DataFrame,
    asset_feats: Dict[str, pd.DataFrame],
    assets: List[str],
    cube_cols: List[str],
    extra_cols: List[str],
    pols: List[PolarityMode],
    warmup_cube: int,
    start_t: int,
    has_defensive_valve: bool = False,
) -> None:
    f3, f4 = _extract_v3_and_v4_macro(macro_f, cube_cols, pols, warmup=warmup_cube, refit=warmup_cube)
    X_v3 = f3[:, V3_IDX_21]
    X_v4_full = f4[:, :28]
    X_v4_dense = f4[:, V4_DENSE_16]
    X_macro_raw = macro_f[cube_cols + extra_cols].values.astype(float)
    X_asset = np.stack([asset_feats[s][ASSET_COLS].values.astype(float) for s in assets], axis=1)
    vol20 = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in assets], axis=1)
    ma200 = np.stack([asset_feats[s]["ma_z200"].values.astype(float) for s in assets], axis=1)

    n = len(df)
    horizon = 20
    top_k = 3
    cost_bps = 10.0
    prices = df[assets].values.astype(float)
    daily_rets = np.zeros_like(prices)
    daily_rets[1:] = prices[1:] / prices[:-1] - 1.0
    spy_rets = df["SPY"].pct_change().fillna(0.0).values.astype(float)

    fwd_h = np.full((n, len(assets)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd = np.full((n, 1), np.nan)
    ew_fwd[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_excess = fwd_h - ew_fwd
    y_win = (y_excess > 0.0).astype(int)

    rebal_ts = list(range(start_t, n - horizon, horizon))
    algos = [
        "Pure_V3_21d",
        "Pure_V4_Full28d",
        "Pure_V4_Dense16d",
        "Meta5_V3",
        "Meta5_V4_Dense",
        "Meta5_V4_Full",
    ]
    if has_defensive_valve:
        algos += ["Meta5_V3_Def", "Meta5_V4_Dense_Def"]

    scores = {a: np.zeros((len(rebal_ts), len(assets))) for a in algos}
    probs = {a: np.full((len(rebal_ts), len(assets)), 0.5) for a in algos}
    weights = {a: np.zeros((len(rebal_ts), len(assets))) for a in algos}

    models = None
    last_fit = -999

    for r_idx, t in enumerate(rebal_ts):
        if models is None or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            tr = np.arange(warmup_cube, t - horizon + 1, 5)
            tr = tr[np.isfinite(fwd_h[tr]).all(axis=1)]
            if len(tr) > 300:
                tr = tr[-300:]
            m_v3, m_v4f, m_v4d, m_rd = [], [], [], []
            for j in range(len(assets)):
                s3 = StandardScaler(); c3 = LogisticRegression(C=0.2, max_iter=300).fit(s3.fit_transform(X_v3[tr]), y_win[tr, j])
                s4f = StandardScaler(); c4f = LogisticRegression(C=0.2, max_iter=300).fit(s4f.fit_transform(X_v4_full[tr]), y_win[tr, j])
                s4d = StandardScaler(); c4d = LogisticRegression(C=0.2, max_iter=300).fit(s4d.fit_transform(X_v4_dense[tr]), y_win[tr, j])
                Xj = np.hstack([X_macro_raw[tr], X_asset[tr, j]])
                sr = StandardScaler(); rd = Ridge(alpha=150.0).fit(sr.fit_transform(Xj), y_excess[tr, j])
                m_v3.append((s3, c3)); m_v4f.append((s4f, c4f)); m_v4d.append((s4d, c4d)); m_rd.append((sr, rd))
            models = (m_v3, m_v4f, m_v4d, m_rd)

        m_v3, m_v4f, m_v4d, m_rd = models
        sh_b = 0.25 * X_asset[t, :, 8] + 0.45 * X_asset[t, :, 9] + 0.30 * X_asset[t, :, 10]
        p3 = np.zeros(len(assets)); p4f = np.zeros(len(assets)); p4d = np.zeros(len(assets)); r_rd = np.zeros(len(assets))
        for j in range(len(assets)):
            p3[j] = float(m_v3[j][1].predict_proba(m_v3[j][0].transform(X_v3[t : t + 1]))[0, 1])
            p4f[j] = float(m_v4f[j][1].predict_proba(m_v4f[j][0].transform(X_v4_full[t : t + 1]))[0, 1])
            p4d[j] = float(m_v4d[j][1].predict_proba(m_v4d[j][0].transform(X_v4_dense[t : t + 1]))[0, 1])
            Xj_t = m_rd[j][0].transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1))
            r_rd[j] = float(m_rd[j][1].predict(Xj_t)[0])

        scores["Pure_V3_21d"][r_idx] = p3; probs["Pure_V3_21d"][r_idx] = p3
        scores["Pure_V4_Full28d"][r_idx] = p4f; probs["Pure_V4_Full28d"][r_idx] = p4f
        scores["Pure_V4_Dense16d"][r_idx] = p4d; probs["Pure_V4_Dense16d"][r_idx] = p4d
        scores["Meta5_V3"][r_idx] = 0.40 * _z_row(p3) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_b)
        scores["Meta5_V4_Dense"][r_idx] = 0.40 * _z_row(p4d) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_b)
        scores["Meta5_V4_Full"][r_idx] = 0.40 * _z_row(p4f) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_b)
        if has_defensive_valve:
            scores["Meta5_V3_Def"][r_idx] = scores["Meta5_V3"][r_idx]
            scores["Meta5_V4_Dense_Def"][r_idx] = scores["Meta5_V4_Dense"][r_idx]

        for a in algos:
            sc = scores[a][r_idx]
            picks = np.argsort(sc)[-top_k:]
            w = np.zeros(len(assets))
            if a.startswith("Meta5"):
                iv = 1.0 / vol20[t, picks]
                w[picks] = iv / iv.sum()
                if a.endswith("_Def"):
                    risk_val = float(f3[t, 44]) if "V3" in a else float(f4[t, 27])
                    p_ref = p3 if "V3" in a else p4d
                    r_scale = float(np.clip((risk_val - 0.52) / 0.23, 0.0, 1.0))
                    gld_i, shy_i = assets.index("GLD"), assets.index("SHY")
                    freed = 0.0
                    for j in picks:
                        if j == shy_i:
                            continue
                        if ((sh_b[j] < 0.0) or (ma200[t, j] < 0.0)) and r_scale > 0.0:
                            both = (sh_b[j] < 0.0) and (ma200[t, j] < 0.0)
                            cut = min(0.75, (0.65 if both else 0.40) * r_scale)
                            d = w[j] * cut; w[j] -= d; freed += d
                        elif sh_b[j] < -0.50:
                            d = w[j] * 0.35; w[j] -= d; freed += d
                    if ma200[t, gld_i] > 0.0 and p_ref[gld_i] >= 0.55:
                        w[shy_i] += freed * 0.65; w[gld_i] += freed * 0.35
                    else:
                        w[shy_i] += freed
            else:
                w[picks] = 1.0 / top_k
            weights[a][r_idx] = w

    es, ee = rebal_ts[0] + 1, rebal_ts[-1] + horizon + 1
    dates_ev = df["date"].iloc[es:ee].values
    spy_m = _perf(spy_rets[es:ee])
    y_flat = y_win[rebal_ts].ravel()
    split_day = int(np.searchsorted(dates_ev, "2017-01-01"))

    print(f"\n=== {title} ({dates_ev[0]} -> {dates_ev[-1]}, N={len(rebal_ts)} x 20d, cost=10bps) ===")
    print(f"{'Model':<22} | {'Full Tot%':>9} | {'CAGR':>6} | {'Sharpe':>6} | {'MaxDD':>7} | {'Calmar':>6} | {'2017-26 CAGR/Sh':>15} | {'AUC':>6}")
    print("-" * 98)
    spy_h2 = _perf(spy_rets[es:ee][split_day:])
    print(f"{'Buy & Hold SPY':<22} | {spy_m['tot']:+8.1f}% | {spy_m['cagr']:5.2f}% | {spy_m['sharpe']:6.2f} | {spy_m['mdd']:+6.1f}% | {spy_m['calmar']:6.2f} | {spy_h2['cagr']:5.2f}% / {spy_h2['sharpe']:4.2f}   | {'--':>6}")

    for a in algos:
        segs = []
        prev_w = np.zeros(len(assets))
        for r_idx, t in enumerate(rebal_ts):
            w = weights[a][r_idx]
            seg = (daily_rets[t + 1 : t + horizon + 1] @ w).copy()
            seg[0] -= float(np.abs(w - prev_w).sum()) * (cost_bps / 10000.0)
            segs.append(seg)
            prev_w = w
        r_arr = np.concatenate(segs)
        m = _perf(r_arr)
        mh2 = _perf(r_arr[split_day:])
        auc_s = f"{roc_auc_score(y_flat, probs[a].ravel()):.4f}" if a.startswith("Pure_") else "  --  "
        print(f"{a:<22} | {m['tot']:+8.1f}% | {m['cagr']:5.2f}% | {m['sharpe']:6.2f} | {m['mdd']:+6.1f}% | {m['calmar']:6.2f} | {mh2['cagr']:5.2f}% / {mh2['sharpe']:4.2f}   | {auc_s:>6}")


def test_us_sector_rotation() -> None:
    sr_dir = os.path.join(RESEARCH_ROOT, "sector_rotation_v3", "data")
    macro_dir = os.path.join(RESEARCH_ROOT, "economic_radar_v3", "data", "macro")
    assets = ["XLK", "XLE", "XLF", "XLU", "XLI", "GLD", "TLT"]
    df = None
    for sym in ["SPY"] + assets + ["VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(sr_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df = sub if df is None else df.merge(sub, on="date", how="inner" if sym in ("SPY", "GLD", "TLT") else "left")
    df = df.sort_values("date").ffill().reset_index(drop=True)
    df["ym"] = df["date"].str.slice(0, 7)
    m = _load_fred(macro_dir, "CPIAUCSL").merge(_load_fred(macro_dir, "BAA10YM"), on="ym", how="inner")
    m = m.sort_values("ym").reset_index(drop=True)
    m["cpi_yoy_lag1"] = (m["CPIAUCSL"].pct_change(12) * 100.0).shift(1)
    m["baa_lag1"] = m["BAA10YM"].shift(1)
    df = df.merge(m[["ym", "cpi_yoy_lag1", "baa_lag1"]], on="ym", how="left").ffill()

    macro_f = pd.DataFrame({"date": df["date"]})
    macro_f["vix_lvl"] = df["VIX"]
    macro_f["vix_chg20"] = df["VIX"].diff(20)
    macro_f["curve_10y_3m"] = df["TNX"] - df["IRX"]
    macro_f["tnx_chg20"] = df["TNX"].diff(20)
    macro_f["dxy_ret20"] = df["DXY"].pct_change(20) * 100.0
    pk60 = df["SPY"].rolling(60, min_periods=1).max()
    macro_f["spy_dd60"] = (pk60 - df["SPY"]) / np.maximum(pk60, 1e-9) * 100.0
    macro_f["spy_ret20"] = df["SPY"].pct_change(20) * 100.0
    macro_f["spy_ret60"] = df["SPY"].pct_change(60) * 100.0
    macro_f["gld_tlt_rel20"] = (df["GLD"] / df["TLT"]).pct_change(20) * 100.0
    macro_f["cpi_yoy_lag1"] = df["cpi_yoy_lag1"]
    macro_f["baa_lag1"] = df["baa_lag1"]

    af = _build_asset_feats(df, assets, df["SPY"])
    cube_cols = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
    extra_cols = ["spy_ret20", "spy_ret60", "gld_tlt_rel20", "cpi_yoy_lag1", "baa_lag1"]
    pols = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]

    valid = pd.Series(True, index=df.index)
    for c in cube_cols + extra_cols:
        valid &= macro_f[c].notna()
    for s in assets:
        valid &= af[s]["ma_z200"].notna()
    si = int(np.where(valid)[0][0])
    df = df.iloc[si:].reset_index(drop=True)
    macro_f = macro_f.iloc[si:].reset_index(drop=True)
    for s in assets:
        af[s] = af[s].iloc[si:].reset_index(drop=True)

    _run_rotation_ab("US SECTOR ROTATION (7 ETFs): V3.0 vs V4.0", df, macro_f, af, assets, cube_cols, extra_cols, pols, warmup_cube=252, start_t=504)


def test_global_macro_rotation() -> None:
    gm_dir = os.path.join(RESEARCH_ROOT, "global_macro_rotation_v3", "data")
    fred_dir = os.path.join(gm_dir, "fred")
    assets = ["SPY", "VGK", "EWJ", "EEM", "GLD", "DBC", "TIP", "TLT", "SHY"]
    df = None
    for sym in assets + ["IEF", "LQD", "VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(gm_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df = sub if df is None else df.merge(sub, on="date", how="inner" if sym in assets else "left")
    df = df.sort_values("date").ffill().reset_index(drop=True)
    df["ym"] = df["date"].str.slice(0, 7)

    m = _load_fred(fred_dir, "CPIAUCSL").merge(_load_fred(fred_dir, "BAA10YM"), on="ym", how="inner").sort_values("ym").reset_index(drop=True)
    m["cpi_yoy_lag1"] = (m["CPIAUCSL"].pct_change(12) * 100.0).shift(1)
    m["baa_lag1"] = m["BAA10YM"].shift(1)
    t10 = pd.read_csv(os.path.join(fred_dir, "T10Y2Y.csv"))
    t10.columns = ["date", "t10y2y"]
    t10["t10y2y"] = pd.to_numeric(t10["t10y2y"], errors="coerce")
    t10 = t10.dropna().sort_values("date").reset_index(drop=True)
    t10["t10y2y_lag1"] = t10["t10y2y"].shift(1)
    df = df.merge(m[["ym", "cpi_yoy_lag1", "baa_lag1"]], on="ym", how="left").merge(t10[["date", "t10y2y_lag1"]], on="date", how="left").ffill()

    sb_corr = df["SPY"].pct_change().rolling(60, min_periods=30).corr(df["TLT"].pct_change()).fillna(0.0)
    macro_f = pd.DataFrame({"date": df["date"]})
    macro_f["vix_lvl"] = df["VIX"]
    macro_f["vix_chg20"] = df["VIX"].diff(20)
    macro_f["curve_10y2y"] = df["t10y2y_lag1"]
    macro_f["tip_ief_rel20"] = (df["TIP"] / df["IEF"]).pct_change(20) * 100.0
    macro_f["dxy_ret20"] = df["DXY"].pct_change(20) * 100.0
    macro_f["stock_bond_corr60"] = sb_corr
    pk60 = df["SPY"].rolling(60, min_periods=1).max()
    macro_f["spy_dd60"] = (pk60 - df["SPY"]) / np.maximum(pk60, 1e-9) * 100.0
    macro_f["lqd_ief_rel20"] = (df["LQD"] / df["IEF"]).pct_change(20) * 100.0
    macro_f["tnx_chg20"] = df["TNX"].diff(20)
    macro_f["curve_10y3m"] = df["TNX"] - df["IRX"]
    macro_f["gld_tlt_rel20"] = (df["GLD"] / df["TLT"]).pct_change(20) * 100.0
    macro_f["dbc_ret20"] = df["DBC"].pct_change(20) * 100.0
    macro_f["cpi_yoy_lag1"] = df["cpi_yoy_lag1"]
    macro_f["baa_lag1"] = df["baa_lag1"]

    ew_idx = (1.0 + df[assets].pct_change().mean(axis=1).fillna(0.0)).cumprod()
    af = _build_asset_feats(df, assets, ew_idx)
    cube_cols = ["vix_lvl", "vix_chg20", "curve_10y2y", "tip_ief_rel20", "dxy_ret20", "stock_bond_corr60"]
    extra_cols = ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20", "cpi_yoy_lag1", "baa_lag1"]
    pols = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]

    valid = pd.Series(True, index=df.index)
    for c in cube_cols + extra_cols:
        valid &= macro_f[c].notna()
    for s in assets:
        valid &= af[s]["ma_z200"].notna()
    si = int(np.where(valid)[0][0])
    df = df.iloc[si:].reset_index(drop=True)
    macro_f = macro_f.iloc[si:].reset_index(drop=True)
    for s in assets:
        af[s] = af[s].iloc[si:].reset_index(drop=True)

    _run_rotation_ab("GLOBAL MULTI-ASSET ROTATION (9 ETFs): V3.0 vs V4.0", df, macro_f, af, assets, cube_cols, extra_cols, pols, warmup_cube=126, start_t=252, has_defensive_valve=True)


if __name__ == "__main__":
    test_us_sector_rotation()
    test_global_macro_rotation()
