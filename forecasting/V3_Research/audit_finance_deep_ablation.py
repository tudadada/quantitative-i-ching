"""Granular 4-Piece Component Ablation & Cost/Horizon/Sub-Period Sensitivity Audit for Financial Models.

Isolates exact incremental contribution of each mathematical component:
  C0_Raw6                : Raw 6 macro indicators
  C1_EMA_Linear12        : MultiScaleFilter6 (fast EMA + dx/dt, 12 dims) - NO Sigmoid
  C2_EMA_SymSigmoid12    : MultiScaleFilter6 + Symmetric Sigmoid + vel (12 dims) - NO Asymmetry
  C3_EMA_AsymSigmoid12   : MultiScaleFilter6 + Asymmetric OneSided Polarity Sigmoid + vel (12 dims) - NO Coupling/Tension/Core
  C4_Lean14_PlusTension  : C3 + V3 internal_tension + V3 system_risk (14 dims) - NO mu_core / NO quad_weights
  C5_V3_21d              : Current V3 subset (21 dims: mu + delta + mu_core + tension/pol/risk)
  C6_V3_Full45           : Full V3 45-dim vector (incl. 24 quad_weights)

Also runs Sensitivity Matrix for Lean Champion (C3/Meta5_Lean12) vs V3_21d across:
  - Transaction costs: 5 bps, 10 bps, 20 bps
  - Rebalance horizons: 10d, 20d, 40d
  - Sub-periods: First Half vs Second Half
"""

import importlib.util
import os
import sys
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

SUITE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SUITE_DIR, "aiops_copilot_v3"))

from core.engine_v3 import (  # noqa: E402
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    MultiScaleFilter6,
    PolarityMode,
)


def _import_from(folder: str, mod_name: str):
    for k in ("features", "tournament", "core_bridge"):
        sys.modules.pop(k, None)
    pkg_dir = os.path.join(SUITE_DIR, folder)
    if pkg_dir not in sys.path:
        sys.path.insert(0, pkg_dir)
    spec = importlib.util.spec_from_file_location(mod_name, os.path.join(pkg_dir, f"{mod_name}.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


class _ConstProb:
    def __init__(self, p: float):
        self.p = float(p)

    def predict_proba(self, X):
        out = np.empty((len(X), 2), dtype=float)
        out[:, 1] = self.p
        out[:, 0] = 1.0 - self.p
        return out
def _z_row(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / max(float(v.std()), 1e-6)


class _DummyScaler:
    def fit_transform(self, X):
        return X

    def transform(self, X):
        return X


def perf_stats(daily_rets: np.ndarray) -> Dict[str, float]:
    n = len(daily_rets)
    if n == 0:
        return {"tot": 0.0, "cagr": 0.0, "sharpe": 0.0, "mdd": 0.0}
    eq = np.cumprod(1.0 + daily_rets)
    tot = float((eq[-1] - 1.0) * 100.0)
    cagr = float((eq[-1] ** (252.0 / max(n, 1)) - 1.0) * 100.0)
    vol = float(np.std(daily_rets) * np.sqrt(252.0))
    sharpe = float((np.mean(daily_rets) * 252.0) / max(vol, 1e-9))
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    return {"tot": tot, "cagr": cagr, "sharpe": sharpe, "mdd": mdd}


def extract_components(
    macro_df: pd.DataFrame,
    cube_cols: List[str],
    pols: List[PolarityMode],
    warmup: int,
    refit: int,
) -> Dict[str, np.ndarray]:
    X = macro_df[cube_cols].values.astype(float)
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]
    n = len(X)

    flt = MultiScaleFilter6(0.30, 0.03)
    c0_raw = np.zeros((n, 6), dtype=float)
    c1_ema = np.zeros((n, 12), dtype=float)
    c2_sym = np.zeros((n, 12), dtype=float)
    c3_asym = np.zeros((n, 12), dtype=float)
    fuzzy45 = np.zeros((n, 45), dtype=float)

    eng = None
    sym_bounds, asym_bounds = None, None

    for t in range(n):
        ms = flt.step(X[t], 1.0)
        xf, dxf = ms["x_fast"], ms["dx_dt"]
        c0_raw[t] = X[t]
        c1_ema[t] = np.concatenate([xf, dxf])
        if t < warmup:
            continue
        if eng is None or (t - warmup) % refit == 0:
            Xw, dXw = X[t - warmup : t], dX[t - warmup : t]
            m = Xw.mean(axis=0)
            s = np.maximum(Xw.std(axis=0), 1e-6)
            mr = np.maximum(np.quantile(np.abs(dXw), 0.98, axis=0) * 2.0, 1e-6)
            axes = []
            sym_b = []
            for i, (nm, pol) in enumerate(zip(cube_cols, pols)):
                lo_s, hi_s = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
                sym_b.append((float(lo_s), float(hi_s), 6.0, float(mr[i])))
                if pol == PolarityMode.Symmetric:
                    lo, hi = lo_s, hi_s
                elif pol == PolarityMode.OneSidedHigh:
                    lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
                else:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
                axes.append(AxisBounds(nm, float(lo), float(hi), float(mr[i]), polarity=pol))
            sym_bounds = sym_b
            asym_bounds = [(a.min_val, a.max_val, a.steepness, a.max_rate) for a in axes]
            eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
            eng.auto_tune_from_history(Xw, dXw, epochs=5)

        mu_s, vel_s = np.zeros(6), np.zeros(6)
        mu_a, vel_a = np.zeros(6), np.zeros(6)
        for i in range(6):
            lo, hi, stp, mr_i = sym_bounds[i]
            mu_s[i] = 1.0 / (1.0 + np.exp(-np.clip(stp * ((xf[i] - lo) / max(hi - lo, 1e-9) - 0.5), -30.0, 30.0)))
            vel_s[i] = float(np.clip(dxf[i] / max(mr_i, 1e-9), -1.0, 1.0))

            loa, hia, stpa, mra = asym_bounds[i]
            mu_a[i] = 1.0 / (1.0 + np.exp(-np.clip(stpa * ((xf[i] - loa) / max(hia - loa, 1e-9) - 0.5), -30.0, 30.0)))
            vel_a[i] = float(np.clip(dxf[i] / max(mra, 1e-9), -1.0, 1.0))

        c2_sym[t] = np.concatenate([mu_s, vel_s])
        c3_asym[t] = np.concatenate([mu_a, vel_a])
        fuzzy45[t] = eng.infer(xf, dxf, top_k=1).to_feature_vector()

    return {
        "C0_Raw6": c0_raw,
        "C1_EMA_Linear12": c1_ema,
        "C2_EMA_SymSigmoid12": c2_sym,
        "C3_EMA_AsymSigmoid12": c3_asym,
        "C4_Lean14_PlusTension": np.hstack([c3_asym, fuzzy45[:, [42, 44]]]),
        "C5_V3_21d": fuzzy45[:, list(range(0, 18)) + [42, 43, 44]],
        "C6_V3_Full45": fuzzy45,
    }


def eval_domain_components(
    title: str,
    df: pd.DataFrame,
    macro_f: pd.DataFrame,
    asset_feats: Dict[str, pd.DataFrame],
    assets: List[str],
    bench_col: str,
    cube_cols: List[str],
    pols: List[PolarityMode],
    extra_cols: List[str],
    asset_ml_cols: List[str],
    warmup: int,
    start_t: int,
    invvol_c3: bool = False,
) -> None:
    print(f"\n=======================================================================================")
    print(f"COMPONENT ABLATION & SENSITIVITY: {title}")
    print(f"=======================================================================================")
    comps = extract_components(macro_f, cube_cols, pols, warmup=warmup, refit=warmup)

    n = len(df)
    prices = df[assets].values.astype(float)
    daily_rets = np.zeros_like(prices)
    daily_rets[1:] = prices[1:] / prices[:-1] - 1.0
    bench_rets = df[bench_col].pct_change().fillna(0.0).values.astype(float)
    X_mac = macro_f[cube_cols + extra_cols].values.astype(float)
    X_ast = np.stack([asset_feats[s][asset_ml_cols].values.astype(float) for s in assets], axis=1)
    vol20_mat = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in assets], axis=1)

    def run_pass(horizon: int, cost_bps: float, split_report: bool = False):
        fwd_h = np.full((n, len(assets)), np.nan)
        for t in range(n - horizon):
            fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
        ew_h = np.full((n, 1), np.nan)
        ew_h[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
        y_exc = fwd_h - ew_h
        y_win = (y_exc > 0.0).astype(int)
        rebal_ts = list(range(start_t, n - horizon, horizon))

        keys = list(comps.keys())
        all_names = keys + ["Meta5_Lean12(C3)", "Meta5_V3_21d(C5)"]
        segs = {k: [] for k in all_names}
        prev_w = {k: np.zeros(len(assets)) for k in all_names}
        probs = {k: np.full((len(rebal_ts), len(assets)), 0.5) for k in keys}
        clfs, rd_m, last_fit = {}, [], -999

        for r_idx, t in enumerate(rebal_ts):
            if r_idx == 0 or (r_idx - last_fit) >= max(4, 240 // horizon):
                last_fit = r_idx
                tr_ts = np.arange(warmup, t - horizon + 1, 5)
                tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
                if len(tr_ts) > 300:
                    tr_ts = tr_ts[-300:]
                clfs = {k: [] for k in keys}
                scaled_tr = {}
                scalers_k = {}
                for k in keys:
                    sck = StandardScaler()
                    scaled_tr[k] = sck.fit_transform(comps[k][tr_ts])
                    scalers_k[k] = sck
                rd_m = []
                for j in range(len(assets)):
                    yj = y_win[tr_ts, j]
                    has_two = len(np.unique(yj)) >= 2
                    for k in keys:
                        if has_two:
                            clf = LogisticRegression(C=0.2, max_iter=300).fit(scaled_tr[k], yj)
                        else:
                            clf = _ConstProb(float(yj.mean()))
                        clfs[k].append((scalers_k[k], clf))
                    Xj = np.hstack([X_mac[tr_ts], X_ast[tr_ts, j]])
                    scr = StandardScaler()
                    rd = Ridge(alpha=150.0).fit(scr.fit_transform(Xj), y_exc[tr_ts, j])
                    rd_m.append((scr, rd))

            sc_map = {}
            for k in keys:
                sck = clfs[k][0][0]
                xt_s = sck.transform(comps[k][t : t + 1])
                pv = np.array([float(clfs[k][j][1].predict_proba(xt_s)[0, 1]) for j in range(len(assets))])
                probs[k][r_idx] = pv
                sc_map[k] = pv

            r_rd = np.zeros(len(assets))
            for j in range(len(assets)):
                scr, rd = rd_m[j]
                r_rd[j] = float(rd.predict(scr.transform(np.hstack([X_mac[t], X_ast[t, j]]).reshape(1, -1)))[0])
            sh = 0.25 * X_ast[t, :, 8] + 0.45 * X_ast[t, :, 9] + 0.30 * X_ast[t, :, 10]
            sc_map["Meta5_Lean12(C3)"] = 0.40 * _z_row(sc_map["C3_EMA_AsymSigmoid12"]) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh)
            sc_map["Meta5_V3_21d(C5)"] = 0.40 * _z_row(sc_map["C5_V3_21d"]) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh)

            for nm in all_names:
                picks = np.argsort(sc_map[nm])[-3:]
                w = np.zeros(len(assets))
                if nm.startswith("Meta5") or (invvol_c3 and nm in ("C3_EMA_AsymSigmoid12", "C5_V3_21d")):
                    iv = 1.0 / vol20_mat[t, picks]
                    w[picks] = iv / iv.sum()
                else:
                    w[picks] = 1.0 / 3.0
                turn = float(np.abs(w - prev_w[nm]).sum())
                seg = (daily_rets[t + 1 : t + horizon + 1] @ w).copy()
                seg[0] -= turn * (cost_bps / 10000.0)
                segs[nm].append(seg)
                prev_w[nm] = w

        y_ev = y_win[rebal_ts]
        b_segs = [bench_rets[t + 1 : t + horizon + 1] for t in rebal_ts]
        if split_report:
            print(f"--- 1. Component-Wise Ablation (horizon={horizon}d, cost={cost_bps:.0f}bps, N={len(rebal_ts)}) ---")
            print(f"  {'Model':<24} | {'Full CAGR':>9} | {'Full Sh':>7} | {'MaxDD':>7} | {'AUC':>6} || {'Half1 Sh':>8} | {'Half2 Sh':>8}")
            print("  " + "-" * 86)
            mid = len(rebal_ts) // 2
            st_b = perf_stats(np.concatenate(b_segs))
            b_h1 = perf_stats(np.concatenate(b_segs[:mid]))
            b_h2 = perf_stats(np.concatenate(b_segs[mid:]))
            print(f"  {('Benchmark ('+bench_col+')'):<24} | {st_b['cagr']:8.2f}% | {st_b['sharpe']:7.2f} | {st_b['mdd']:+6.1f}% | {'--':>6} || {b_h1['sharpe']:8.2f} | {b_h2['sharpe']:8.2f}")
            for nm in all_names:
                st = perf_stats(np.concatenate(segs[nm]))
                s1 = perf_stats(np.concatenate(segs[nm][:mid]))
                s2 = perf_stats(np.concatenate(segs[nm][mid:]))
                auc_s = f"{roc_auc_score(y_ev.ravel(), probs[nm].ravel()):.4f}" if nm in probs else "  --  "
                print(f"  {nm:<24} | {st['cagr']:8.2f}% | {st['sharpe']:7.2f} | {st['mdd']:+6.1f}% | {auc_s:>6} || {s1['sharpe']:8.2f} | {s2['sharpe']:8.2f}")
        return {nm: perf_stats(np.concatenate(segs[nm])) for nm in all_names}, perf_stats(np.concatenate(b_segs))

    # Primary ablation at standard horizon=20, cost=10bps
    run_pass(horizon=20, cost_bps=10.0, split_report=True)

    # Cost & Horizon Sensitivity Grid
    print("\n--- 2. Sensitivity Matrix: Cost (5 / 10 / 20 bps) x Horizon (10d / 20d / 40d) ---")
    print(f"  {'Setting':<16} | {'Bench CAGR/Sh':>14} | {'Lean12 Meta5':>14} | {'V3_21d Meta5':>14}")
    print("  " + "-" * 66)
    for h_val, c_val in [(20, 5.0), (20, 10.0), (20, 20.0), (10, 10.0), (40, 10.0)]:
        res_m, res_b = run_pass(horizon=h_val, cost_bps=c_val, split_report=False)
        l12 = res_m["Meta5_Lean12(C3)"]
        v21 = res_m["Meta5_V3_21d(C5)"]
        print(
            f"  h={h_val:2d}d, c={c_val:2.0f}bps   | {res_b['cagr']:5.2f}% / {res_b['sharpe']:.2f}  | "
            f"{l12['cagr']:5.2f}% / {l12['sharpe']:.2f}  | {v21['cagr']:5.2f}% / {v21['sharpe']:.2f}"
        )


def main() -> None:
    xlf = _import_from("xlf_stock_selector_v3", "run_xlf_selector")
    df_x, mac_x, stk_x = xlf.load_xlf_dataset()
    xlf_cube = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
    xlf_pols = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]
    eval_domain_components(
        "1. XLF STOCK SELECTOR", df_x, mac_x, stk_x, xlf.XLF_TOP10, "XLF", xlf_cube, xlf_pols,
        ["spy_ret20", "spy_ret60", "xlf_spy_rel20"], xlf.STOCK_ML_COLS, warmup=252, start_t=504, invvol_c3=True,
    )

    sr_feat = _import_from("sector_rotation_v3", "features")
    sr_tour = _import_from("sector_rotation_v3", "tournament")
    df_s, mac_s, ast_s = sr_feat.load_sector_dataset()
    eval_domain_components(
        "2. US SECTOR ROTATION", df_s, mac_s, ast_s, sr_feat.ASSETS, "SPY", sr_tour.MACRO_CUBE_COLS, sr_tour.MACRO_POLS,
        ["spy_ret20", "spy_ret60", "gld_tlt_rel20"], sr_tour.ASSET_ML_COLS, warmup=252, start_t=504, invvol_c3=False,
    )

    gl_feat = _import_from("global_macro_rotation_v3", "features")
    gl_tour = _import_from("global_macro_rotation_v3", "tournament")
    df_g, mac_g, ast_g = gl_feat.load_global_dataset()
    eval_domain_components(
        "3. GLOBAL MULTI-ASSET MACRO ROTATION", df_g, mac_g, ast_g, gl_feat.ASSETS, "SPY", gl_tour.MACRO_CUBE_COLS, gl_tour.MACRO_POLS,
        ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20"],
        gl_tour.ASSET_ML_COLS, warmup=126, start_t=252, invvol_c3=False,
    )


if __name__ == "__main__":
    main()
