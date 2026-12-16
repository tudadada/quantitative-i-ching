"""Production Champion Model: Meta-Ensemble (40% V3.0 Fuzzy45 + 35% Ridge Multi + 25% SharpeMom, Top-3 InvVol)."""

from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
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


def run_champion_signal(top_k: int = 3, horizon: int = 20, cost_bps: float = 10.0) -> Dict:
    """Train strictly causal walk-forward Champion Meta-Model and produce 2026-11 live weights."""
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

    START_T = 504
    rebal_ts = list(range(START_T, n - horizon, horizon))
    v3_c, rd_m = None, None
    last_fit = -999
    weights = np.zeros((len(rebal_ts), len(ASSETS)))
    port_rets = []
    prev_w = np.zeros(len(ASSETS))

    for r_idx, t in enumerate(rebal_ts):
        if v3_c is None or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            v3_c, rd_m = fit_heads(t)
        meta, _, _, _ = score_day(t, v3_c, rd_m)
        picks = np.argsort(meta)[-top_k:]
        w = np.zeros(len(ASSETS))
        iv = 1.0 / vol20_mat[t, picks]
        w[picks] = iv / iv.sum()
        weights[r_idx] = w
        tc = float(np.abs(w - prev_w).sum()) * (cost_bps / 10000.0)
        seg = daily_asset_rets[t + 1 : t + horizon + 1] @ w
        seg[0] -= tc
        port_rets.append(seg)
        prev_w = w

    r_arr = np.concatenate(port_rets)
    spy_eval = spy_rets[rebal_ts[0] : rebal_ts[-1] + horizon]
    m_champ = perf_metrics(r_arr)
    m_spy = perf_metrics(spy_eval)

    # Live ranking as of the very last day using the strictly causal model up to n-1
    v3_live, rd_live = fit_heads(n - 1)
    meta_live, p_v3_live, r_rd_live, sh_live = score_day(n - 1, v3_live, rd_live)
    picks_live = np.argsort(meta_live)[-top_k:]
    w_live = np.zeros(len(ASSETS))
    iv_live = 1.0 / vol20_mat[n - 1, picks_live]
    w_live[picks_live] = iv_live / iv_live.sum()

    ranking: List[Dict] = []
    for rk, j in enumerate(np.argsort(meta_live)[::-1], 1):
        ranking.append({
            "rank": rk,
            "asset": ASSETS[j],
            "meta_score": float(meta_live[j]),
            "v3_prob": float(p_v3_live[j]),
            "ridge_excess_20d": float(r_rd_live[j]),
            "sharpe_blend": float(sh_live[j]),
            "vol20": float(vol20_mat[n - 1, j]),
            "target_weight": float(w_live[j]),
        })

    return {
        "as_of": str(df["date"].iloc[-1]),
        "v3_macro_risk": float(fuzzy45[n - 1, 44]),
        "champion_metrics": m_champ,
        "spy_metrics": m_spy,
        "ranking": ranking,
    }


if __name__ == "__main__":
    out = run_champion_signal(top_k=3, horizon=20, cost_bps=10.0)
    cm, sm = out["champion_metrics"], out["spy_metrics"]
    print(f"=== CHAMPION MODEL (Meta5: 40% V3 + 35% Ridge + 25% SharpeMom, Top-3 InvVol) ===")
    print(f"20y Backtest (10bps cost): CAGR={cm['cagr']:.2f}% (Total {cm['tot']:+.1f}%), Sharpe={cm['sharpe']:.2f}, MaxDD={cm['mdd']:+.1f}%, Calmar={cm['calmar']:.2f}")
    print(f"SPY Benchmark             : CAGR={sm['cagr']:.2f}% (Total {sm['tot']:+.1f}%), Sharpe={sm['sharpe']:.2f}, MaxDD={sm['mdd']:+.1f}%, Calmar={sm['calmar']:.2f}")
    print(f"\nLive Portfolio Signal as of {out['as_of']} (V3 Macro Risk={out['v3_macro_risk']*100:.1f}%):")
    for r in out["ranking"]:
        wt = f"{r['target_weight']*100:5.1f}%" if r["target_weight"] > 0 else "  0.0%"
        print(f"  #{r['rank']} {r['asset']:<4} | Weight={wt} | MetaScore={r['meta_score']:+5.2f} | V3_P={r['v3_prob']*100:5.1f}% | RidgeExp={r['ridge_excess_20d']*100:+5.2f}% | Sharpe={r['sharpe_blend']:+5.2f} | Vol20={r['vol20']*100:5.1f}%")
