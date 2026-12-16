"""Live 2026-11 Global Multi-Asset Macro Radar & Top-3 InvVol Allocation (Raw + Defensive Valve)."""

from typing import Dict
import numpy as np
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler

from features import ASSETS, load_global_dataset
from tournament import (
    ASSET_ML_COLS,
    EXTRA_MACRO_COLS,
    MACRO_CUBE_COLS,
    _z_row,
    compute_defensive_overlay,
    compute_v3_fuzzy_matrix,
)


def compute_live_signal(horizon: int = 20, top_k: int = 3) -> Dict:
    df, macro_f, asset_feats = load_global_dataset()
    fuzzy45 = compute_v3_fuzzy_matrix(macro_f, warmup=126, refit=126)

    n = len(df)
    t_live = n - 1
    prices = df[ASSETS].values.astype(float)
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

    tr_ts = np.arange(126, t_live - horizon + 1, 5)
    tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
    if len(tr_ts) > 300:
        tr_ts = tr_ts[-300:]

    v3_idx = list(range(0, 18)) + [42, 43, 44]
    X_v3_tr = fuzzy45[tr_ts][:, v3_idx]

    p_v3 = np.zeros(len(ASSETS))
    r_rd = np.zeros(len(ASSETS))
    for j in range(len(ASSETS)):
        sc_v3 = StandardScaler()
        clf_v3 = LogisticRegression(C=0.2, max_iter=300).fit(sc_v3.fit_transform(X_v3_tr), y_win[tr_ts, j])
        p_v3[j] = float(clf_v3.predict_proba(sc_v3.transform(fuzzy45[t_live : t_live + 1, v3_idx]))[0, 1])

        Xj = np.hstack([X_macro_raw[tr_ts], X_asset[tr_ts, j]])
        sc_r = StandardScaler()
        rd = Ridge(alpha=150.0).fit(sc_r.fit_transform(Xj), y_excess[tr_ts, j])
        Xj_live = sc_r.transform(np.hstack([X_macro_raw[t_live], X_asset[t_live, j]]).reshape(1, -1))
        r_rd[j] = float(rd.predict(Xj_live)[0])

    sh_blend = 0.25 * X_asset[t_live, :, 8] + 0.45 * X_asset[t_live, :, 9] + 0.30 * X_asset[t_live, :, 10]
    meta5 = 0.40 * _z_row(p_v3) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_blend)

    picks = np.argsort(meta5)[-top_k:][::-1]
    weights = np.zeros(len(ASSETS))
    inv_v = 1.0 / vol20_mat[t_live, picks]
    weights[picks] = inv_v / inv_v.sum()

    v3_risk = float(fuzzy45[t_live, 44])
    weights_def, def_shy, def_gld = compute_defensive_overlay(
        weights, picks, sh_blend, v3_risk, p_v3, ma200_mat[t_live]
    )

    return {
        "date": str(df["date"].iloc[t_live]),
        "n_days": n,
        "vix": float(macro_f["vix_lvl"].iloc[t_live]),
        "curve_10y2y": float(macro_f["curve_10y2y"].iloc[t_live]),
        "tip_ief_rel20": float(macro_f["tip_ief_rel20"].iloc[t_live]),
        "dxy_ret20": float(macro_f["dxy_ret20"].iloc[t_live]),
        "sb_corr60": float(macro_f["stock_bond_corr60"].iloc[t_live]),
        "v3_tension": float(fuzzy45[t_live, 42]),
        "v3_risk": v3_risk,
        "meta5": meta5,
        "p_v3": p_v3,
        "r_rd": r_rd,
        "sh_blend": sh_blend,
        "weights": weights,
        "weights_defensive": weights_def,
        "def_reserve": def_shy + def_gld,
        "picks": [ASSETS[i] for i in picks],
    }


def main() -> None:
    sig = compute_live_signal()
    print(f"=== LIVE GLOBAL MULTI-ASSET MACRO RADAR ({sig['date']}, N={sig['n_days']} days) ===")
    print(
        f"  Macro Axes : VIX={sig['vix']:.2f} | Curve(10Y-2Y)={sig['curve_10y2y']:+.2f}% | "
        f"TIP/IEF20d={sig['tip_ief_rel20']:+.2f}% | DXY20d={sig['dxy_ret20']:+.2f}% | Stock-BondCorr60={sig['sb_corr60']:+.2f}"
    )
    print(
        f"  V3.0 Cube  : MacroRisk={sig['v3_risk']*100:.1f}% | IntrinsicTension={sig['v3_tension']*100:.1f}% | "
        f"DefensiveValve={sig['def_reserve']*100:.1f}% (SHY+GLD)"
    )
    print(f"  Top-3 Picks: {', '.join(sig['picks'])}\n")
    print(f"  {'Asset':<6} | {'Meta5_Z':>8} | {'P(V3>EW)':>8} | {'SharpeBl':>8} | {'Raw_W%':>7} | {'DefValve_W%':>11}")
    print("  " + "-" * 62)
    order = np.argsort(sig["weights_defensive"])[::-1]
    for idx in order:
        print(
            f"  {ASSETS[idx]:<6} | {sig['meta5'][idx]:+8.3f} | {sig['p_v3'][idx]*100:7.1f}% | "
            f"{sig['sh_blend'][idx]:+8.2f} | {sig['weights'][idx]*100:6.1f}% | {sig['weights_defensive'][idx]*100:10.1f}%"
        )


if __name__ == "__main__":
    main()
