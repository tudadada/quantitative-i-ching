"""Q1-Grade Research Validation Suite:
1. US Sector Rotation (20y): All 20 rebalance-date offsets + HMM & Risk Parity baselines + DeLong AUC & Block-Bootstrap Sharpe p-values + Differentiable V4.5
2. SKAB Industrial (34 runs): Differentiable V4.5 (Directed Lag Coupling + Constrained Adam) vs V4.0 vs V3.0 vs HistGB
"""

import os
import sys
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.mixture import GaussianMixture
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

RESEARCH_ROOT = os.path.join(os.path.dirname(ROOT_DIR), "Fuzzy_IChing_V3_Research")

from benchmarks.ab_finance_v4 import (
    ASSET_COLS,
    V3_IDX_21,
    V4_DENSE_16,
    _build_asset_feats,
    _extract_v3_and_v4_macro,
    _load_fred,
    _perf,
    _z_row,
)
from benchmarks.skab_benchmark import SKAB_ORDER, _best_f1, build_skab_profile
from benchmarks.skab_fetch import DATA_DIR as SKAB_DATA_DIR, GROUPS as SKAB_GROUPS, fetch_all_skab
from core import (
    AxisConfigV4,
    CalibrationMode,
    HierarchicalDiffNetworkV45,
    MultiScaleFilterV4,
    PolarityMode,
    build_network_from_profile,
    extract_noncollinear_features,
)


def delong_auc_p_vs_random(y_true: np.ndarray, y_score: np.ndarray) -> Tuple[float, float, float]:
    """Exact non-parametric DeLong / Mann-Whitney variance for AUC vs 0.5 null."""
    y = np.asarray(y_true, dtype=int)
    s = np.asarray(y_score, dtype=float)
    pos = s[y == 1]
    neg = s[y == 0]
    m, n = len(pos), len(neg)
    # Structural components V10 and V01
    diff = pos[:, None] - neg[None, :]
    psi = np.where(diff > 0, 1.0, np.where(diff == 0, 0.5, 0.0))
    auc = float(psi.mean())
    v10 = psi.mean(axis=1)
    v01 = psi.mean(axis=0)
    var = float(np.var(v10, ddof=1) / m + np.var(v01, ddof=1) / n)
    se = max(np.sqrt(var), 1e-9)
    z = (auc - 0.5) / se
    pval = float(2.0 * (1.0 - norm.cdf(abs(z))))
    return auc, z, pval


def block_bootstrap_sharpe_test(
    rets_a: np.ndarray,
    rets_b: np.ndarray,
    block_len: int = 20,
    n_boot: int = 2000,
    seed: int = 42,
) -> Tuple[float, float, float]:
    """Stationary/circular block-bootstrap test for Sharpe(A) - Sharpe(B) > 0."""
    rng = np.random.default_rng(seed)
    n = len(rets_a)
    n_blocks = int(np.ceil(n / block_len))

    def _sh(r: np.ndarray) -> float:
        return float((np.mean(r) * 252.0) / max(np.std(r) * np.sqrt(252.0), 1e-9))

    obs_diff = _sh(rets_a) - _sh(rets_b)
    diffs = np.zeros(n_boot, dtype=float)
    for b in range(n_boot):
        starts = rng.integers(0, n, size=n_blocks)
        idx = np.concatenate([(np.arange(s, s + block_len) % n) for s in starts])[:n]
        diffs[b] = _sh(rets_a[idx]) - _sh(rets_b[idx])
    p_one_sided = float(np.mean(diffs <= 0.0))
    ci_lo, ci_hi = float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975))
    return obs_diff, p_one_sided, (ci_lo, ci_hi)


def run_finance_q1_validation() -> None:
    sr_dir = os.path.join(RESEARCH_ROOT, "sector_rotation_v3", "data")
    macro_dir = os.path.join(RESEARCH_ROOT, "economic_radar_v3", "data", "macro")
    assets = ["XLK", "XLE", "XLF", "XLU", "XLI", "GLD", "TLT"]
    df = None
    for sym in ["SPY"] + assets + ["VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(sr_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df = sub if df is None else df.merge(sub, on="date", how="inner" if sym in ("SPY", "GLD", "TLT") else "left")
    df = df.sort_values("date").ffill().reset_index(drop=True)
    df["ym"] = df["date"].str.slice(0, 7)
    m = _load_fred(macro_dir, "CPIAUCSL").merge(_load_fred(macro_dir, "BAA10YM"), on="ym", how="inner").sort_values("ym").reset_index(drop=True)
    m["cpi_yoy_lag1"] = (m["CPIAUCSL"].pct_change(12) * 100.0).shift(1)
    m["baa_lag1"] = m["BAA10YM"].shift(1)
    df = df.merge(m[["ym", "cpi_yoy_lag1", "baa_lag1"]], on="ym", how="left").ffill()

    macro_f = pd.DataFrame({
        "date": df["date"],
        "vix_lvl": df["VIX"],
        "vix_chg20": df["VIX"].diff(20),
        "curve_10y_3m": df["TNX"] - df["IRX"],
        "tnx_chg20": df["TNX"].diff(20),
        "dxy_ret20": df["DXY"].pct_change(20) * 100.0,
        "spy_dd60": (df["SPY"].rolling(60, min_periods=1).max() - df["SPY"]) / np.maximum(df["SPY"].rolling(60, min_periods=1).max(), 1e-9) * 100.0,
        "spy_ret20": df["SPY"].pct_change(20) * 100.0,
        "spy_ret60": df["SPY"].pct_change(60) * 100.0,
        "gld_tlt_rel20": (df["GLD"] / df["TLT"]).pct_change(20) * 100.0,
        "cpi_yoy_lag1": df["cpi_yoy_lag1"],
        "baa_lag1": df["baa_lag1"],
    })
    af = _build_asset_feats(df, assets, df["SPY"])
    cube_cols = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
    extra_cols = ["spy_ret20", "spy_ret60", "gld_tlt_rel20", "cpi_yoy_lag1", "baa_lag1"]
    pols = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]

    valid = pd.Series(True, index=df.index)
    for c in cube_cols + extra_cols: valid &= macro_f[c].notna()
    for s in assets: valid &= af[s]["ma_z200"].notna()
    si = int(np.where(valid)[0][0])
    df = df.iloc[si:].reset_index(drop=True); macro_f = macro_f.iloc[si:].reset_index(drop=True)
    for s in assets: af[s] = af[s].iloc[si:].reset_index(drop=True)

    f3, f4 = _extract_v3_and_v4_macro(macro_f, cube_cols, pols, warmup=252, refit=252)
    X_v4d = f4[:, V4_DENSE_16]
    X_cube_raw = macro_f[cube_cols].values.astype(float)
    X_macro_raw = macro_f[cube_cols + extra_cols].values.astype(float)
    X_asset = np.stack([af[s][ASSET_COLS].values.astype(float) for s in assets], axis=1)
    vol20 = np.stack([af[s]["vol_20"].values.astype(float) for s in assets], axis=1)

    # Multi-scale filtered inputs for Differentiable V4.5
    flt_diff = MultiScaleFilterV4(0.30, 0.03, n_axes=6)
    X_filt = np.zeros_like(X_cube_raw)
    dX_filt = np.zeros_like(X_cube_raw)
    for t in range(len(X_cube_raw)):
        out = flt_diff.step(X_cube_raw[t], dt_sec=1.0)
        X_filt[t] = out["x_fast"]
        dX_filt[t] = out["dx_dt"]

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

    # --- A. Baseline Offset=0 with HMM (3-State Gaussian Regime) + Risk Parity + Differentiable V4.5 ---
    START_T = 504
    rebal_ts = list(range(START_T, n - horizon, horizon))
    algos = ["RiskParity_All7", "HMM_3State_Top3", "Pure_V4_Dense", "Pure_V45_Diff", "Meta_NoV4_Abl", "Meta5_V4_Dense", "Meta5_V45_Diff"]
    scores = {a: np.zeros((len(rebal_ts), len(assets))) for a in algos}
    probs = {a: np.full((len(rebal_ts), len(assets)), 0.5) for a in algos}
    weights = {a: np.zeros((len(rebal_ts), len(assets))) for a in algos}

    models = None
    last_fit = -999
    for r_idx, t in enumerate(rebal_ts):
        if models is None or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            tr = np.arange(252, t - horizon + 1, 5)
            tr = tr[np.isfinite(fwd_h[tr]).all(axis=1)]
            if len(tr) > 300:
                tr = tr[-300:]

            # Causal 3-state regime model (GaussianMixture on standardized macro cube)
            sc_hmm = StandardScaler()
            gmm = GaussianMixture(n_components=3, covariance_type="diag", random_state=42, max_iter=100).fit(sc_hmm.fit_transform(X_cube_raw[tr]))
            hmm_post_tr = gmm.predict_proba(sc_hmm.transform(X_cube_raw[tr]))

            # Robust baseline stats for V4.5 block initialization on this training window
            Xw = X_filt[tr]
            med = np.median(Xw, axis=0)
            mad = np.maximum(np.median(np.abs(Xw - med), axis=0) * 1.4826, np.std(Xw, axis=0) * 0.5)
            mr = np.maximum(np.quantile(np.abs(dX_filt[tr]), 0.98, axis=0) * 2.5, 1e-6)
            base_cfgs = []
            for i, (nm, pol) in enumerate(zip(cube_cols, pols)):
                if pol == PolarityMode.Symmetric:
                    c_i, s_l, s_h = med[i], 3.0 * mad[i], 3.0 * mad[i]
                elif pol == PolarityMode.OneSidedHigh:
                    c_i, s_l, s_h = med[i] + 1.8 * mad[i], 2.0 * mad[i], 3.0 * mad[i]
                else:
                    c_i, s_l, s_h = med[i] - 1.8 * mad[i], 3.0 * mad[i], 2.0 * mad[i]
                base_cfgs.append(AxisConfigV4(nm, float(c_i), float(s_l), float(s_h), float(mr[i]), polarity=pol, calibration_mode=CalibrationMode.AdaptiveBaseline))

            m_hmm, m_v4, m_v45, m_rd = [], [], [], []
            for j in range(len(assets)):
                ch = LogisticRegression(C=0.5, max_iter=300).fit(hmm_post_tr, y_win[tr, j])
                s4 = StandardScaler(); c4 = LogisticRegression(C=0.2, max_iter=300).fit(s4.fit_transform(X_v4d[tr]), y_win[tr, j])
                net45 = HierarchicalDiffNetworkV45([base_cfgs], prior_reg=0.08, head_l2=0.15)
                net45.fit(X_filt[tr], dX_filt[tr], y_win[tr, j], epochs=45, lr=0.03, class_balanced=False, init_directed_lag=True)
                Xj = np.hstack([X_macro_raw[tr], X_asset[tr, j]])
                sr = StandardScaler(); rd = Ridge(alpha=150.0).fit(sr.fit_transform(Xj), y_excess[tr, j])
                m_hmm.append(ch); m_v4.append((s4, c4)); m_v45.append(net45); m_rd.append((sr, rd))
            models = (sc_hmm, gmm, m_hmm, m_v4, m_v45, m_rd)

        sc_hmm, gmm, m_hmm, m_v4, m_v45, m_rd = models
        sh_b = 0.25 * X_asset[t, :, 8] + 0.45 * X_asset[t, :, 9] + 0.30 * X_asset[t, :, 10]
        hmm_t = gmm.predict_proba(sc_hmm.transform(X_cube_raw[t : t + 1]))
        ph = np.zeros(len(assets)); p4 = np.zeros(len(assets)); p45 = np.zeros(len(assets)); r_rd = np.zeros(len(assets))
        for j in range(len(assets)):
            ph[j] = float(m_hmm[j].predict_proba(hmm_t)[0, 1])
            p4[j] = float(m_v4[j][1].predict_proba(m_v4[j][0].transform(X_v4d[t : t + 1]))[0, 1])
            p45[j] = float(m_v45[j].predict_proba(X_filt[t : t + 1], dX_filt[t : t + 1])[0])
            r_rd[j] = float(m_rd[j][1].predict(m_rd[j][0].transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1)))[0])

        scores["HMM_3State_Top3"][r_idx] = ph; probs["HMM_3State_Top3"][r_idx] = ph
        scores["Pure_V4_Dense"][r_idx] = p4; probs["Pure_V4_Dense"][r_idx] = p4
        scores["Pure_V45_Diff"][r_idx] = p45; probs["Pure_V45_Diff"][r_idx] = p45
        scores["Meta_NoV4_Abl"][r_idx] = 0.58 * _z_row(r_rd) + 0.42 * _z_row(sh_b)
        scores["Meta5_V4_Dense"][r_idx] = 0.40 * _z_row(p4) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_b)
        scores["Meta5_V45_Diff"][r_idx] = 0.40 * _z_row(p45) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_b)

        for a in algos:
            w = np.zeros(len(assets))
            if a == "RiskParity_All7":
                iv = 1.0 / vol20[t]
                w = iv / iv.sum()
            else:
                picks = np.argsort(scores[a][r_idx])[-top_k:]
                if a.startswith("Meta"):
                    iv = 1.0 / vol20[t, picks]
                    w[picks] = iv / iv.sum()
                else:
                    w[picks] = 1.0 / top_k
            weights[a][r_idx] = w

    es, ee = rebal_ts[0] + 1, rebal_ts[-1] + horizon + 1
    spy_eval = spy_rets[es:ee]
    y_flat = y_win[rebal_ts].ravel()

    print("=== PART 1A: US SECTOR ROTATION vs HMM, RISK PARITY & DIFFERENTIABLE V4.5 (2007-2026) ===")
    sim_daily: Dict[str, np.ndarray] = {}
    for a in algos:
        segs = []; prev_w = np.zeros(len(assets))
        for r_idx, t in enumerate(rebal_ts):
            w = weights[a][r_idx]
            seg = (daily_rets[t + 1 : t + horizon + 1] @ w).copy()
            seg[0] -= float(np.abs(w - prev_w).sum()) * (cost_bps / 10000.0)
            segs.append(seg); prev_w = w
        sim_daily[a] = np.concatenate(segs)
        m = _perf(sim_daily[a])
        auc_s = ""
        if a in ("HMM_3State_Top3", "Pure_V4_Dense", "Pure_V45_Diff"):
            auc, z, pv = delong_auc_p_vs_random(y_flat, probs[a].ravel())
            auc_s = f" | AUC={auc:.4f} (DeLong z={z:+.2f}, p={pv:.4f})"
        print(f"  {a:<18} | Tot={m['tot']:+7.1f}% | CAGR={m['cagr']:5.2f}% | Sharpe={m['sharpe']:.2f} | MaxDD={m['mdd']:+5.1f}% | Calmar={m['calmar']:.2f}{auc_s}")

    m_spy = _perf(spy_eval)
    print(f"  {'Buy & Hold SPY':<18} | Tot={m_spy['tot']:+7.1f}% | CAGR={m_spy['cagr']:5.2f}% | Sharpe={m_spy['sharpe']:.2f} | MaxDD={m_spy['mdd']:+5.1f}% | Calmar={m_spy['calmar']:.2f}")

    # Circular Block-Bootstrap Sharpe Significance Tests
    print("\n--- Statistical Significance: 2,000-Sample Circular Block-Bootstrap (block=20d) ---")
    for a, b, lbl in [
        ("Meta5_V4_Dense", "Buy & Hold SPY", "Meta5_V4 vs SPY"),
        ("Meta5_V45_Diff", "Buy & Hold SPY", "Meta5_V45_Diff vs SPY"),
        ("Meta5_V4_Dense", "RiskParity_All7", "Meta5_V4 vs RiskParity"),
        ("Meta5_V4_Dense", "Meta_NoV4_Abl", "Meta5_V4 vs NoV4_Ablation"),
    ]:
        rb = spy_eval if b == "Buy & Hold SPY" else sim_daily[b]
        diff, pv, ci = block_bootstrap_sharpe_test(sim_daily[a], rb)
        print(f"  {lbl:<28}: dSharpe={diff:+.3f} | 95% CI=[{ci[0]:+.3f}, {ci[1]:+.3f}] | p(one-sided)={pv:.4f}")

    # --- B. All 20 Rebalance-Date Offset Stability Check (offset=0..19) ---
    print("\n--- PART 1B: ALL 20 REBALANCE-DATE OFFSETS (eliminates calendar-luck bias) ---")
    # Pre-fit Ridge & V4 once every 20 days? No, reuse causal daily predictions at each day t!
    p4_daily = np.zeros((n, len(assets)))
    rd_daily = np.zeros((n, len(assets)))
    sh_daily = 0.25 * X_asset[:, :, 8] + 0.45 * X_asset[:, :, 9] + 0.30 * X_asset[:, :, 10]
    m_v4_d, m_rd_d = None, None
    last_d = -999
    for t in range(START_T, n - horizon):
        if m_v4_d is None or (t - last_d) >= 240:
            last_d = t
            tr = np.arange(252, t - horizon + 1, 5)
            tr = tr[np.isfinite(fwd_h[tr]).all(axis=1)]
            if len(tr) > 300:
                tr = tr[-300:]
            m_v4_d, m_rd_d = [], []
            for j in range(len(assets)):
                s4 = StandardScaler(); c4 = LogisticRegression(C=0.2, max_iter=300).fit(s4.fit_transform(X_v4d[tr]), y_win[tr, j])
                Xj = np.hstack([X_macro_raw[tr], X_asset[tr, j]])
                sr = StandardScaler(); rd = Ridge(alpha=150.0).fit(sr.fit_transform(Xj), y_excess[tr, j])
                m_v4_d.append((s4, c4)); m_rd_d.append((sr, rd))
        for j in range(len(assets)):
            p4_daily[t, j] = float(m_v4_d[j][1].predict_proba(m_v4_d[j][0].transform(X_v4d[t : t + 1]))[0, 1])
            rd_daily[t, j] = float(m_rd_d[j][1].predict(m_rd_d[j][0].transform(np.hstack([X_macro_raw[t], X_asset[t, j]]).reshape(1, -1)))[0])

    cagr_v4, sh_v4, mdd_v4, sh_nov4, sh_spy_o = [], [], [], [], []
    for off in range(20):
        rts = list(range(START_T + off, n - horizon, horizon))
        s_v4, s_nv, s_sp = [], [], []
        pw1 = np.zeros(len(assets)); pw2 = np.zeros(len(assets))
        for t in rts:
            sc1 = 0.40 * _z_row(p4_daily[t]) + 0.35 * _z_row(rd_daily[t]) + 0.25 * _z_row(sh_daily[t])
            sc2 = 0.58 * _z_row(rd_daily[t]) + 0.42 * _z_row(sh_daily[t])
            for sc, pw, acc in [(sc1, pw1, s_v4), (sc2, pw2, s_nv)]:
                pk = np.argsort(sc)[-top_k:]
                w = np.zeros(len(assets))
                iv = 1.0 / vol20[t, pk]; w[pk] = iv / iv.sum()
                seg = (daily_rets[t + 1 : t + horizon + 1] @ w).copy()
                seg[0] -= float(np.abs(w - pw).sum()) * (cost_bps / 10000.0)
                acc.append(seg); pw[:] = w
            s_sp.append(spy_rets[t + 1 : t + horizon + 1])
        mv4 = _perf(np.concatenate(s_v4)); mnv = _perf(np.concatenate(s_nv)); msp = _perf(np.concatenate(s_sp))
        cagr_v4.append(mv4["cagr"]); sh_v4.append(mv4["sharpe"]); mdd_v4.append(mv4["mdd"])
        sh_nov4.append(mnv["sharpe"]); sh_spy_o.append(msp["sharpe"])

    print(
        f"  Meta5_V4 across 20 offsets: CAGR={np.mean(cagr_v4):.2f}% ± {np.std(cagr_v4):.2f}% (min {np.min(cagr_v4):.2f}%, max {np.max(cagr_v4):.2f}%) | "
        f"Sharpe={np.mean(sh_v4):.2f} ± {np.std(sh_v4):.2f} | MaxDD={np.mean(mdd_v4):+.1f}%"
    )
    print(
        f"  Beat SPY Sharpe: {sum(a > b for a, b in zip(sh_v4, sh_spy_o))}/20 offsets | "
        f"Beat NoV4_Ablation Sharpe: {sum(a > b for a, b in zip(sh_v4, sh_nov4))}/20 offsets"
    )


def run_skab_v45_benchmark(warmup: int = 100) -> None:
    fetch_all_skab()
    prof_v3 = build_skab_profile()
    runs_eval = []

    for grp in ("valve1", "valve2", "other"):
        for fname in SKAB_GROUPS[grp]:
            df = pd.read_csv(os.path.join(SKAB_DATA_DIR, grp, fname), sep=";")
            X_raw = df[SKAB_ORDER].values.astype(float)
            y_all = (df["anomaly"] > 0.5).astype(int).values

            # Causal per-run normalized by [0:warmup] startup so all runs share comparable scale for Diff V4.5
            X_base = X_raw[:warmup]
            med0 = np.median(X_base, axis=0)
            mad0 = np.maximum(np.median(np.abs(X_base - med0), axis=0) * 1.4826, np.std(X_base, axis=0) * 0.5)
            mad0 = np.maximum(mad0, 1e-6)
            X_norm = (X_raw - med0) / mad0

            flt = MultiScaleFilterV4(0.45, 0.04, n_axes=6)
            flt2 = MultiScaleFilterV4(0.45, 0.04, n_axes=6)
            Xf = np.zeros_like(X_norm)
            dXf = np.zeros_like(X_norm)
            for t in range(len(X_norm)):
                o1 = flt.step(X_norm[t, :4], dt_sec=1.0)
                o2 = flt2.step(X_norm[t, 4:], dt_sec=1.0)
                Xf[t, :4] = o1["x_fast"][:4]; Xf[t, 4:] = o2["x_fast"][:4]
                dXf[t, :4] = o1["dx_dt"][:4]; dXf[t, 4:] = o2["dx_dt"][:4]

            net3 = build_network_from_profile(prof_v3, history_x=X_raw[:warmup], auto_tune=True, tune_epochs=5)
            flt3 = prof_v3.create_filter()
            v3_feat = np.zeros((len(X_raw), 63))
            for t in range(len(X_raw)):
                xs, dxs = flt3.step_flat(X_raw[t], prof_v3.split_sizes, dt_sec=1.0)
                sr3, mr3 = net3.infer_network(xs, dxs, top_k=1)
                v3_feat[t] = extract_noncollinear_features(sr3, mr3)

            sl = slice(warmup, len(X_raw))
            runs_eval.append({
                "id": f"{grp}/{fname}",
                "y": y_all[sl],
                "xf": Xf[sl],
                "dxf": dXf[sl],
                "v3_feat": v3_feat[sl],
            })

    y_all_ev = np.concatenate([r["y"] for r in runs_eval])
    Xf_all = np.vstack([r["xf"] for r in runs_eval])
    dXf_all = np.vstack([r["dxf"] for r in runs_eval])
    Xv3_all = np.vstack([r["v3_feat"] for r in runs_eval])
    run_ids = np.concatenate([np.full(len(r["y"]), i) for i, r in enumerate(runs_eval)])

    cfgs = [
        [
            AxisConfigV4("Accel1", center=2.0, scale_low=2.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.OneSidedHigh, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("Accel2", center=2.0, scale_low=2.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.OneSidedHigh, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("Press", center=0.0, scale_low=3.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("Flow", center=0.0, scale_low=3.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        ],
        [
            AxisConfigV4("Curr", center=0.0, scale_low=3.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("Volt", center=0.0, scale_low=3.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("Temp", center=0.0, scale_low=3.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("Thermo", center=0.0, scale_low=3.0, scale_high=3.0, max_rate=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        ],
    ]

    gkf = GroupKFold(n_splits=5)
    p3 = np.zeros(len(y_all_ev))
    p45 = np.zeros(len(y_all_ev))
    for tr, te in gkf.split(Xf_all, y_all_ev, groups=run_ids):
        s3 = StandardScaler(); c3 = LogisticRegression(C=0.05, max_iter=400).fit(s3.fit_transform(Xv3_all[tr]), y_all_ev[tr])
        p3[te] = c3.predict_proba(s3.transform(Xv3_all[te]))[:, 1]

        net45 = HierarchicalDiffNetworkV45(cfgs, prior_reg=0.04, head_l2=0.08)
        # Subsample every 2 steps during Adam training for fast convergence
        tr_sub = tr[::2]
        net45.fit(Xf_all[tr_sub], dXf_all[tr_sub], y_all_ev[tr_sub], epochs=60, lr=0.04, class_balanced=False, init_directed_lag=True)
        p45[te] = net45.predict_proba(Xf_all[te], dXf_all[te])

    print("\n=== PART 2: SKAB DIFFERENTIABLE V4.5 (Constrained Adam + Directed Lag Coupling) ===")
    print(f"  5-Fold V3.0 (63d)        | AUC={roc_auc_score(y_all_ev, p3):.4f} | PR={average_precision_score(y_all_ev, p3):.4f} | BestF1={_best_f1(y_all_ev, p3)[0]:.4f}")
    print(f"  5-Fold V4.5 Diff (End2End)| AUC={roc_auc_score(y_all_ev, p45):.4f} | PR={average_precision_score(y_all_ev, p45):.4f} | BestF1={_best_f1(y_all_ev, p45)[0]:.4f}")

    few_ids = [i for i, r in enumerate(runs_eval) if r["id"] in ("valve1/0.csv", "valve2/0.csv", "other/5.csv")]
    tr_fs = np.isin(run_ids, few_ids); te_fs = ~tr_fs
    s3 = StandardScaler(); c3 = LogisticRegression(C=0.05, max_iter=400).fit(s3.fit_transform(Xv3_all[tr_fs]), y_all_ev[tr_fs])
    p3f = c3.predict_proba(s3.transform(Xv3_all[te_fs]))[:, 1]
    net45_fs = HierarchicalDiffNetworkV45(cfgs, prior_reg=0.08, head_l2=0.12)
    net45_fs.fit(Xf_all[tr_fs], dXf_all[tr_fs], y_all_ev[tr_fs], epochs=60, lr=0.04, class_balanced=False, init_directed_lag=True)
    p45f = net45_fs.predict_proba(Xf_all[te_fs], dXf_all[te_fs])
    yf = y_all_ev[te_fs]
    print(f"  Few-Shot V3.0 (63d)      | AUC={roc_auc_score(yf, p3f):.4f} | PR={average_precision_score(yf, p3f):.4f} | BestF1={_best_f1(yf, p3f)[0]:.4f}")
    print(f"  Few-Shot V4.5 Diff       | AUC={roc_auc_score(yf, p45f):.4f} | PR={average_precision_score(yf, p45f):.4f} | BestF1={_best_f1(yf, p45f)[0]:.4f}")
    lb = net45_fs.global_lipschitz_summary()
    print(f"  Theorem 1 Lipschitz Bounds (post-train): max_L_mu={lb['max_L_mu']:.4f}, max_L_delta={lb['max_L_delta']:.4f}")


if __name__ == "__main__":
    run_finance_q1_validation()
    run_skab_v45_benchmark()
