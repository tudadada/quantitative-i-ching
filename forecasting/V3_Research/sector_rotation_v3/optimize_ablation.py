"""Ablation & Meta-Model Discovery on 20-year US Sector Rotation (strictly walk-forward)."""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from features import ASSETS, load_sector_dataset
from tournament import (
    ASSET_ML_COLS,
    EXTRA_MACRO_COLS,
    MACRO_CUBE_COLS,
    compute_v3_fuzzy_matrix,
    perf_metrics,
)


def run_ablation(horizon: int = 20, cost_bps: float = 10.0) -> None:
    df, macro_f, asset_feats = load_sector_dataset()
    fuzzy45 = compute_v3_fuzzy_matrix(macro_f, warmup=252, refit=252)

    n = len(df)
    prices = df[ASSETS].values.astype(float)
    daily_asset_rets = np.zeros_like(prices)
    daily_asset_rets[1:] = prices[1:] / prices[:-1] - 1.0
    spy_rets = df["SPY"].pct_change().fillna(0.0).values.astype(float)

    fwd_h = np.full((n, len(ASSETS)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd_h = np.zeros((n, 1))
    ew_fwd_h[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_excess = fwd_h - ew_fwd_h
    y_win = (y_excess > 0.0).astype(int)

    X_macro_raw = macro_f[MACRO_CUBE_COLS + EXTRA_MACRO_COLS].values.astype(float)
    X_asset = np.stack([asset_feats[s][ASSET_ML_COLS].values.astype(float) for s in ASSETS], axis=1)
    vol20_mat = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in ASSETS], axis=1)

    START_T = 504
    rebal_ts = list(range(START_T, n - horizon, horizon))
    v3_idx = list(range(0, 18)) + [42, 43, 44]

    v3_clfs, ridge_models = None, None
    last_fit = -999

    p_v3_all = np.zeros((len(rebal_ts), len(ASSETS)))
    r_pred_all = np.zeros((len(rebal_ts), len(ASSETS)))
    sh_all = np.zeros((len(rebal_ts), len(ASSETS)))
    v3_risk_arr = np.zeros(len(rebal_ts))

    for r_idx, t in enumerate(rebal_ts):
        if v3_clfs is None or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            tr_ts = np.arange(252, t - horizon + 1, 5)
            tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
            if len(tr_ts) > 300:
                tr_ts = tr_ts[-300:]
            X_v3_tr = fuzzy45[tr_ts][:, v3_idx]
            v3_clfs, ridge_models = [], []
            for j in range(len(ASSETS)):
                sc_v3 = StandardScaler()
                clf_j = LogisticRegression(C=0.2, max_iter=300).fit(sc_v3.fit_transform(X_v3_tr), y_win[tr_ts, j])
                v3_clfs.append((sc_v3, clf_j))

                Xj = np.hstack([X_macro_raw[tr_ts], X_asset[tr_ts, j]])
                sc_r = StandardScaler()
                rd = Ridge(alpha=150.0).fit(sc_r.fit_transform(Xj), y_excess[tr_ts, j])
                ridge_models.append((sc_r, rd))

        sh_blend = 0.25 * X_asset[t, :, 8] + 0.45 * X_asset[t, :, 9] + 0.30 * X_asset[t, :, 10]
        sh_all[r_idx] = sh_blend
        v3_risk_arr[r_idx] = float(fuzzy45[t, 44])
        for j in range(len(ASSETS)):
            sc_v3, clf_j = v3_clfs[j]
            p_v3_all[r_idx, j] = float(clf_j.predict_proba(sc_v3.transform(fuzzy45[t : t + 1, v3_idx]))[0, 1])
            sc_r, rd = ridge_models[j]
            Xj_t = sc_r.transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1))
            r_pred_all[r_idx, j] = float(rd.predict(Xj_t)[0])

    def z_rows(mat: np.ndarray) -> np.ndarray:
        m = mat.mean(axis=1, keepdims=True)
        s = np.maximum(mat.std(axis=1, keepdims=True), 1e-6)
        return (mat - m) / s

    z_v3 = z_rows(p_v3_all)
    z_rd = z_rows(r_pred_all)
    z_sh = z_rows(sh_all)

    eval_start = rebal_ts[0]
    eval_end = rebal_ts[-1] + horizon
    dates_eval = df["date"].iloc[eval_start:eval_end].values
    spy_eval = spy_rets[eval_start:eval_end]
    split_day = int(np.searchsorted(dates_eval, "2017-01-01"))
    split_reb = int(np.searchsorted([df["date"].iloc[t] for t in rebal_ts], "2017-01-01"))
    spy_20d = np.array([(df["SPY"].iloc[t + horizon] / df["SPY"].iloc[t] - 1.0) for t in rebal_ts])

    def eval_strategy(name: str, sc_mat: np.ndarray, top_k: int = 2, inv_vol: bool = True, def_gate: bool = False) -> None:
        weights = np.zeros((len(rebal_ts), len(ASSETS)))
        for r_idx, t in enumerate(rebal_ts):
            sc = sc_mat[r_idx].copy()
            if def_gate and v3_risk_arr[r_idx] >= 0.58:
                # Penalize equity cyclicals whose 200d MA z-score is negative when V3 macro cube risk >= 58%
                for j in (0, 1, 2, 4):  # XLK, XLE, XLF, XLI
                    if X_asset[t, j, 13] < 0.0:  # ma_z200 < 0
                        sc[j] -= 1.0
            picks = np.argsort(sc)[-top_k:]
            w = np.zeros(len(ASSETS))
            if inv_vol:
                iv = 1.0 / vol20_mat[t, picks]
                w[picks] = iv / iv.sum()
            else:
                w[picks] = 1.0 / top_k
            weights[r_idx] = w

        port_rets = []
        prev_w = np.zeros(len(ASSETS))
        for r_idx, t in enumerate(rebal_ts):
            w = weights[r_idx]
            tc = float(np.abs(w - prev_w).sum()) * (cost_bps / 10000.0)
            seg = daily_asset_rets[t + 1 : t + horizon + 1] @ w
            seg[0] -= tc
            port_rets.append(seg)
            prev_w = w
        r_arr = np.concatenate(port_rets)
        m_full = perf_metrics(r_arr)
        m_h1 = perf_metrics(r_arr[:split_day])
        m_h2 = perf_metrics(r_arr[split_day:])
        port_20d = np.array([weights[i] @ fwd_h[rebal_ts[i]] for i in range(len(rebal_ts))])
        beat_spy = float((port_20d > spy_20d).mean() * 100.0)
        auc = float(roc_auc_score(y_win[rebal_ts].reshape(-1), sc_mat.reshape(-1)))

        top1_idx = np.argmax(sc_mat, axis=1)
        top1_ret = np.array([fwd_h[rebal_ts[i], top1_idx[i]] for i in range(len(rebal_ts))])
        top1_abs = float((top1_ret > 0).mean() * 100.0)
        hi = np.max(sc_mat, axis=1) >= np.quantile(np.max(sc_mat, axis=1), 0.70)
        hi_abs = float((top1_ret[hi] > 0).mean() * 100.0)
        hi_ew = float((y_excess[np.array(rebal_ts)[hi], top1_idx[hi]] > 0).mean() * 100.0)
        print(
            f"{name:<32} | Full: {m_full['cagr']:5.2f}% Sh={m_full['sharpe']:.2f} DD={m_full['mdd']:+5.1f}% Cal={m_full['calmar']:.2f} | "
            f"H1(07-16):{m_h1['cagr']:5.2f}% Sh={m_h1['sharpe']:.2f} | H2(17-26):{m_h2['cagr']:5.2f}% Sh={m_h2['sharpe']:.2f} | "
            f"BeatSPY={beat_spy:4.1f}% AUC={auc:.4f} | Top1Win={top1_abs:4.1f}% (HiConf={hi_abs:4.1f}%/EW={hi_ew:4.1f}%)",
            flush=True,
        )

    m_s_full = perf_metrics(spy_eval)
    m_s_h1 = perf_metrics(spy_eval[:split_day])
    m_s_h2 = perf_metrics(spy_eval[split_day:])
    print(f"Benchmark SPY                    | Full: {m_s_full['cagr']:5.2f}% Sh={m_s_full['sharpe']:.2f} DD={m_s_full['mdd']:+5.1f}% Cal={m_s_full['calmar']:.2f} | H1(07-16):{m_s_h1['cagr']:5.2f}% Sh={m_s_h1['sharpe']:.2f} | H2(17-26):{m_s_h2['cagr']:5.2f}% Sh={m_s_h2['sharpe']:.2f}")
    print("-" * 165)

    eval_strategy("Meta1: 50%V3 + 50%Ridge (Top2 EW)", 0.5 * z_v3 + 0.5 * z_rd, top_k=2, inv_vol=False)
    eval_strategy("Meta2: 50%V3 + 50%Ridge (InvVol)", 0.5 * z_v3 + 0.5 * z_rd, top_k=2, inv_vol=True)
    eval_strategy("Meta3: 40%V3+35%Rd+25%Sh (InvVol)", 0.40 * z_v3 + 0.35 * z_rd + 0.25 * z_sh, top_k=2, inv_vol=True)
    eval_strategy("Meta4: Meta3 + V3 TrendGate", 0.40 * z_v3 + 0.35 * z_rd + 0.25 * z_sh, top_k=2, inv_vol=True, def_gate=True)
    eval_strategy("Meta5: Meta3 (Top3 InvVol)", 0.40 * z_v3 + 0.35 * z_rd + 0.25 * z_sh, top_k=3, inv_vol=True, def_gate=False)
    eval_strategy("Meta6: Meta3 + Gate (Top3 InvVol)", 0.40 * z_v3 + 0.35 * z_rd + 0.25 * z_sh, top_k=3, inv_vol=True, def_gate=True)
    eval_strategy("Meta7: 50%V3 + 50%Sh + Gate(Top2)", 0.50 * z_v3 + 0.50 * z_sh, top_k=2, inv_vol=True, def_gate=True)


if __name__ == "__main__":
    run_ablation(horizon=20, cost_bps=10.0)
