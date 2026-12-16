"""6-Month (120-day) Walk-Forward Evaluation & Live Signal for US Sector ETFs."""

import numpy as np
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


def _z_row(vec: np.ndarray) -> np.ndarray:
    return (vec - vec.mean()) / max(float(vec.std()), 1e-6)


def run_6m_evaluation(horizon: int = 120, rebal_step: int = 60, top_k: int = 3, cost_bps: float = 10.0) -> None:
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
    v3_idx = list(range(0, 18)) + [42, 43, 44]

    def fit_heads(t_end: int):
        tr_ts = np.arange(252, t_end - horizon + 1, 5)
        tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
        if len(tr_ts) > 300:
            tr_ts = tr_ts[-300:]
        X_v3_tr = fuzzy45[tr_ts][:, v3_idx]
        v3_c, rd_m = [], []
        for j in range(len(ASSETS)):
            sc_v3 = StandardScaler()
            clf_j = LogisticRegression(C=0.2, max_iter=300).fit(sc_v3.fit_transform(X_v3_tr), y_win[tr_ts, j])
            v3_c.append((sc_v3, clf_j))
            Xj = np.hstack([X_macro_raw[tr_ts], X_asset[tr_ts, j]])
            sc_r = StandardScaler()
            rd = Ridge(alpha=150.0).fit(sc_r.fit_transform(Xj), y_excess[tr_ts, j])
            rd_m.append((sc_r, rd))
        return v3_c, rd_m

    def score_day(t: int, v3_c, rd_m):
        sh_blend = 0.25 * X_asset[t, :, 8] + 0.45 * X_asset[t, :, 9] + 0.30 * X_asset[t, :, 10]
        p_v3 = np.zeros(len(ASSETS))
        r_rd = np.zeros(len(ASSETS))
        for j in range(len(ASSETS)):
            sc_v3, clf_j = v3_c[j]
            p_v3[j] = float(clf_j.predict_proba(sc_v3.transform(fuzzy45[t : t + 1, v3_idx]))[0, 1])
            sc_r, rd = rd_m[j]
            Xj_t = sc_r.transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1))
            r_rd[j] = float(rd.predict(Xj_t)[0])
        meta = 0.40 * _z_row(p_v3) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_blend)
        return meta, p_v3, r_rd, sh_blend

    START_T = 630
    rebal_ts = list(range(START_T, n - rebal_step, rebal_step))
    v3_c, rd_m = None, None
    last_fit = -999
    algos = ["V3_6M", "Ridge_6M", "Sharpe_6M", "Meta5_6M_Top3"]
    scores_all = {a: np.zeros((len(rebal_ts), len(ASSETS))) for a in algos}
    port_rets = {a: [] for a in algos}
    prev_w = {a: np.zeros(len(ASSETS)) for a in algos}

    for r_idx, t in enumerate(rebal_ts):
        if v3_c is None or (r_idx - last_fit) >= 4:
            last_fit = r_idx
            v3_c, rd_m = fit_heads(t)
        meta, p_v3, r_rd, sh_b = score_day(t, v3_c, rd_m)
        scores_all["V3_6M"][r_idx] = p_v3
        scores_all["Ridge_6M"][r_idx] = r_rd
        scores_all["Sharpe_6M"][r_idx] = sh_b
        scores_all["Meta5_6M_Top3"][r_idx] = meta

        for a in algos:
            sc = scores_all[a][r_idx]
            picks = np.argsort(sc)[-top_k:]
            w = np.zeros(len(ASSETS))
            if a == "Meta5_6M_Top3":
                iv = 1.0 / vol20_mat[t, picks]
                w[picks] = iv / iv.sum()
            else:
                w[picks] = 1.0 / top_k
            tc = float(np.abs(w - prev_w[a]).sum()) * (cost_bps / 10000.0)
            seg = daily_asset_rets[t + 1 : t + rebal_step + 1] @ w
            seg[0] -= tc
            port_rets[a].append(seg)
            prev_w[a] = w

    eval_start = rebal_ts[0]
    eval_end = rebal_ts[-1] + rebal_step
    spy_eval = spy_rets[eval_start:eval_end]
    m_spy = perf_metrics(spy_eval)
    print(f"=== 6-MONTH HORIZON (target=120d, rebal={rebal_step}d) WALK-FORWARD ({df['date'].iloc[eval_start]} -> {df['date'].iloc[eval_end-1]}) ===")
    print(f"SPY Benchmark      | Total={m_spy['tot']:+6.1f}%, CAGR={m_spy['cagr']:5.2f}%, Sharpe={m_spy['sharpe']:.2f}, MaxDD={m_spy['mdd']:+5.1f}%, Calmar={m_spy['calmar']:.2f}")

    # Evaluate 120d AUC and Top-1 120d absolute win rate on valid rebalances (where t+120 < n)
    valid_r = [i for i, t in enumerate(rebal_ts) if t + horizon < n]
    valid_t = [rebal_ts[i] for i in valid_r]
    for a in algos:
        r_arr = np.concatenate(port_rets[a])
        ma = perf_metrics(r_arr)
        auc = float(roc_auc_score(y_win[valid_t].reshape(-1), scores_all[a][valid_r].reshape(-1)))
        top1_idx = np.argmax(scores_all[a][valid_r], axis=1)
        top1_120 = np.array([fwd_h[valid_t[k], top1_idx[k]] for k in range(len(valid_t))])
        abs_win = float((top1_120 > 0).mean() * 100.0)
        beat_ew = float((y_excess[valid_t, top1_idx] > 0).mean() * 100.0)
        print(f"{a:<18} | Total={ma['tot']:+6.1f}%, CAGR={ma['cagr']:5.2f}%, Sharpe={ma['sharpe']:.2f}, MaxDD={ma['mdd']:+5.1f}%, Calmar={ma['calmar']:.2f} | 120d AUC={auc:.4f}, Top1 AbsWin={abs_win:5.1f}%, BeatEW={beat_ew:5.1f}%", flush=True)

    # Live 6-month (120d) signal as of latest date
    v3_live, rd_live = fit_heads(n - 1)
    meta_live, p_v3_live, r_rd_live, sh_live = score_day(n - 1, v3_live, rd_live)
    picks_live = np.argsort(meta_live)[-top_k:]
    w_live = np.zeros(len(ASSETS))
    iv_live = 1.0 / vol20_mat[n - 1, picks_live]
    w_live[picks_live] = iv_live / iv_live.sum()

    print(f"\n--- LIVE 6-MONTH (120d) SECTOR SIGNAL AS OF {df['date'].iloc[-1]} (V3 Macro Risk={fuzzy45[n-1, 44]*100:.1f}%) ---")
    for rk, j in enumerate(np.argsort(meta_live)[::-1], 1):
        wt = f"{w_live[j]*100:5.1f}%" if w_live[j] > 0 else "  0.0%"
        print(f"  #{rk} {ASSETS[j]:<4} | Weight={wt} | Meta6M={meta_live[j]:+5.2f} | V3_P(6M)={p_v3_live[j]*100:5.1f}% | RidgeExp6M={r_rd_live[j]*100:+6.2f}% | Sharpe={sh_live[j]:+5.2f} | Vol20={vol20_mat[n-1,j]*100:5.1f}%", flush=True)


if __name__ == "__main__":
    run_6m_evaluation()
