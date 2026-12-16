"""Strict Walk-Forward Quantitative Tournament across ~19 years (2007-2026) of Global Multi-Asset Rotation."""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, MultiScaleFilter6, PolarityMode
from features import ASSETS, load_global_dataset

MACRO_CUBE_COLS = [
    "vix_lvl",
    "vix_chg20",
    "curve_10y2y",
    "tip_ief_rel20",
    "dxy_ret20",
    "stock_bond_corr60",
]
MACRO_POLS = [
    PolarityMode.OneSidedHigh,
    PolarityMode.OneSidedHigh,
    PolarityMode.OneSidedLow,
    PolarityMode.Symmetric,
    PolarityMode.Symmetric,
    PolarityMode.OneSidedHigh,
]
ASSET_ML_COLS = [
    "ret_10", "ret_20", "ret_60", "ret_120",
    "rel_20", "rel_60", "rel_120",
    "vol_20", "sharpe_20", "sharpe_60", "sharpe_120",
    "dd_60", "ma_z50", "ma_z200",
]
EXTRA_MACRO_COLS = [
    "spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m",
    "gld_tlt_rel20", "dbc_ret20", "cpi_yoy_lag1", "baa_lag1",
]


def _z_row(vec: np.ndarray) -> np.ndarray:
    return (vec - vec.mean()) / max(float(vec.std()), 1e-6)


def build_macro_hypercube(X_win: np.ndarray, dX_win: np.ndarray) -> FuzzyHypercubeEngine:
    m = X_win.mean(axis=0)
    s = np.maximum(X_win.std(axis=0), 1e-6)
    mr = np.maximum(np.quantile(np.abs(dX_win), 0.98, axis=0) * 2.0, 1e-6)
    axes = []
    for i, (name, pol) in enumerate(zip(MACRO_CUBE_COLS, MACRO_POLS)):
        if pol == PolarityMode.Symmetric:
            lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
        elif pol == PolarityMode.OneSidedHigh:
            lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
        else:
            lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
        axes.append(AxisBounds(name, float(lo), float(hi), float(mr[i]), polarity=pol))
    eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
    eng.auto_tune_from_history(X_win, dX_win, epochs=5)
    return eng


def compute_v3_fuzzy_matrix(macro_f: pd.DataFrame, warmup: int = 126, refit: int = 126) -> np.ndarray:
    """Walk-forward extract 45-dim Fuzzy Hypercube state vector strictly causally."""
    X = macro_f[MACRO_CUBE_COLS].values.astype(float)
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]
    flt = MultiScaleFilter6(0.30, 0.03)
    feats = np.zeros((len(X), 45), dtype=float)
    eng = None
    for t in range(len(X)):
        ms = flt.step(X[t], 1.0)
        xf, dxf = ms["x_fast"], ms["dx_dt"]
        if t < warmup:
            continue
        if eng is None or (t - warmup) % refit == 0:
            eng = build_macro_hypercube(X[t - warmup : t], dX[t - warmup : t])
        res = eng.infer(xf, dxf, top_k=1)
        feats[t] = res.to_feature_vector()
    return feats


def perf_metrics(daily_rets: np.ndarray) -> Dict[str, float]:
    n = len(daily_rets)
    if n == 0:
        return {"tot": 0.0, "cagr": 0.0, "vol": 0.0, "sharpe": 0.0, "mdd": 0.0, "calmar": 0.0}
    eq = np.cumprod(1.0 + daily_rets)
    tot = (eq[-1] - 1.0) * 100.0
    cagr = (eq[-1] ** (252.0 / max(n, 1)) - 1.0) * 100.0
    vol = np.std(daily_rets) * np.sqrt(252.0) * 100.0
    sharpe = (np.mean(daily_rets) * 252.0) / max(np.std(daily_rets) * np.sqrt(252.0), 1e-9)
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    calmar = cagr / max(abs(mdd), 1e-6)
    return {"tot": tot, "cagr": cagr, "vol": vol, "sharpe": sharpe, "mdd": mdd, "calmar": calmar}


def compute_defensive_overlay(
    w_risky: np.ndarray,
    picks: np.ndarray,
    sh_blend: np.ndarray,
    v3_risk: float,
    p_v3: np.ndarray,
    ma_z200: np.ndarray,
) -> Tuple[np.ndarray, float, float]:
    """Causal V3.0 Macro-Risk valve: trims ONLY negative-trend risky picks (never cuts uptrending hedges) into SHY/GLD."""
    gld_idx = ASSETS.index("GLD")
    shy_idx = ASSETS.index("SHY")

    # Scale risk brake smoothly once V3 MacroRisk crosses 0.55 (strictly causal)
    risk_scale = float(np.clip((v3_risk - 0.52) / 0.23, 0.0, 1.0))
    w_out = w_risky.copy()
    freed = 0.0

    for j in picks:
        if j == shy_idx:
            continue
        # Only cut asset j when macro stress is elevated AND asset j itself lacks positive trend
        is_downtrend = (sh_blend[j] < 0.0) or (ma_z200[j] < 0.0)
        if is_downtrend and risk_scale > 0.0:
            # Stronger trim if both short momentum and 200d trend are negative
            both_weak = (sh_blend[j] < 0.0) and (ma_z200[j] < 0.0)
            cut_frac = min(0.75, (0.65 if both_weak else 0.40) * risk_scale)
            delta = w_out[j] * cut_frac
            w_out[j] -= delta
            freed += delta
        elif sh_blend[j] < -0.50:
            # Severe standalone bear trend protection even under moderate macro risk
            delta = w_out[j] * 0.35
            w_out[j] -= delta
            freed += delta

    # Park freed reserve into SHY (cash/short T-bills), plus GLD only if Gold itself is in an uptrend
    if ma_z200[gld_idx] > 0.0 and p_v3[gld_idx] >= 0.55:
        shy_share, gld_share = 0.65, 0.35
    else:
        shy_share, gld_share = 1.00, 0.00

    w_out[shy_idx] += freed * shy_share
    w_out[gld_idx] += freed * gld_share
    return w_out, freed * shy_share, freed * gld_share


def run_global_tournament(horizon: int = 20, top_k: int = 3, cost_bps: float = 10.0) -> Dict:
    df, macro_f, asset_feats = load_global_dataset()
    WARMUP_CUBE = 126
    fuzzy45 = compute_v3_fuzzy_matrix(macro_f, warmup=WARMUP_CUBE, refit=126)

    n = len(df)
    prices = df[ASSETS].values.astype(float)
    daily_asset_rets = np.zeros_like(prices)
    daily_asset_rets[1:] = prices[1:] / prices[:-1] - 1.0
    spy_rets = df["SPY"].pct_change().fillna(0.0).values.astype(float)
    tlt_rets = df["TLT"].pct_change().fillna(0.0).values.astype(float)
    bal6040_rets = 0.60 * spy_rets + 0.40 * tlt_rets

    fwd_h = np.full((n, len(ASSETS)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd_h = np.full((n, 1), np.nan)
    ew_fwd_h[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_excess = fwd_h - ew_fwd_h
    y_win = (y_excess > 0.0).astype(int)

    X_macro_raw = macro_f[MACRO_CUBE_COLS + EXTRA_MACRO_COLS].values.astype(float)
    X_asset = np.stack([asset_feats[s][ASSET_ML_COLS].values.astype(float) for s in ASSETS], axis=1)
    vol20_mat = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in ASSETS], axis=1)
    ma200_mat = np.stack([asset_feats[s]["ma_z200"].values.astype(float) for s in ASSETS], axis=1)

    START_T = 252  # ~Nov 2007 (captures full 2008 GFC, 2011, 2015, 2020, 2022, 2024-26!)
    rebal_ts = list(range(START_T, n - horizon, horizon))

    algos = [
        "Mom60_Top3",
        "SharpeMom_Top3",
        "Logistic_Macro_Top3",
        "HistGB_Pooled_Top3",
        "Pure_V3_Fuzzy45_Top3",
        "Meta_NoV3_Ablation",
        "Global_Meta5_V3",
        "Meta5_V3_Defensive",
    ]
    scores_all = {a: np.zeros((len(rebal_ts), len(ASSETS))) for a in algos}
    probs_all = {a: np.full((len(rebal_ts), len(ASSETS)), 0.5) for a in algos}
    weights_all = {a: np.zeros((len(rebal_ts), len(ASSETS))) for a in algos}

    v3_idx = list(range(0, 18)) + [42, 43, 44]
    v3_clfs = None
    ridge_models = None
    gb_clf = None
    last_fit_idx = -999

    def _fit_at(t_curr: int):
        tr_ts = np.arange(WARMUP_CUBE, t_curr - horizon + 1, 5)
        tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
        if len(tr_ts) > 300:
            tr_ts = tr_ts[-300:]
        X_v3_tr = fuzzy45[tr_ts][:, v3_idx]
        v3_c, rd_m, pooled_X, pooled_y = [], [], [], []
        for j in range(len(ASSETS)):
            sc_v3 = StandardScaler()
            clf_v3 = LogisticRegression(C=0.2, max_iter=300).fit(sc_v3.fit_transform(X_v3_tr), y_win[tr_ts, j])
            v3_c.append((sc_v3, clf_v3))

            Xj = np.hstack([X_macro_raw[tr_ts], X_asset[tr_ts, j]])
            sc_r = StandardScaler()
            Xj_s = sc_r.fit_transform(Xj)
            rd = Ridge(alpha=150.0).fit(Xj_s, y_excess[tr_ts, j])
            clf_r = LogisticRegression(C=0.1, max_iter=300).fit(Xj_s, y_win[tr_ts, j])
            rd_m.append((sc_r, rd, clf_r))

            oh = np.zeros((len(tr_ts), len(ASSETS)))
            oh[:, j] = 1.0
            pooled_X.append(np.hstack([X_v3_tr, X_macro_raw[tr_ts], X_asset[tr_ts, j], oh]))
            pooled_y.append(y_win[tr_ts, j])

        gb = HistGradientBoostingClassifier(
            max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=5.0, random_state=42
        ).fit(np.vstack(pooled_X), np.concatenate(pooled_y))
        return v3_c, rd_m, gb

    for r_idx, t in enumerate(rebal_ts):
        if v3_clfs is None or (r_idx - last_fit_idx) >= 12:
            last_fit_idx = r_idx
            v3_clfs, ridge_models, gb_clf = _fit_at(t)

        m60 = X_asset[t, :, 2]
        sh_blend = 0.25 * X_asset[t, :, 8] + 0.45 * X_asset[t, :, 9] + 0.30 * X_asset[t, :, 10]
        p_v3 = np.zeros(len(ASSETS))
        r_rd = np.zeros(len(ASSETS))
        p_log = np.zeros(len(ASSETS))
        rows_gb = []
        for j in range(len(ASSETS)):
            sc_v3, clf_v3 = v3_clfs[j]
            p_v3[j] = float(clf_v3.predict_proba(sc_v3.transform(fuzzy45[t : t + 1, v3_idx]))[0, 1])

            sc_r, rd, clf_r = ridge_models[j]
            Xj_t = sc_r.transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1))
            r_rd[j] = float(rd.predict(Xj_t)[0])
            p_log[j] = float(clf_r.predict_proba(Xj_t)[0, 1])

            oh = np.zeros(len(ASSETS))
            oh[j] = 1.0
            rows_gb.append(np.concatenate([fuzzy45[t, v3_idx], X_macro_raw[t], X_asset[t, j], oh]))

        p_gb = gb_clf.predict_proba(np.vstack(rows_gb))[:, 1]
        meta_nov3 = 0.58 * _z_row(r_rd) + 0.42 * _z_row(sh_blend)
        meta_v3 = 0.40 * _z_row(p_v3) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_blend)

        scores_all["Mom60_Top3"][r_idx] = m60
        scores_all["SharpeMom_Top3"][r_idx] = sh_blend
        scores_all["Logistic_Macro_Top3"][r_idx] = p_log
        probs_all["Logistic_Macro_Top3"][r_idx] = p_log
        scores_all["HistGB_Pooled_Top3"][r_idx] = p_gb
        probs_all["HistGB_Pooled_Top3"][r_idx] = p_gb
        scores_all["Pure_V3_Fuzzy45_Top3"][r_idx] = p_v3
        probs_all["Pure_V3_Fuzzy45_Top3"][r_idx] = p_v3
        scores_all["Meta_NoV3_Ablation"][r_idx] = meta_nov3
        scores_all["Global_Meta5_V3"][r_idx] = meta_v3
        scores_all["Meta5_V3_Defensive"][r_idx] = meta_v3
        p_meta = 0.5 * p_v3 + 0.5 * (1.0 / (1.0 + np.exp(-_z_row(r_rd))))
        probs_all["Global_Meta5_V3"][r_idx] = p_meta
        probs_all["Meta5_V3_Defensive"][r_idx] = p_meta

        for a in algos:
            sc = scores_all[a][r_idx]
            picks = np.argsort(sc)[-top_k:]
            w = np.zeros(len(ASSETS))
            if a in ("Meta_NoV3_Ablation", "Global_Meta5_V3", "Meta5_V3_Defensive"):
                iv = 1.0 / vol20_mat[t, picks]
                w[picks] = iv / iv.sum()
                if a == "Meta5_V3_Defensive":
                    w, _, _ = compute_defensive_overlay(
                        w, picks, sh_blend, float(fuzzy45[t, 44]), p_v3, ma200_mat[t]
                    )
            else:
                w[picks] = 1.0 / top_k
            weights_all[a][r_idx] = w

    eval_start = rebal_ts[0] + 1
    eval_end = rebal_ts[-1] + horizon + 1
    dates_eval = df["date"].iloc[eval_start:eval_end].values
    spy_eval = spy_rets[eval_start:eval_end]
    bal_eval = bal6040_rets[eval_start:eval_end]
    ew_eval = daily_asset_rets[eval_start:eval_end].mean(axis=1)

    sim_rets: Dict[str, np.ndarray] = {}
    turns: Dict[str, float] = {}
    for a in algos:
        segs = []
        prev_w = np.zeros(len(ASSETS))
        tot_turn = 0.0
        for r_idx, t in enumerate(rebal_ts):
            w = weights_all[a][r_idx]
            turn = float(np.abs(w - prev_w).sum())
            tot_turn += turn
            seg = (daily_asset_rets[t + 1 : t + horizon + 1] @ w).copy()
            seg[0] -= turn * (cost_bps / 10000.0)
            segs.append(seg)
            prev_w = w
        sim_rets[a] = np.concatenate(segs)
        turns[a] = tot_turn / len(rebal_ts)

    return {
        "df": df,
        "macro_f": macro_f,
        "fuzzy45": fuzzy45,
        "rebal_ts": rebal_ts,
        "dates_eval": dates_eval,
        "spy_eval": spy_eval,
        "bal_eval": bal_eval,
        "ew_eval": ew_eval,
        "sim_rets": sim_rets,
        "scores_all": scores_all,
        "probs_all": probs_all,
        "weights_all": weights_all,
        "y_win": y_win,
        "fwd_h": fwd_h,
        "algos": algos,
        "horizon": horizon,
        "top_k": top_k,
        "cost_bps": cost_bps,
        "v3_clfs": v3_clfs,
        "ridge_models": ridge_models,
        "X_macro_raw": X_macro_raw,
        "X_asset": X_asset,
        "vol20_mat": vol20_mat,
        "v3_idx": v3_idx,
    }


def print_report(res: Dict) -> None:
    df = res["df"]
    rebal_ts = res["rebal_ts"]
    dates_eval = res["dates_eval"]
    horizon = res["horizon"]
    top_k = res["top_k"]
    cost_bps = res["cost_bps"]
    y_win = res["y_win"]
    algos = res["algos"]

    print(
        f"=== GLOBAL MULTI-ASSET MACRO ROTATION TOURNAMENT ({dates_eval[0]} -> {dates_eval[-1]}, N={len(rebal_ts)} x {horizon}d periods, cost={cost_bps:.0f}bps) ===",
        flush=True,
    )
    print(f"Universe ({len(ASSETS)}): {', '.join(ASSETS)} (Top-{top_k} allocation)\n", flush=True)

    split_day = int(np.searchsorted(dates_eval, "2017-01-01"))
    split_reb = int(np.searchsorted([df["date"].iloc[t] for t in rebal_ts], "2017-01-01"))

    def _block(title: str, d_sl: slice, r_sl: slice) -> None:
        print(f"--- {title} ---", flush=True)
        print(f"{'Algorithm':<24} | {'Total%':>8} | {'CAGR%':>6} | {'Sharpe':>6} | {'MaxDD%':>7} | {'Calmar':>6} | {'AUC':>6}", flush=True)
        print("-" * 80, flush=True)
        for name, series in [
            ("Buy & Hold SPY", res["spy_eval"][d_sl]),
            ("Classic 60/40 SPY/TLT", res["bal_eval"][d_sl]),
            ("Equal-Weight 9 Assets", res["ew_eval"][d_sl]),
        ]:
            m = perf_metrics(series)
            print(f"{name:<24} | {m['tot']:+7.1f}% | {m['cagr']:5.2f}% | {m['sharpe']:6.2f} | {m['mdd']:+6.1f}% | {m['calmar']:6.2f} | {'--':>6}", flush=True)

        t_sub = rebal_ts[r_sl]
        y_flat = y_win[t_sub].ravel()
        for a in algos:
            m = perf_metrics(res["sim_rets"][a][d_sl])
            p_flat = res["probs_all"][a][r_sl].ravel()
            auc_str = f"{roc_auc_score(y_flat, p_flat):.4f}" if len(np.unique(p_flat)) > 2 else "  --  "
            print(f"{a:<24} | {m['tot']:+7.1f}% | {m['cagr']:5.2f}% | {m['sharpe']:6.2f} | {m['mdd']:+6.1f}% | {m['calmar']:6.2f} | {auc_str:>6}", flush=True)
        print(flush=True)

    _block("FULL ~19-YEAR WALK-FORWARD (2007-2026)", slice(0, len(dates_eval)), slice(0, len(rebal_ts)))
    _block("REGIME 1: GFC + EU DEBT + OIL BUST (2007-2016)", slice(0, split_day), slice(0, split_reb))
    _block("BLIND OOS 2: COVID + 2022 STAGFLATION + GOLD BREAKOUT (2017-2026)", slice(split_day, len(dates_eval)), slice(split_reb, len(rebal_ts)))

    # Crisis & Regime-Shift Year-by-Year Annual Returns (%)
    key_years = ["2008", "2011", "2015", "2018", "2020", "2022", "2024", "2025", "2026"]
    years_eval = np.array([d[:4] for d in dates_eval])
    cols = ["Buy&Hold SPY", "60/40", "HistGB", "Pure_V3", "Meta5_V3", "Meta5_Def"]
    print("--- KEY CRISIS & REGIME-SHIFT YEARS (Annual Return %) ---", flush=True)
    print(f"{'Year':<6} | " + " | ".join(f"{c:>13}" for c in cols), flush=True)
    print("-" * 98, flush=True)
    for yr in key_years:
        mask = years_eval == yr
        if not mask.any():
            continue
        vals = [
            (np.prod(1.0 + res["spy_eval"][mask]) - 1.0) * 100.0,
            (np.prod(1.0 + res["bal_eval"][mask]) - 1.0) * 100.0,
            (np.prod(1.0 + res["sim_rets"]["HistGB_Pooled_Top3"][mask]) - 1.0) * 100.0,
            (np.prod(1.0 + res["sim_rets"]["Pure_V3_Fuzzy45_Top3"][mask]) - 1.0) * 100.0,
            (np.prod(1.0 + res["sim_rets"]["Global_Meta5_V3"][mask]) - 1.0) * 100.0,
            (np.prod(1.0 + res["sim_rets"]["Meta5_V3_Defensive"][mask]) - 1.0) * 100.0,
        ]
        print(f"{yr:<6} | " + " | ".join(f"{v:+12.1f}%" for v in vals), flush=True)


if __name__ == "__main__":
    report = run_global_tournament()
    print_report(report)
