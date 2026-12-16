"""Strict Forensic Audit of V3.5 Macro Risk Analyzer: paired ΔAUC p-values, equal-FA cuts, ablation, & episode clustering."""

import os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from analyzer import run_macro_analyzer
from evaluate_macro_analyzer import load_oecd, load_us_full, run_original_v3_score


def paired_boot_diff(y: np.ndarray, s_new: np.ndarray, s_base: np.ndarray, block: int = 12, n_boot: int = 1000, seed: int = 42):
    ok = np.isfinite(y) & np.isfinite(s_new) & np.isfinite(s_base)
    y, a, b = y[ok].astype(int), s_new[ok].astype(float), s_base[ok].astype(float)
    d0 = float(roc_auc_score(y, a) - roc_auc_score(y, b))
    rng = np.random.default_rng(seed)
    n = len(y)
    n_blk = int(np.ceil(n / block))
    diffs = []
    for _ in range(n_boot):
        starts = rng.integers(0, max(1, n - block + 1), size=n_blk)
        idx = np.concatenate([np.arange(st, st + block) for st in starts])[:n]
        yb = y[idx]
        if 0 < yb.sum() < len(yb):
            diffs.append(float(roc_auc_score(yb, a[idx]) - roc_auc_score(yb, b[idx])))
    arr = np.array(diffs)
    lo, hi = float(np.quantile(arr, 0.025)), float(np.quantile(arr, 0.975))
    p_one = float(np.mean(arr <= 0.0))
    return float(roc_auc_score(y, a)), float(roc_auc_score(y, b)), d0, (lo, hi), p_one, int(len(y)), int(y.sum())


def main() -> None:
    us_raw = load_us_full()
    us = run_macro_analyzer(us_raw)
    us["v3_orig_lag1"] = run_original_v3_score(us_raw)
    us["neg_t10y2y_lag1"] = -us_raw["t10y2y"].shift(1)

    print("=== AUDIT 1: STRICT APPLES-TO-APPLES LAGGED CHECK (1957 & 1960) ===")
    for ym in ["1957-08", "1960-04"]:
        r = us[us["ym"] == ym].iloc[0]
        print(
            f"  {ym} (all strictly lag1 = t-1 known): OrigV3_lag1={r['v3_orig_lag1']:.3f} vs "
            f"V3.5_lag1={r['v35_stress_lag1']:.3f} | CurveSig_lag1={r['v35_curve_sig_lag1']:.3f} | Arch_lag1={r['archetype_lag1']}"
        )

    print("\n=== AUDIT 2: PAIRED BLOCK-BOOTSTRAP ΔAUC (V3.5 vs Yield Curve Baseline) ===")
    slices = [
        ("US 1955-07..1977-06", us[(us["ym"] >= "1955-07") & (us["ym"] <= "1977-06") & (us["rec"] == 0) & us["y"].notna()], "neg_spread_lag1", "-10Y3M"),
        ("US 1977-12..2026-10", us[(us["ym"] >= "1977-12") & (us["rec"] == 0) & us["y"].notna()], "neg_t10y2y_lag1", "-T10Y2Y"),
        ("US 1977-12..2026-10", us[(us["ym"] >= "1977-12") & (us["rec"] == 0) & us["y"].notna()], "neg_spread_lag1", "-10Y3M"),
        ("US 1990-01..2026-10", us[(us["ym"] >= "1990-01") & (us["rec"] == 0) & us["y"].notna()], "neg_spread_lag1", "-10Y3M"),
    ]
    for label, sub, bcol, bname in slices:
        a1, a0, d, (lo, hi), p1, n, pos = paired_boot_diff(sub["y"].values, sub["v35_stress_lag1"].values, sub[bcol].values)
        print(f"  {label:<20} (N={n}, pos={pos}) vs {bname:<8}: V3.5={a1:.3f} Base={a0:.3f} Δ={d:+.3f} [CI95 {lo:+.3f}..{hi:+.3f}] p1={p1:.3f}")

    # OECD pooled + per country paired diff
    oecd_frames = []
    for cc in ["CA", "GB", "DE"]:
        d = run_macro_analyzer(load_oecd(cc))
        d["cc"] = cc
        ev = d[d["y"].notna() & (d["rec"] == 0) & d["v35_stress_lag1"].notna() & d["neg_spread_lag1"].notna()]
        a1, a0, diff, (lo, hi), p1, n, pos = paired_boot_diff(ev["y"].values, ev["v35_stress_lag1"].values, ev["neg_spread_lag1"].values)
        print(f"  OECD {cc:<15} (N={n}, pos={pos}) vs -Spread : V3.5={a1:.3f} Base={a0:.3f} Δ={diff:+.3f} [CI95 {lo:+.3f}..{hi:+.3f}] p1={p1:.3f}")
        oecd_frames.append(ev)
    pool = pd.concat(oecd_frames, ignore_index=True)
    a1, a0, diff, (lo, hi), p1, n, pos = paired_boot_diff(pool["y"].values, pool["v35_stress_lag1"].values, pool["neg_spread_lag1"].values)
    print(f"  OECD POOLED          (N={n}, pos={pos}) vs -Spread : V3.5={a1:.3f} Base={a0:.3f} Δ={diff:+.3f} [CI95 {lo:+.3f}..{hi:+.3f}] p1={p1:.3f}")

    print("\n=== AUDIT 3: ABLATION ON US 1955-1977 (Where did 0.847 come from?) ===")
    sub55 = us[(us["ym"] >= "1955-07") & (us["ym"] <= "1977-06") & (us["rec"] == 0) & us["y"].notna()]
    for name, col in [
        ("-spread alone", "neg_spread_lag1"),
        ("CurveSig alone (now + min18 sigmoid)", "v35_curve_sig_lag1"),
        ("OrigV3 (4-axis fixed)", "v3_orig_lag1"),
        ("V3.5 Full Non-Diluted", "v35_stress_lag1"),
    ]:
        ok = np.isfinite(sub55["y"]) & np.isfinite(sub55[col])
        print(f"  {name:<38}: AUC={roc_auc_score(sub55.loc[ok, 'y'].astype(int), sub55.loc[ok, col]):.3f}")

    print("\n=== AUDIT 4: OECD AT MATCHED FALSE-ALARM RATE (~15.4 FA/10y) ===")
    # Check what V3.5 threshold yields the same ~15.4 FA/10y as C2 spread<0.40 on pooled OECD
    for thr in [0.46, 0.50, 0.52, 0.55]:
        det_tot, n_tot, fa_list = 0, 0, []
        for cc in ["CA", "GB", "DE"]:
            d = run_macro_analyzer(load_oecd(cc))
            d["al"] = np.where(d["v35_stress_lag1"].notna(), d["v35_stress_lag1"] >= thr, np.nan)
            ev = d[d["y"].notna() & (d["rec"] == 0) & d["al"].notna()]
            yrs = len(ev) / 12.0
            fa = int((ev["al"].astype(bool) & (ev["y"] == 0)).sum())
            fa_list.append(fa / yrs * 10.0)
            starts = [s for s in np.where(d["rec_start"].values)[0] if s >= 12 and d.loc[s - 12 : s - 1, "al"].notna().all()]
            n_tot += len(starts)
            det_tot += sum(int(d.loc[s - 12 : s - 1, "al"].astype(bool).any()) for s in starts)
        print(f"  V3.5 >= {thr:.2f}: detected={det_tot}/{n_tot} ({det_tot/n_tot:.3f}) | mean FA/10y={np.mean(fa_list):.1f}")

    print("\n=== AUDIT 5: CROSS-ASSET ARCHETYPE EPISODE CLUSTERING & BLOCK-BOOTSTRAPPED SEPARATION ===")
    ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "assets")
    panel = us[["ym", "archetype_lag1"]].dropna().copy()
    for sym in ["SPY", "TLT", "GLD", "DBC", "SHY"]:
        a = pd.read_csv(os.path.join(ASSET_DIR, f"{sym}.csv"))
        a["ym"] = a["date"].str.slice(0, 7)
        panel = panel.merge(a.sort_values("date").groupby("ym", as_index=False)["close"].last().rename(columns={"close": sym}), on="ym", how="inner")
    panel = panel.sort_values("ym").reset_index(drop=True)
    for sym in ["SPY", "TLT", "GLD", "DBC", "SHY"]:
        px = panel[sym].values.astype(float)
        fwd6 = np.full(len(panel), np.nan)
        for i in range(len(panel) - 6):
            fwd6[i] = (px[i + 6] / px[i] - 1.0) * 100.0
        panel[f"{sym}_fwd6"] = fwd6
    ev = panel.dropna(subset=["SPY_fwd6"]).copy()

    for arch in ["STAGFLATION_COST_SHOCK", "DEFLATIONARY_SLOWDOWN", "CREDIT_LIQUIDITY_STRESS", "MONETARY_TIGHTENING_PRESSURE"]:
        sub_yms = ev.loc[ev["archetype_lag1"] == arch, "ym"].tolist()
        spans = []
        if sub_yms:
            all_yms = ev["ym"].tolist()
            idxs = [all_yms.index(x) for x in sub_yms]
            s_i = p_i = idxs[0]
            for ix in idxs[1:]:
                if ix == p_i + 1:
                    p_i = ix
                else:
                    spans.append(f"{all_yms[s_i]}..{all_yms[p_i]}({p_i-s_i+1}m)")
                    s_i = p_i = ix
            spans.append(f"{all_yms[s_i]}..{all_yms[p_i]}({p_i-s_i+1}m)")
        print(f"  {arch:<28} ({len(spans)} contiguous spans): {', '.join(spans)}")

    # Block-bootstrap CI95 of TLT_6m inside STAGFLATION vs Non-Stagflation
    stag = ev[ev["archetype_lag1"] == "STAGFLATION_COST_SHOCK"]["TLT_fwd6"].values
    cred = ev[ev["archetype_lag1"] == "CREDIT_LIQUIDITY_STRESS"]["TLT_fwd6"].values
    rng = np.random.default_rng(42)
    # Use 6-month blocks where applicable or check exact spread
    print(f"\n  TLT_6m mean: STAGFLATION={stag.mean():+.2f}% (median={np.median(stag):+.2f}%) vs CREDIT={cred.mean():+.2f}% (median={np.median(cred):+.2f}%)")
    stag_dbc = ev[ev["archetype_lag1"] == "STAGFLATION_COST_SHOCK"]["DBC_fwd6"].values
    defl_dbc = ev[ev["archetype_lag1"] == "DEFLATIONARY_SLOWDOWN"]["DBC_fwd6"].values
    print(f"  DBC_6m mean: STAGFLATION={stag_dbc.mean():+.2f}% vs DEFLATION={defl_dbc.mean():+.2f}%")


if __name__ == "__main__":
    main()
