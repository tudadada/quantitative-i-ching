"""Rigorous Financial V3.0 Audit:
1. Structural Ablation: RawMacro(6d) vs Plain EMA+Sigmoid(12d, NO I-Ching/Coupling/Tension)
   vs V3_MuDelta(12d) vs V3_21d(Current) vs V3_Full45d(w/ 24 QuadWeights).
2. Paired Block-Bootstrap (1,000 reps, 12-period ~1y blocks): CI95 & p-values for ΔCAGR, ΔSharpe, ΔAUC.
3. No-CPI / Pure Market-Only Check: verifies whether revised FRED CPI drives results or zero-revision market data suffices.
Covers all 3 winning financial suites: XLF Selector, US Sector Rotation, and Global Multi-Asset Rotation.
"""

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


def _z_row(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / max(float(v.std()), 1e-6)


def perf_stats(daily_rets: np.ndarray) -> Dict[str, float]:
    n = len(daily_rets)
    eq = np.cumprod(1.0 + daily_rets)
    tot = float((eq[-1] - 1.0) * 100.0)
    cagr = float((eq[-1] ** (252.0 / max(n, 1)) - 1.0) * 100.0)
    vol = float(np.std(daily_rets) * np.sqrt(252.0))
    sharpe = float((np.mean(daily_rets) * 252.0) / max(vol, 1e-9))
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    return {"tot": tot, "cagr": cagr, "sharpe": sharpe, "mdd": mdd}


def extract_features_ablation(
    macro_df: pd.DataFrame,
    cube_cols: List[str],
    pols: List[PolarityMode],
    warmup: int,
    refit: int,
) -> Dict[str, np.ndarray]:
    """Extract aligned causal feature blocks: Raw6, Plain EMA+Sigmoid12, V3_MuDelta12, V3_21d, V3_Full45."""
    X = macro_df[cube_cols].values.astype(float)
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]
    n = len(X)

    flt = MultiScaleFilter6(0.30, 0.03)
    raw6 = np.zeros((n, 6), dtype=float)
    plain12 = np.zeros((n, 12), dtype=float)
    fuzzy45 = np.zeros((n, 45), dtype=float)

    eng = None
    bounds_plain = None

    for t in range(n):
        ms = flt.step(X[t], 1.0)
        xf, dxf = ms["x_fast"], ms["dx_dt"]
        raw6[t] = X[t]
        if t < warmup:
            continue
        if eng is None or (t - warmup) % refit == 0:
            Xw, dXw = X[t - warmup : t], dX[t - warmup : t]
            m = Xw.mean(axis=0)
            s = np.maximum(Xw.std(axis=0), 1e-6)
            mr = np.maximum(np.quantile(np.abs(dXw), 0.98, axis=0) * 2.0, 1e-6)
            axes = []
            for i, (nm, pol) in enumerate(zip(cube_cols, pols)):
                if pol == PolarityMode.Symmetric:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
                elif pol == PolarityMode.OneSidedHigh:
                    lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
                else:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
                axes.append(AxisBounds(nm, float(lo), float(hi), float(mr[i]), polarity=pol))
            bounds_plain = [(a.min_val, a.max_val, a.steepness, a.max_rate) for a in axes]
            eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
            eng.auto_tune_from_history(Xw, dXw, epochs=5)

        # Plain EMA + Logistic Sigmoid 12d (ZERO AutoTune, ZERO Coupling, ZERO Quad/Core/Tension)
        mu_p = np.zeros(6, dtype=float)
        vel_p = np.zeros(6, dtype=float)
        for i in range(6):
            lo, hi, stp, mr_i = bounds_plain[i]
            zf = (xf[i] - lo) / max(hi - lo, 1e-9) - 0.5
            mu_p[i] = 1.0 / (1.0 + np.exp(-np.clip(stp * zf, -30.0, 30.0)))
            vel_p[i] = float(np.clip(dxf[i] / max(mr_i, 1e-9), -1.0, 1.0))
        plain12[t] = np.concatenate([mu_p, vel_p])

        res = eng.infer(xf, dxf, top_k=1)
        fuzzy45[t] = res.to_feature_vector()

    return {
        "Raw6": raw6,
        "Plain_EMA_Sig12": plain12,
        "V3_MuDelta12": fuzzy45[:, :12],
        "V3_21d": fuzzy45[:, list(range(0, 18)) + [42, 43, 44]],
        "V3_Full45": fuzzy45,
    }


def paired_block_boot_periods(
    seg_a: List[np.ndarray],
    seg_b: List[np.ndarray],
    p_a: np.ndarray,
    p_b: np.ndarray,
    y_mat: np.ndarray,
    block_periods: int = 12,
    n_boot: int = 1000,
    seed: int = 42,
) -> Dict:
    """Paired Block-Bootstrap over non-overlapping 20-day rebalance periods (~12 periods = 1 year)."""
    r_a = np.concatenate(seg_a)
    r_b = np.concatenate(seg_b)
    sa, sb = perf_stats(r_a), perf_stats(r_b)
    dcagr = sa["cagr"] - sb["cagr"]
    dsh = sa["sharpe"] - sb["sharpe"]
    ok_auc = (len(np.unique(p_a)) > 2) and (len(np.unique(p_b)) > 2)
    y_f = y_mat.ravel()
    dauc = float(roc_auc_score(y_f, p_a.ravel()) - roc_auc_score(y_f, p_b.ravel())) if ok_auc else np.nan

    rng = np.random.default_rng(seed)
    m = len(seg_a)
    n_blk = int(np.ceil(m / block_periods))
    b_dcagr, b_dsh, b_dauc = [], [], []
    for _ in range(n_boot):
        starts = rng.integers(0, max(1, m - block_periods + 1), size=n_blk)
        idx = np.concatenate([np.arange(st, st + block_periods) for st in starts])[:m]
        ra_boot = np.concatenate([seg_a[i] for i in idx])
        rb_boot = np.concatenate([seg_b[i] for i in idx])
        xa, xb = perf_stats(ra_boot), perf_stats(rb_boot)
        b_dcagr.append(xa["cagr"] - xb["cagr"])
        b_dsh.append(xa["sharpe"] - xb["sharpe"])
        if ok_auc:
            yb = y_mat[idx].ravel()
            if 0 < yb.sum() < len(yb):
                b_dauc.append(float(roc_auc_score(yb, p_a[idx].ravel()) - roc_auc_score(yb, p_b[idx].ravel())))

    res = {
        "dcagr": dcagr,
        "dcagr_ci": (float(np.quantile(b_dcagr, 0.025)), float(np.quantile(b_dcagr, 0.975))),
        "p_cagr": float(np.mean(np.array(b_dcagr) <= 0.0)),
        "dsharpe": dsh,
        "dsharpe_ci": (float(np.quantile(b_dsh, 0.025)), float(np.quantile(b_dsh, 0.975))),
        "p_sharpe": float(np.mean(np.array(b_dsh) <= 0.0)),
    }
    if b_dauc:
        res["dauc"] = dauc
        res["dauc_ci"] = (float(np.quantile(b_dauc, 0.025)), float(np.quantile(b_dauc, 0.975)))
        res["p_auc"] = float(np.mean(np.array(b_dauc) <= 0.0))
    return res


def run_suite_audit(
    title: str,
    df: pd.DataFrame,
    macro_f: pd.DataFrame,
    asset_feats: Dict[str, pd.DataFrame],
    assets: List[str],
    bench_col: str,
    cube_cols: List[str],
    pols: List[PolarityMode],
    extra_cols_full: List[str],
    extra_cols_mkt: List[str],
    asset_ml_cols: List[str],
    warmup: int,
    start_t: int,
    meta_mode: str = "meta5",
    horizon: int = 20,
    top_k: int = 3,
    cost_bps: float = 10.0,
) -> None:
    print(f"\n==========================================================================================")
    print(f"AUDIT SUITE: {title}")
    print(f"==========================================================================================")
    blocks = extract_features_ablation(macro_f, cube_cols, pols, warmup=warmup, refit=warmup)

    n = len(df)
    prices = df[assets].values.astype(float)
    daily_rets = np.zeros_like(prices)
    daily_rets[1:] = prices[1:] / prices[:-1] - 1.0
    bench_rets = df[bench_col].pct_change().fillna(0.0).values.astype(float)

    fwd_h = np.full((n, len(assets)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd_h = np.full((n, 1), np.nan)
    ew_fwd_h[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_excess = fwd_h - ew_fwd_h
    y_win = (y_excess > 0.0).astype(int)

    X_mac_full = macro_f[cube_cols + extra_cols_full].values.astype(float)
    X_mac_mkt = macro_f[cube_cols + extra_cols_mkt].values.astype(float)
    X_ast = np.stack([asset_feats[s][asset_ml_cols].values.astype(float) for s in assets], axis=1)
    vol20_mat = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in assets], axis=1)

    rebal_ts = list(range(start_t, n - horizon, horizon))
    variants = [
        "Raw6_Clf",
        "Plain_EMA_Sig12_Clf",
        "V3_MuDelta12_Clf",
        "V3_21d_Clf",
        "V3_Full45_Clf",
        "SharpeMom_Only",
        "Meta5_NoV3",
        "Meta5_PlainEMA",
        "Meta5_V3_21d_FullMacro",
        "Meta5_V3_21d_MktOnly_NoCPI",
    ]
    probs_all = {v: np.full((len(rebal_ts), len(assets)), 0.5) for v in variants}
    segs_all: Dict[str, List[np.ndarray]] = {v: [] for v in variants}
    prev_w = {v: np.zeros(len(assets)) for v in variants}

    clf_keys = ["Raw6", "Plain_EMA_Sig12", "V3_MuDelta12", "V3_21d", "V3_Full45"]
    clfs: Dict[str, List] = {}
    rd_full, rd_mkt = [], []
    last_fit = -999

    for r_idx, t in enumerate(rebal_ts):
        if r_idx == 0 or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            tr_ts = np.arange(warmup, t - horizon + 1, 5)
            tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
            if len(tr_ts) > 300:
                tr_ts = tr_ts[-300:]

            clfs = {k: [] for k in clf_keys}
            rd_full, rd_mkt = [], []
            for j in range(len(assets)):
                for k in clf_keys:
                    sc = StandardScaler()
                    m_clf = LogisticRegression(C=0.2, max_iter=300).fit(sc.fit_transform(blocks[k][tr_ts]), y_win[tr_ts, j])
                    clfs[k].append((sc, m_clf))

                Xjf = np.hstack([X_mac_full[tr_ts], X_ast[tr_ts, j]])
                scf = StandardScaler()
                rdf = Ridge(alpha=150.0).fit(scf.fit_transform(Xjf), y_excess[tr_ts, j])
                rd_full.append((scf, rdf))

                Xjm = np.hstack([X_mac_mkt[tr_ts], X_ast[tr_ts, j]])
                scm = StandardScaler()
                rdm = Ridge(alpha=150.0).fit(scm.fit_transform(Xjm), y_excess[tr_ts, j])
                rd_mkt.append((scm, rdm))

        # Predict at rebalance t
        p_map = {}
        for k in clf_keys:
            pv = np.zeros(len(assets))
            for j in range(len(assets)):
                sc, m_clf = clfs[k][j]
                pv[j] = float(m_clf.predict_proba(sc.transform(blocks[k][t : t + 1]))[0, 1])
            p_map[k] = pv

        r_f = np.zeros(len(assets))
        r_m = np.zeros(len(assets))
        for j in range(len(assets)):
            scf, rdf = rd_full[j]
            r_f[j] = float(rdf.predict(scf.transform(np.hstack([X_mac_full[t], X_ast[t, j]]).reshape(1, -1)))[0])
            scm, rdm = rd_mkt[j]
            r_m[j] = float(rdm.predict(scm.transform(np.hstack([X_mac_mkt[t], X_ast[t, j]]).reshape(1, -1)))[0])

        sh = 0.25 * X_ast[t, :, 8] + 0.45 * X_ast[t, :, 9] + 0.30 * X_ast[t, :, 10]

        sc_map = {
            "Raw6_Clf": p_map["Raw6"],
            "Plain_EMA_Sig12_Clf": p_map["Plain_EMA_Sig12"],
            "V3_MuDelta12_Clf": p_map["V3_MuDelta12"],
            "V3_21d_Clf": p_map["V3_21d"],
            "V3_Full45_Clf": p_map["V3_Full45"],
            "SharpeMom_Only": sh,
            "Meta5_NoV3": 0.58 * _z_row(r_f) + 0.42 * _z_row(sh),
            "Meta5_PlainEMA": 0.40 * _z_row(p_map["Plain_EMA_Sig12"]) + 0.35 * _z_row(r_f) + 0.25 * _z_row(sh),
            "Meta5_V3_21d_FullMacro": 0.40 * _z_row(p_map["V3_21d"]) + 0.35 * _z_row(r_f) + 0.25 * _z_row(sh),
            "Meta5_V3_21d_MktOnly_NoCPI": 0.40 * _z_row(p_map["V3_21d"]) + 0.35 * _z_row(r_m) + 0.25 * _z_row(sh),
        }

        probs_all["Raw6_Clf"][r_idx] = p_map["Raw6"]
        probs_all["Plain_EMA_Sig12_Clf"][r_idx] = p_map["Plain_EMA_Sig12"]
        probs_all["V3_MuDelta12_Clf"][r_idx] = p_map["V3_MuDelta12"]
        probs_all["V3_21d_Clf"][r_idx] = p_map["V3_21d"]
        probs_all["V3_Full45_Clf"][r_idx] = p_map["V3_Full45"]
        probs_all["Meta5_V3_21d_FullMacro"][r_idx] = 0.5 * p_map["V3_21d"] + 0.5 * (1.0 / (1.0 + np.exp(-_z_row(r_f))))
        probs_all["Meta5_V3_21d_MktOnly_NoCPI"][r_idx] = 0.5 * p_map["V3_21d"] + 0.5 * (1.0 / (1.0 + np.exp(-_z_row(r_m))))
        probs_all["Meta5_PlainEMA"][r_idx] = 0.5 * p_map["Plain_EMA_Sig12"] + 0.5 * (1.0 / (1.0 + np.exp(-_z_row(r_f))))

        for v in variants:
            picks = np.argsort(sc_map[v])[-top_k:]
            w = np.zeros(len(assets))
            if v.startswith("Meta5") or (meta_mode == "xlf_invvol" and v == "V3_21d_Clf"):
                iv = 1.0 / vol20_mat[t, picks]
                w[picks] = iv / iv.sum()
            else:
                w[picks] = 1.0 / top_k
            turn = float(np.abs(w - prev_w[v]).sum())
            seg = (daily_rets[t + 1 : t + horizon + 1] @ w).copy()
            seg[0] -= turn * (cost_bps / 10000.0)
            segs_all[v].append(seg)
            prev_w[v] = w

    # Benchmarks per-period segments
    bench_segs = [bench_rets[t + 1 : t + horizon + 1] for t in rebal_ts]
    ew_segs = [daily_rets[t + 1 : t + horizon + 1].mean(axis=1) for t in rebal_ts]
    y_eval = y_win[rebal_ts]

    print(f"Window: {df['date'].iloc[rebal_ts[0]]} -> {df['date'].iloc[rebal_ts[-1] + horizon]} | N={len(rebal_ts)} x {horizon}d periods | cost={cost_bps:.0f}bps\n")
    print(f"{'Variant':<28} | {'Total%':>8} | {'CAGR%':>6} | {'Sharpe':>6} | {'MaxDD%':>7} | {'AUC':>6}")
    print("-" * 74)
    for bname, bsegs in [(f"Benchmark ({bench_col})", bench_segs), ("Equal-Weight Basket", ew_segs)]:
        st = perf_stats(np.concatenate(bsegs))
        print(f"{bname:<28} | {st['tot']:+7.1f}% | {st['cagr']:5.2f}% | {st['sharpe']:6.2f} | {st['mdd']:+6.1f}% | {'--':>6}")
    for v in variants:
        st = perf_stats(np.concatenate(segs_all[v]))
        pv = probs_all[v].ravel()
        auc_s = f"{roc_auc_score(y_eval.ravel(), pv):.4f}" if len(np.unique(pv)) > 2 else "  --  "
        print(f"{v:<28} | {st['tot']:+7.1f}% | {st['cagr']:5.2f}% | {st['sharpe']:6.2f} | {st['mdd']:+6.1f}% | {auc_s:>6}")

    print("\n--- Paired Block-Bootstrap Comparisons (1,000 reps x 12-period ~1y blocks) ---")
    pairs = [
        ("V3_21d_Clf vs Plain_EMA_Sig12_Clf", "V3_21d_Clf", "Plain_EMA_Sig12_Clf"),
        ("V3_21d_Clf vs Raw6_Clf", "V3_21d_Clf", "Raw6_Clf"),
        ("V3_21d_Clf vs V3_Full45_Clf", "V3_21d_Clf", "V3_Full45_Clf"),
        ("V3_21d_Clf vs Benchmark", "V3_21d_Clf", None),
        ("Meta5_V3_21d vs Meta5_NoV3", "Meta5_V3_21d_FullMacro", "Meta5_NoV3"),
        ("Meta5_V3_21d vs Meta5_PlainEMA", "Meta5_V3_21d_FullMacro", "Meta5_PlainEMA"),
        ("Meta5_V3_21d vs Benchmark", "Meta5_V3_21d_FullMacro", None),
        ("Meta5_NoCPI vs Meta5_FullMacro", "Meta5_V3_21d_MktOnly_NoCPI", "Meta5_V3_21d_FullMacro"),
    ]
    for pname, va, vb in pairs:
        sa_segs = segs_all[va]
        sb_segs = bench_segs if vb is None else segs_all[vb]
        pa = probs_all[va]
        pb = np.full_like(pa, 0.5) if vb is None else probs_all[vb]
        res = paired_block_boot_periods(sa_segs, sb_segs, pa, pb, y_eval)
        auc_txt = ""
        if "dauc" in res:
            auc_txt = f" | ΔAUC={res['dauc']:+.4f} [{res['dauc_ci'][0]:+.4f}..{res['dauc_ci'][1]:+.4f}] p={res['p_auc']:.3f}"
        print(
            f"  {pname:<34}: ΔCAGR={res['dcagr']:+5.2f}% [{res['dcagr_ci'][0]:+5.2f}..{res['dcagr_ci'][1]:+5.2f}] p={res['p_cagr']:.3f} | "
            f"ΔSh={res['dsharpe']:+.2f} [{res['dsharpe_ci'][0]:+.2f}..{res['dsharpe_ci'][1]:+.2f}] p={res['p_sharpe']:.3f}{auc_txt}"
        )


def _import_from(folder: str, mod_name: str):
    import importlib.util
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


def main() -> None:
    # 1) XLF Stock Selector
    xlf_mod = _import_from("xlf_stock_selector_v3", "run_xlf_selector")
    df_x, mac_x, stk_x = xlf_mod.load_xlf_dataset()
    xlf_cube = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
    xlf_pols = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]
    run_suite_audit(
        "1. INTRA-XLF STOCK SELECTOR (Top-3 of 10 US Financials)",
        df_x, mac_x, stk_x, xlf_mod.XLF_TOP10, "XLF", xlf_cube, xlf_pols,
        ["spy_ret20", "spy_ret60", "xlf_spy_rel20", "cpi_yoy_lag1", "baa_lag1"],
        ["spy_ret20", "spy_ret60", "xlf_spy_rel20"],
        xlf_mod.STOCK_ML_COLS, warmup=252, start_t=504, meta_mode="xlf_invvol",
    )

    # 2) US Sector Rotation
    sr_feat = _import_from("sector_rotation_v3", "features")
    sr_tour = _import_from("sector_rotation_v3", "tournament")
    df_s, mac_s, ast_s = sr_feat.load_sector_dataset()
    run_suite_audit(
        "2. US SECTOR ROTATION (Top-3 of 7 US ETFs)",
        df_s, mac_s, ast_s, sr_feat.ASSETS, "SPY", sr_tour.MACRO_CUBE_COLS, sr_tour.MACRO_POLS,
        ["spy_ret20", "spy_ret60", "gld_tlt_rel20", "cpi_yoy_lag1", "baa_lag1"],
        ["spy_ret20", "spy_ret60", "gld_tlt_rel20"],
        sr_tour.ASSET_ML_COLS, warmup=252, start_t=504, meta_mode="meta5",
    )

    # 3) Global Multi-Asset Macro Rotation
    gl_feat = _import_from("global_macro_rotation_v3", "features")
    gl_tour = _import_from("global_macro_rotation_v3", "tournament")
    df_g, mac_g, ast_g = gl_feat.load_global_dataset()
    run_suite_audit(
        "3. GLOBAL MULTI-ASSET MACRO ROTATION (Top-3 of 9 Global ETFs)",
        df_g, mac_g, ast_g, gl_feat.ASSETS, "SPY", gl_tour.MACRO_CUBE_COLS, gl_tour.MACRO_POLS,
        ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20", "cpi_yoy_lag1", "baa_lag1"],
        ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20"],
        gl_tour.ASSET_ML_COLS, warmup=126, start_t=252, meta_mode="meta5",
    )


if __name__ == "__main__":
    main()
