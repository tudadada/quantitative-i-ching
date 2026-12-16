"""Strict Walk-Forward Quantitative Tournament across 20+ years (2005-2026) of US Sectors."""

import os
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, MultiScaleFilter6, PolarityMode
from features import ASSETS, load_sector_dataset

MACRO_CUBE_COLS = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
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
EXTRA_MACRO_COLS = ["spy_ret20", "spy_ret60", "gld_tlt_rel20", "cpi_yoy_lag1", "baa_lag1"]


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


def compute_v3_fuzzy_matrix(macro_f: pd.DataFrame, warmup: int = 252, refit: int = 252) -> np.ndarray:
    """Walk-forward extract 45-dim Fuzzy Hypercube state vector (plus 6 raw macro vals) with zero look-ahead."""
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
    eq = np.cumprod(1.0 + daily_rets)
    tot = (eq[-1] - 1.0) * 100.0
    cagr = (eq[-1] ** (252.0 / max(n, 1)) - 1.0) * 100.0
    vol = np.std(daily_rets) * np.sqrt(252.0) * 100.0
    sharpe = (np.mean(daily_rets) * 252.0) / max(np.std(daily_rets) * np.sqrt(252.0), 1e-9)
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    calmar = cagr / max(abs(mdd), 1e-6)
    return {"tot": tot, "cagr": cagr, "vol": vol, "sharpe": sharpe, "mdd": mdd, "calmar": calmar}


def run_tournament(horizon: int = 20, top_k: int = 2, cost_bps: float = 10.0) -> None:
    df, macro_f, asset_feats = load_sector_dataset()
    fuzzy45 = compute_v3_fuzzy_matrix(macro_f, warmup=252, refit=252)

    n = len(df)
    prices = df[ASSETS].values.astype(float)
    daily_asset_rets = np.zeros_like(prices)
    daily_asset_rets[1:] = prices[1:] / prices[:-1] - 1.0
    spy_rets = df["SPY"].pct_change().fillna(0.0).values.astype(float)

    # Forward horizon return relative to equal-weight 7-asset basket (pure cross-sectional alpha)
    fwd_h = np.full((n, len(ASSETS)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd_h = np.nanmean(fwd_h, axis=1, keepdims=True)
    y_excess = fwd_h - ew_fwd_h
    y_win = (y_excess > 0.0).astype(int)

    # Pre-build feature tensors
    X_macro_raw = macro_f[MACRO_CUBE_COLS + EXTRA_MACRO_COLS].values.astype(float)
    X_asset = np.stack([asset_feats[s][ASSET_ML_COLS].values.astype(float) for s in ASSETS], axis=1)  # (N, 7, 14)
    vol20_mat = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in ASSETS], axis=1)

    # Rebalance dates every `horizon` days starting after 252d macro warmup + 252d initial train = 504
    START_T = 504
    rebal_ts = list(range(START_T, n - horizon, horizon))

    # Models:
    # 1) Mom60: trailing 60d raw return
    # 2) SharpeMom: blend(sharpe_20, sharpe_60, sharpe_120)
    # 3) V3_Fuzzy_Supervised: Untouched engine_v3 45-dim state -> LogisticRegression P(asset > EW) per asset
    # 4) ML_Ridge_Multi: Ridge on Macro + Asset features -> expected excess return
    # 5) ML_HistGB_Clf: HistGradientBoostingClassifier on pooled (Macro + Asset + asset_id) -> P(asset > EW)
    # 6) Hybrid_V3_Trend: Combine V3_Fuzzy_Supervised prob + Vol-adjusted Trend + V3 Risk-gated Defensive tilt

    algos = [
        "Mom60_Top2",
        "SharpeMom_Top2",
        "V3_Fuzzy45_Clf_Top2",
        "ML_Ridge_Multi_Top2",
        "ML_HistGB_Clf_Top2",
        "Hybrid_V3_Trend_InvVol",
    ]
    scores_all = {a: np.zeros((len(rebal_ts), len(ASSETS))) for a in algos}
    probs_all = {a: np.full((len(rebal_ts), len(ASSETS)), 0.5) for a in algos}
    weights_all = {a: np.zeros((len(rebal_ts), len(ASSETS))) for a in algos}

    # Walk-forward refit every 6 rebalances (~6 months) strictly on t_tr <= t - horizon (ZERO leakage!)
    v3_clfs = None
    ridge_models = None
    gb_clf = None
    gb_scaler = None
    last_fit_idx = -999

    for r_idx, t in enumerate(rebal_ts):
        if v3_clfs is None or (r_idx - last_fit_idx) >= 12:
            last_fit_idx = r_idx
            # Training window: all days in [252, t - horizon] sampled every 5 days for speed & decorrelation
            tr_ts = np.arange(252, t - horizon + 1, 5)
            tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
            # Limit to rolling 1500 trading days (~6 years) to adapt to modern regimes cleanly
            if len(tr_ts) > 300:
                tr_ts = tr_ts[-300:]

            v3_clfs = []
            ridge_models = []
            # Select subset of V3 fuzzy45 dims (mu[0:6], delta[6:12], mu_core[12:18], tension/pol/risk[42:45]) = 21 clean non-collinear dims
            v3_idx = list(range(0, 18)) + [42, 43, 44]
            X_v3_tr = fuzzy45[tr_ts][:, v3_idx]

            pooled_X, pooled_y = [], []
            for j in range(len(ASSETS)):
                sc_v3 = StandardScaler()
                Xv3_s = sc_v3.fit_transform(X_v3_tr)
                clf_j = LogisticRegression(C=0.2, max_iter=300)
                clf_j.fit(Xv3_s, y_win[tr_ts, j])
                v3_clfs.append((sc_v3, clf_j, v3_idx))

                Xj = np.hstack([X_macro_raw[tr_ts], X_asset[tr_ts, j]])
                sc_r = StandardScaler()
                Xj_s = sc_r.fit_transform(Xj)
                rd = Ridge(alpha=150.0)
                rd.fit(Xj_s, y_excess[tr_ts, j])
                clf_r = LogisticRegression(C=0.1, max_iter=300)
                clf_r.fit(Xj_s, y_win[tr_ts, j])
                ridge_models.append((sc_r, rd, clf_r))

                one_hot = np.zeros((len(tr_ts), len(ASSETS)))
                one_hot[:, j] = 1.0
                pooled_X.append(np.hstack([X_v3_tr, X_macro_raw[tr_ts], X_asset[tr_ts, j], one_hot]))
                pooled_y.append(y_win[tr_ts, j])

            Xp = np.vstack(pooled_X)
            yp = np.concatenate(pooled_y)
            gb_clf = HistGradientBoostingClassifier(max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=5.0, random_state=42)
            gb_clf.fit(Xp, yp)

        # Inference at time t (strictly causal)
        # 1. Mom60
        m60 = X_asset[t, :, 2]  # ret_60
        scores_all["Mom60_Top2"][r_idx] = m60

        # 2. SharpeMom
        sh_blend = 0.25 * X_asset[t, :, 8] + 0.45 * X_asset[t, :, 9] + 0.30 * X_asset[t, :, 10]
        scores_all["SharpeMom_Top2"][r_idx] = sh_blend

        # 3. V3 Fuzzy45 Clf
        for j in range(len(ASSETS)):
            sc_v3, clf_j, v3_idx = v3_clfs[j]
            p_v3 = float(clf_j.predict_proba(sc_v3.transform(fuzzy45[t : t + 1, v3_idx]))[0, 1])
            scores_all["V3_Fuzzy45_Clf_Top2"][r_idx, j] = p_v3
            probs_all["V3_Fuzzy45_Clf_Top2"][r_idx, j] = p_v3

        # 4. ML Ridge Multi
        for j in range(len(ASSETS)):
            sc_r, rd, clf_r = ridge_models[j]
            Xj_t = sc_r.transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1))
            scores_all["ML_Ridge_Multi_Top2"][r_idx, j] = float(rd.predict(Xj_t)[0])
            probs_all["ML_Ridge_Multi_Top2"][r_idx, j] = float(clf_r.predict_proba(Xj_t)[0, 1])

        # 5. ML HistGB Clf
        v3_idx = v3_clfs[0][2]
        rows_gb = []
        for j in range(len(ASSETS)):
            oh = np.zeros(len(ASSETS))
            oh[j] = 1.0
            rows_gb.append(np.concatenate([fuzzy45[t, v3_idx], X_macro_raw[t], X_asset[t, j], oh]))
        p_gb = gb_clf.predict_proba(np.vstack(rows_gb))[:, 1]
        scores_all["ML_HistGB_Clf_Top2"][r_idx] = p_gb
        probs_all["ML_HistGB_Clf_Top2"][r_idx] = p_gb

        # 6. Hybrid V3 Regime + Vol-Adjusted Trend (z-scored across the 7 assets + V3 risk gating)
        p_v3_row = probs_all["V3_Fuzzy45_Clf_Top2"][r_idx]
        p_v3_z = (p_v3_row - p_v3_row.mean()) / max(p_v3_row.std(), 1e-6)
        sh_z = (sh_blend - sh_blend.mean()) / max(sh_blend.std(), 1e-6)
        v3_risk = float(fuzzy45[t, 44])
        # Defensive tilt when V3 Macro Hypercube risk >= 0.55 (boost XLU, GLD, TLT; penalize cyclicals XLK, XLF, XLI)
        def_tilt = np.array([-0.5, 0.0, -0.5, 0.4, -0.5, 0.6, 0.5]) * (1.0 if v3_risk >= 0.55 else 0.0)
        hyb_score = 0.45 * p_v3_z + 0.55 * sh_z + 0.35 * def_tilt
        scores_all["Hybrid_V3_Trend_InvVol"][r_idx] = hyb_score
        # Convert hybrid score to calibrated confidence proxy
        probs_all["Hybrid_V3_Trend_InvVol"][r_idx] = 0.5 * p_v3_row + 0.5 * (1.0 / (1.0 + np.exp(-sh_blend)))

        # Assign Top-K weights
        for a in algos:
            sc = scores_all[a][r_idx]
            picks = np.argsort(sc)[-top_k:]
            w = np.zeros(len(ASSETS))
            if a == "Hybrid_V3_Trend_InvVol":
                inv_v = 1.0 / vol20_mat[t, picks]
                w[picks] = inv_v / inv_v.sum()
            else:
                w[picks] = 1.0 / top_k
            weights_all[a][r_idx] = w

    # Simulate daily portfolio returns with 10 bps round-trip transaction cost
    eval_start = rebal_ts[0]
    eval_end = rebal_ts[-1] + horizon
    dates_eval = df["date"].iloc[eval_start:eval_end].values
    spy_eval = spy_rets[eval_start:eval_end]
    ew_eval = daily_asset_rets[eval_start:eval_end].mean(axis=1)

    def sim_algo(algo_name: str) -> Tuple[np.ndarray, float]:
        port_rets = []
        prev_w = np.zeros(len(ASSETS))
        total_turn = 0.0
        for r_idx, t in enumerate(rebal_ts):
            w = weights_all[algo_name][r_idx]
            turn = float(np.abs(w - prev_w).sum())
            total_turn += turn
            tc = turn * (cost_bps / 10000.0)
            seg_r = daily_asset_rets[t + 1 : t + horizon + 1] @ w
            seg_r[0] -= tc
            port_rets.append(seg_r)
            prev_w = w
        return np.concatenate(port_rets), total_turn / len(rebal_ts)

    print(f"=== US SECTOR ROTATION QUANT TOURNAMENT ({dates_eval[0]} -> {dates_eval[-1]}, N={len(rebal_ts)} x {horizon}d periods, cost={cost_bps:.0f}bps) ===", flush=True)
    print(f"Universe: {', '.join(ASSETS)} (Top-{top_k} allocation)\n", flush=True)

    # Split point for Blind Out-of-Sample check: 2017-01-01
    split_day_idx = int(np.searchsorted(dates_eval, "2017-01-01"))
    split_rebal_idx = int(np.searchsorted([df["date"].iloc[t] for t in rebal_ts], "2017-01-01"))

    def print_block(label: str, d_sl: slice, r_sl: slice) -> None:
        print(f"--- {label} ---", flush=True)
        print(f"{'Algorithm':<26} | {'Total%':>8} | {'CAGR%':>6} | {'Sharpe':>6} | {'MaxDD%':>7} | {'Calmar':>6} | {'BeatSPY%':>8} | {'AUC':>6}", flush=True)
        print("-" * 94, flush=True)
        m_spy = perf_metrics(spy_eval[d_sl])
        print(f"{'Buy & Hold SPY':<26} | {m_spy['tot']:+7.1f}% | {m_spy['cagr']:5.2f}% | {m_spy['sharpe']:6.2f} | {m_spy['mdd']:+6.1f}% | {m_spy['calmar']:6.2f} | {'--':>8} | {'--':>6}", flush=True)
        m_ew = perf_metrics(ew_eval[d_sl])
        # Compute 20d period returns for SPY
        t_list = rebal_ts[r_sl]
        spy_20d = np.array([(df["SPY"].iloc[t + horizon] / df["SPY"].iloc[t] - 1.0) for t in t_list])
        ew_20d = np.array([ew_fwd_h[t, 0] for t in t_list])
        print(f"{'Equal-Weight (7 Assets)':<26} | {m_ew['tot']:+7.1f}% | {m_ew['cagr']:5.2f}% | {m_ew['sharpe']:6.2f} | {m_ew['mdd']:+6.1f}% | {m_ew['calmar']:6.2f} | {(ew_20d > spy_20d).mean()*100:7.1f}% | {'--':>6}", flush=True)

        for a in algos:
            r_arr, _ = sim_algo(a)
            ma = perf_metrics(r_arr[d_sl])
            # Period 20d return of portfolio
            port_20d = np.array([(weights_all[a][idx] @ fwd_h[rebal_ts[idx]]) for idx in range(*r_sl.indices(len(rebal_ts)))])
            beat_spy = float((port_20d > spy_20d).mean() * 100.0)
            y_true_sl = y_win[t_list].reshape(-1)
            if a in ("Mom60_Top2", "SharpeMom_Top2"):
                y_sc_sl = scores_all[a][r_sl].reshape(-1)
            else:
                y_sc_sl = probs_all[a][r_sl].reshape(-1)
            auc = float(roc_auc_score(y_true_sl, y_sc_sl))
            print(f"{a:<26} | {ma['tot']:+7.1f}% | {ma['cagr']:5.2f}% | {ma['sharpe']:6.2f} | {ma['mdd']:+6.1f}% | {ma['calmar']:6.2f} | {beat_spy:7.1f}% | {auc:6.4f}", flush=True)
        print("", flush=True)

    print_block("FULL 20-YEAR WALK-FORWARD (2006 -> 2026)", slice(0, len(dates_eval)), slice(0, len(rebal_ts)))
    print_block("FIRST HALF: GFC & RECOVERY (2006 -> 2016)", slice(0, split_day_idx), slice(0, split_rebal_idx))
    print_block("SECOND HALF / BLIND RECENT ERA (2017 -> 2026)", slice(split_day_idx, len(dates_eval)), slice(split_rebal_idx, len(rebal_ts)))

    # High-confidence trade win-rate analysis (absolute 20d positive rate & relative beat-EW rate)
    print("--- TOP-1 PICK & HIGH-CONFIDENCE WIN-RATE ANALYSIS (2006 -> 2026) ---", flush=True)
    for a in algos:
        top1_idx = np.argmax(scores_all[a], axis=1)
        top1_abs_ret = np.array([fwd_h[rebal_ts[i], top1_idx[i]] for i in range(len(rebal_ts))])
        top1_beat_ew = np.array([y_excess[rebal_ts[i], top1_idx[i]] > 0 for i in range(len(rebal_ts))])
        abs_win = float((top1_abs_ret > 0).mean() * 100.0)
        rel_win = float(top1_beat_ew.mean() * 100.0)
        if a in ("V3_Fuzzy45_Clf_Top2", "ML_Ridge_Multi_Top2", "ML_HistGB_Clf_Top2", "Hybrid_V3_Trend_InvVol"):
            p_top1 = np.array([probs_all[a][i, top1_idx[i]] for i in range(len(rebal_ts))])
            hi_mask = p_top1 >= np.quantile(p_top1, 0.70)
            hi_abs = float((top1_abs_ret[hi_mask] > 0).mean() * 100.0)
            hi_rel = float(top1_beat_ew[hi_mask].mean() * 100.0)
            print(f"  {a:<26} | Top1 AbsWin={abs_win:5.1f}% | Top1 BeatEW={rel_win:5.1f}% | Top-30% Conf (N={hi_mask.sum():3d}): AbsWin={hi_abs:5.1f}%, BeatEW={hi_rel:5.1f}%, Avg20d={top1_abs_ret[hi_mask].mean()*100:+5.2f}%", flush=True)
        else:
            print(f"  {a:<26} | Top1 AbsWin={abs_win:5.1f}% | Top1 BeatEW={rel_win:5.1f}% | Avg20d={top1_abs_ret.mean()*100:+5.2f}%", flush=True)

    # Latest 2026-11-25 live rankings from top models
    print(f"\n--- LIVE SECTOR RANKING AS OF {df['date'].iloc[-1]} ---", flush=True)
    t_last = n - 1
    sh_last = 0.25 * X_asset[t_last, :, 8] + 0.45 * X_asset[t_last, :, 9] + 0.30 * X_asset[t_last, :, 10]
    p_v3_last = np.array([float(v3_clfs[j][1].predict_proba(v3_clfs[j][0].transform(fuzzy45[t_last : t_last + 1, v3_clfs[j][2]]))[0, 1]) for j in range(len(ASSETS))])
    p_v3_z = (p_v3_last - p_v3_last.mean()) / max(p_v3_last.std(), 1e-6)
    sh_z = (sh_last - sh_last.mean()) / max(sh_last.std(), 1e-6)
    v3_risk_last = float(fuzzy45[t_last, 44])
    def_tilt = np.array([-0.5, 0.0, -0.5, 0.4, -0.5, 0.6, 0.5]) * (1.0 if v3_risk_last >= 0.55 else 0.0)
    hyb_last = 0.45 * p_v3_z + 0.55 * sh_z + 0.35 * def_tilt
    print(f"  V3 Macro Cube Risk = {v3_risk_last*100:.1f}% (Defensive tilt {'ACTIVE' if v3_risk_last >= 0.55 else 'OFF'})", flush=True)
    order = np.argsort(hyb_last)[::-1]
    for rk, j in enumerate(order, 1):
        print(f"  #{rk} {ASSETS[j]:<4} | Hybrid={hyb_last[j]:+5.2f} | V3_P(BeatEW)={p_v3_last[j]*100:5.1f}% | SharpeBlend={sh_last[j]:+5.2f} | 60dRet={X_asset[t_last,j,2]*100:+6.2f}% | Vol20={vol20_mat[t_last,j]*100:5.1f}%", flush=True)


if __name__ == "__main__":
    run_tournament(horizon=20, top_k=2, cost_bps=10.0)
