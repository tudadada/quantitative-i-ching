"""US Financial Market Radar (4 clusters x 6 axes = 24 indicators, zero Crypto)."""

import os
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

from core_bridge import (
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    HierarchicalHypercubeNetwork,
    IChingLexicon,
    MultiScaleFilter36,
    PolarityMode,
)
from economic_lexicon import EconomicLexicon

DEFAULT_MARKET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "market")

US_CLUSTERS = [
    ("1. US Equity & Trend", [
        ("c1_spy_ret20", PolarityMode.OneSidedLow),
        ("c1_spy_dd60", PolarityMode.OneSidedHigh),
        ("c1_spy_vol20", PolarityMode.OneSidedHigh),
        ("c1_spy_ma50", PolarityMode.Symmetric),
        ("c1_qqq_spy_rel", PolarityMode.OneSidedLow),
        ("c1_spy_vol_ratio", PolarityMode.OneSidedHigh),
    ]),
    ("2. Volatility & Fear", [
        ("c2_vix_lvl", PolarityMode.OneSidedHigh),
        ("c2_vix_chg5", PolarityMode.OneSidedHigh),
        ("c2_vix_chg20", PolarityMode.OneSidedHigh),
        ("c2_vix_rvol_gap", PolarityMode.Symmetric),
        ("c2_vix_ma60", PolarityMode.OneSidedHigh),
        ("c2_vix_accel", PolarityMode.OneSidedHigh),
    ]),
    ("3. Rates & Dollar", [
        ("c3_curve_10y_3m", PolarityMode.OneSidedLow),
        ("c3_tnx_shock20", PolarityMode.OneSidedHigh),
        ("c3_tlt_dd60", PolarityMode.OneSidedHigh),
        ("c3_dxy_ret20", PolarityMode.OneSidedHigh),
        ("c3_dxy_vol20", PolarityMode.OneSidedHigh),
        ("c3_tlt_spy_ratio", PolarityMode.OneSidedHigh),
    ]),
    ("4. Credit & Safe-Haven", [
        ("c4_hyg_tlt_20", PolarityMode.OneSidedLow),
        ("c4_hyg_dd60", PolarityMode.OneSidedHigh),
        ("c4_hyg_vol20", PolarityMode.OneSidedHigh),
        ("c4_hyg_ret20", PolarityMode.OneSidedLow),
        ("c4_gld_spy_20", PolarityMode.OneSidedHigh),
        ("c4_spy_tlt_corr", PolarityMode.Symmetric),
    ]),
]

FEAT_COLS: List[str] = [ax[0] for _, axes in US_CLUSTERS for ax in axes]


def _pct_ret(s: pd.Series, w: int) -> pd.Series:
    return s.pct_change(w)


def _dd(s: pd.Series, w: int) -> pd.Series:
    pk = s.rolling(w, min_periods=1).max()
    return (pk - s) / np.maximum(pk, 1e-9)


def _rvol(s: pd.Series, w: int = 20) -> pd.Series:
    return s.pct_change().rolling(w).std() * np.sqrt(252.0)


def load_us_market_features(data_dir: str = DEFAULT_MARKET_DIR) -> pd.DataFrame:
    """Load cached US equity, volatility, Treasury, credit, dollar, and gold CSVs."""
    def load_sym(name: str) -> pd.DataFrame:
        d = pd.read_csv(os.path.join(data_dir, f"{name}.csv"))
        return d.rename(columns={"close": f"{name}_c", "volume": f"{name}_v"})

    df = load_sym("SPY")[["date", "SPY_c", "SPY_v"]]
    for sym in ["QQQ", "VIX", "TNX", "IRX", "TLT", "HYG", "DXY", "GLD"]:
        sub = load_sym(sym)[["date", f"{sym}_c", f"{sym}_v"]]
        df = df.merge(sub, on="date", how="left")
    df = df.sort_values("date").ffill().reset_index(drop=True)

    f = pd.DataFrame({"date": df["date"], "SPY_c": df["SPY_c"], "VIX_c": df["VIX_c"]})
    f["c1_spy_ret20"] = _pct_ret(df["SPY_c"], 20)
    f["c1_spy_dd60"] = _dd(df["SPY_c"], 60)
    f["c1_spy_vol20"] = _rvol(df["SPY_c"], 20)
    f["c1_spy_ma50"] = (df["SPY_c"] - df["SPY_c"].rolling(50).mean()) / df["SPY_c"].rolling(50).mean()
    f["c1_qqq_spy_rel"] = _pct_ret(df["QQQ_c"] / df["SPY_c"], 20)
    f["c1_spy_vol_ratio"] = df["SPY_v"] / np.maximum(df["SPY_v"].rolling(20).mean(), 1.0)

    f["c2_vix_lvl"] = df["VIX_c"]
    f["c2_vix_chg5"] = df["VIX_c"].diff(5)
    f["c2_vix_chg20"] = df["VIX_c"].diff(20)
    f["c2_vix_rvol_gap"] = df["VIX_c"] - f["c1_spy_vol20"] * 100.0
    f["c2_vix_ma60"] = df["VIX_c"] / np.maximum(df["VIX_c"].rolling(60).mean(), 1.0)
    f["c2_vix_accel"] = df["VIX_c"].diff(1).rolling(5).mean()

    f["c3_curve_10y_3m"] = df["TNX_c"] - df["IRX_c"]
    f["c3_tnx_shock20"] = df["TNX_c"].diff(20).abs()
    f["c3_tlt_dd60"] = _dd(df["TLT_c"], 60)
    f["c3_dxy_ret20"] = _pct_ret(df["DXY_c"], 20)
    f["c3_dxy_vol20"] = _rvol(df["DXY_c"], 20)
    f["c3_tlt_spy_ratio"] = _pct_ret(df["TLT_c"] / df["SPY_c"], 20)

    f["c4_hyg_tlt_20"] = _pct_ret(df["HYG_c"] / df["TLT_c"], 20)
    f["c4_hyg_dd60"] = _dd(df["HYG_c"], 60)
    f["c4_hyg_vol20"] = _rvol(df["HYG_c"], 20)
    f["c4_hyg_ret20"] = _pct_ret(df["HYG_c"], 20)
    f["c4_gld_spy_20"] = _pct_ret(df["GLD_c"] / df["SPY_c"], 20)
    f["c4_spy_tlt_corr"] = df["SPY_c"].pct_change().rolling(20).corr(df["TLT_c"].pct_change())

    return f.dropna(subset=FEAT_COLS).reset_index(drop=True)


def build_us_market_network(
    Xw: np.ndarray, dXw: np.ndarray, epochs: int = 12
) -> HierarchicalHypercubeNetwork:
    """Calibrate the 4 US clusters using the untouched core FuzzyHypercubeEngine."""
    subs, names = [], []
    offset = 0
    for cname, axes_spec in US_CLUSTERS:
        Xw_k = Xw[:, offset : offset + 6]
        dXw_k = dXw[:, offset : offset + 6]
        m = Xw_k.mean(axis=0)
        s = np.maximum(Xw_k.std(axis=0), 1e-6)
        mr = np.maximum(np.quantile(np.abs(dXw_k), 0.98, axis=0) * 2.0, 1e-6)
        ax_objs = []
        for i, (ax_name, pol) in enumerate(axes_spec):
            if pol == PolarityMode.Symmetric:
                lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
            elif pol == PolarityMode.OneSidedHigh:
                lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
            else:
                lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
            ax_objs.append(AxisBounds(ax_name, float(lo), float(hi), float(mr[i]), polarity=pol))
        eng = FuzzyHypercubeEngine(ax_objs, CouplingMode.StructuralPriorBlend)
        eng.auto_tune_from_history(Xw_k, dXw_k, epochs=epochs)
        subs.append(eng)
        names.append(cname)
        offset += 6
    return HierarchicalHypercubeNetwork(names, subs)


def inspect_latest_market(f: pd.DataFrame, window: int = 252) -> Dict:
    """Inspect the latest US trading day using rolling calibration and multi-scale filter."""
    X_all = f[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]
    n = len(f)
    net_us = build_us_market_network(X_all[n - window - 1 : n - 1], dX_all[n - window - 1 : n - 1], epochs=15)

    flt = MultiScaleFilter36(0.30, 0.03, n_subsystems=4)
    for t in range(max(0, n - 60), n):
        xf, dxf = flt.step(X_all[t].reshape(4, 6), 1.0)
    sub_res, mac_us = net_us.infer_network(xf, dxf, top_k=3)

    econ_lex, ich_lex = EconomicLexicon(), IChingLexicon()
    p_m = mac_us.top_primary[0][0]
    t_m = mac_us.top_transition[0][0]
    last = f.iloc[-1]

    clusters = []
    for idx, (cname, sr) in enumerate(sub_res):
        top_ax = sorted(
            [(net_us.subsystems[idx].channels[i].name, float(sr.mu[i]), float(sr.delta[i])) for i in range(6)],
            key=lambda x: x[2],
            reverse=True,
        )[:3]
        clusters.append({
            "name": cname,
            "risk": float(sr.system_risk),
            "tension": float(sr.internal_tension),
            "top_axes": top_ax,
        })

    return {
        "date": str(last["date"]),
        "spy": float(last["SPY_c"]),
        "spy_dd60": float(last["c1_spy_dd60"]),
        "vix": float(last["VIX_c"]),
        "curve_10y_3m": float(last["c3_curve_10y_3m"]),
        "dxy_ret20": float(last["c3_dxy_ret20"]),
        "hyg_tlt_20": float(last["c4_hyg_tlt_20"]),
        "us_risk": float(mac_us.system_risk),
        "internal_tension": float(mac_us.internal_tension),
        "polarity_balance": float(mac_us.polarity_balance),
        "primary_mask": int(p_m),
        "regime_econ": econ_lex.regime_name(p_m),
        "regime_iching": ich_lex.regime_name(p_m),
        "forecast_iching": ich_lex.regime_name(t_m),
        "clusters": clusters,
    }


def run_market_walk_forward(
    f: pd.DataFrame, window: int = 252, refit_days: int = 42, epochs: int = 8
) -> pd.DataFrame:
    """Strictly causal walk-forward history for US Market Radar."""
    X_all = f[FEAT_COLS].values.astype(float)
    dX_all = np.zeros_like(X_all)
    dX_all[1:] = X_all[1:] - X_all[:-1]

    flt = MultiScaleFilter36(0.30, 0.03, n_subsystems=4)
    net_us = None
    rows = []
    for t in range(len(f)):
        xf, dxf = flt.step(X_all[t].reshape(4, 6), 1.0)
        if t < window:
            continue
        if net_us is None or (t - window) % refit_days == 0:
            net_us = build_us_market_network(X_all[t - window : t], dX_all[t - window : t], epochs=epochs)
        sub_res, mac_us = net_us.infer_network(xf, dxf, top_k=2)
        rows.append({
            "t": t,
            "date": f["date"].iloc[t],
            "spy": float(f["SPY_c"].iloc[t]),
            "vix": float(f["VIX_c"].iloc[t]),
            "dd60": float(f["c1_spy_dd60"].iloc[t]),
            "hyg_tlt_20": float(f["c4_hyg_tlt_20"].iloc[t]),
            "curve_10y3m": float(f["c3_curve_10y_3m"].iloc[t]),
            "us_risk": float(mac_us.system_risk),
            "tension": float(mac_us.internal_tension),
            "eq_risk": float(sub_res[0][1].system_risk),
            "vol_risk": float(sub_res[1][1].system_risk),
            "rate_risk": float(sub_res[2][1].system_risk),
            "cred_risk": float(sub_res[3][1].system_risk),
            "primary": int(mac_us.top_primary[0][0]),
        })
    return pd.DataFrame(rows)
