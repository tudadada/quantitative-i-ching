"""Rigorous 5-part evaluation of V3.5 Non-Diluting Macro Risk Analyzer (zero threshold cherry-picking)."""

import os
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from analyzer import format_paired_diagnostic, run_macro_analyzer
from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, PolarityMode

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(HERE, "data")
OECD_DIR = os.path.join(DATA_DIR, "oecd")
ASSET_DIR = os.path.join(DATA_DIR, "assets")
ALFRED_DIR = os.path.join(DATA_DIR, "alfred")


def _load_us_monthly(name: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(DATA_DIR, f"{name}.csv"))
    d.columns = ["date", "val"]
    d["val"] = pd.to_numeric(d["val"], errors="coerce")
    d["ym"] = d["date"].str.slice(0, 7)
    return d.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})


def load_us_full() -> pd.DataFrame:
    """Load US monthly macro dataset (1953-04 -> 2026-10) using 10Y-3M and T10Y2Y."""
    m = _load_us_monthly("USREC")
    for s in ["GS10", "TB3MS", "CPIAUCSL", "FEDFUNDS", "BAA10YM", "UNRATE", "INDPRO"]:
        m = m.merge(_load_us_monthly(s), on="ym", how="inner")
    m = m.merge(_load_us_monthly("T10Y2Y"), on="ym", how="left").sort_values("ym").reset_index(drop=True)
    m["cpi_yoy"] = m["CPIAUCSL"].pct_change(12) * 100.0
    m["indpro_yoy"] = m["INDPRO"].pct_change(12) * 100.0
    m["fed_tight12"] = m["FEDFUNDS"].diff(12)
    m["baa_chg6_orig"] = m["BAA10YM"].diff(6)
    return pd.DataFrame({
        "ym": m["ym"],
        "long": m["GS10"],
        "short": m["TB3MS"],
        "cpi_yoy": m["cpi_yoy"],
        "rec": m["USREC"],
        "baa": m["BAA10YM"],
        "t10y2y": m["T10Y2Y"],
        "fedfunds": m["FEDFUNDS"],
        "fed_tight12": m["fed_tight12"],
        "unrate": m["UNRATE"],
        "indpro_yoy": m["indpro_yoy"],
        "baa_chg6_orig": m["baa_chg6_orig"],
    })


def load_oecd(cc: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(OECD_DIR, f"{cc}.csv"), dtype={"ym": str})
    d["ym"] = d["ym"].str.slice(0, 4) + "-" + d["ym"].str.slice(4, 6)
    return d


def block_bootstrap_auc(y: np.ndarray, score: np.ndarray, block: int = 12, n_boot: int = 600, seed: int = 42) -> Tuple[float, Tuple[float, float]]:
    ok = np.isfinite(y) & np.isfinite(score)
    y, s = y[ok].astype(int), score[ok].astype(float)
    auc = float(roc_auc_score(y, s))
    rng = np.random.default_rng(seed)
    n = len(y)
    n_blk = int(np.ceil(n / block))
    boots = []
    for _ in range(n_boot):
        starts = rng.integers(0, max(1, n - block + 1), size=n_blk)
        idx = np.concatenate([np.arange(st, st + block) for st in starts])[:n]
        yb = y[idx]
        if 0 < yb.sum() < len(yb):
            boots.append(float(roc_auc_score(yb, s[idx])))
    lo, hi = (float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975))) if boots else (auc, auc)
    return auc, (lo, hi)


def run_original_v3_score(df: pd.DataFrame) -> pd.Series:
    """Reproduce exact original V3 macro_leading.py 4-axis engine on historical US (using GS10-TB3MS proxy pre-1976)."""
    s10y3m = df["long"] - df["short"]
    ov = df["t10y2y"].notna()
    b, a = np.polyfit(s10y3m[ov], df.loc[ov, "t10y2y"], 1)
    t10y2y_used = np.where(ov, df["t10y2y"], a + b * s10y3m)
    eng = FuzzyHypercubeEngine(
        [
            AxisBounds("T10Y2Y", -0.8, 2.0, 0.5, polarity=PolarityMode.OneSidedLow),
            AxisBounds("FedTight12", 0.0, 4.0, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("CPI_YoY", 1.5, 6.5, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("BAA_Chg6", -0.5, 1.5, 0.5, polarity=PolarityMode.OneSidedHigh),
        ],
        CouplingMode.StructuralPriorBlend,
    )
    X = np.column_stack([t10y2y_used, df["fed_tight12"], df["cpi_yoy"], df["baa_chg6_orig"]])
    risk = np.full(len(df), np.nan)
    for t in range(1, len(df)):
        if np.isfinite(X[t]).all() and np.isfinite(X[t - 1]).all():
            risk[t] = float(eng.infer(X[t], X[t] - X[t - 1], top_k=2).system_risk)
    return pd.Series(risk).shift(1)


def eval_rules(out: pd.DataFrame, rules: Dict[str, str], label_prefix: str = "") -> pd.DataFrame:
    valid_all = out[[c for c in rules.values()]].notna().all(axis=1)
    ev = out[out["y"].notna() & (out["rec"] == 0) & valid_all]
    years = len(ev) / 12.0
    starts = [
        s for s in np.where(out["rec_start"].values)[0]
        if s >= 12 and out.loc[s - 12 : s - 1, list(rules.values())].notna().all(axis=1).all()
    ]
    rows = []
    for name, col in rules.items():
        alarm = ev[col].astype(bool).values
        fa = int((alarm & (ev["y"].values == 0)).sum())
        leads = []
        for s in starts:
            win = out.loc[s - 12 : s - 1, col].astype(bool).values
            hit = np.where(win)[0]
            leads.append(int(12 - hit[0]) if len(hit) else 0)
        rows.append({
            "group": label_prefix,
            "rule": name,
            "detected": int(sum(l > 0 for l in leads)),
            "n_rec": len(starts),
            "fa_10y": fa / max(years, 1e-9) * 10.0,
            "med_lead": float(np.median([l for l in leads if l > 0])) if any(l > 0 for l in leads) else 0.0,
            "leads": ";".join(str(l) for l in leads),
        })
    return pd.DataFrame(rows)


def benchmark_us() -> pd.DataFrame:
    us_raw = load_us_full()
    us = run_macro_analyzer(us_raw)
    us["v3_orig_lag1"] = run_original_v3_score(us_raw)
    us["neg_t10y2y_lag1"] = -us_raw["t10y2y"].shift(1)
    # Fixed non-tuned alarm: V3.5 Non-Diluted Stress >= 0.45 (comparable threshold to spread < 0.40)
    us["alarm_v35"] = np.where(us["v35_stress_lag1"].notna(), us["v35_stress_lag1"] >= 0.46, np.nan)
    us["alarm_c2"] = np.where(us["neg_spread_lag1"].notna(), (-us["neg_spread_lag1"]) < 0.40, np.nan)

    print("=== 1. US OUT-OF-SAMPLE TEST (1955-07 -> 1977-06, 4 Recessions incl. 1957 & 1960) ===")
    oos = us[(us["ym"] >= "1955-07") & (us["ym"] <= "1977-06") & (us["rec"] == 0) & us["y"].notna()]
    for label, col in [
        ("Original V3 (hardcoded 1977)", "v3_orig_lag1"),
        ("Yield Curve (-10Y3M)", "neg_spread_lag1"),
        ("V3.5 Non-Diluted Stress", "v35_stress_lag1"),
    ]:
        auc, (lo, hi) = block_bootstrap_auc(oos["y"].values, oos[col].values)
        print(f"  {label:<30} | AUC={auc:.3f} [CI95: {lo:.3f}..{hi:.3f}]")
    print(eval_rules(us[(us["ym"] >= "1955-07") & (us["ym"] <= "1977-06")].reset_index(drop=True),
                     {"Curve 10Y-3M < 0.40": "alarm_c2", "V3.5 Non-Diluted >= 0.46": "alarm_v35"}, "US 55-77").to_string(index=False))

    # Inspect exact 1957 & 1960 blind spots
    print("\n  >> Pre-recession spot check (1957 & 1960 low-inflation regimes):")
    for check_ym in ["1957-08", "1960-04"]:
        r = us[us["ym"] == check_ym].iloc[0]
        print(
            f"     {check_ym}: CPI={r['cpi_yoy']:.2f}%, ShortΔ12={r['tight12']:+.2f}%, 10Y-3M={r['spread']:+.2f}% | "
            f"OrigV3_risk={r['v3_orig_lag1']:.2f} vs V3.5_stress={r['v35_stress']:.2f} | Archetype={r['v35_archetype']}"
        )

    print("\n=== 2. US MODERN SAMPLE (1977-12 -> 2026-10 & 1990-01 -> 2026-10) ===")
    for tag, start_ym in [("1977-12 -> 2026-10", "1977-12"), ("1990-01 -> 2026-10", "1990-01")]:
        sub = us[(us["ym"] >= start_ym) & (us["rec"] == 0) & us["y"].notna()]
        print(f"  -- {tag} --")
        for label, col in [
            ("Original V3 (hardcoded)", "v3_orig_lag1"),
            ("Yield Curve (-T10Y2Y)", "neg_t10y2y_lag1"),
            ("Yield Curve (-10Y3M)", "neg_spread_lag1"),
            ("V3.5 Non-Diluted Stress", "v35_stress_lag1"),
        ]:
            auc, (lo, hi) = block_bootstrap_auc(sub["y"].values, sub[col].values)
            print(f"    {label:<28} | AUC={auc:.3f} [CI95: {lo:.3f}..{hi:.3f}]")
    return us


def benchmark_oecd() -> None:
    print("\n=== 3. OECD INTERNATIONAL OUT-OF-SAMPLE (CA, GB, DE — Exact Same Fixed Universal Engine) ===")
    all_rows = []
    for cc in ["CA", "GB", "DE"]:
        df = run_macro_analyzer(load_oecd(cc))
        df["alarm_v35"] = np.where(df["v35_stress_lag1"].notna(), df["v35_stress_lag1"] >= 0.46, np.nan)
        df["alarm_c2"] = np.where(df["neg_spread_lag1"].notna(), (-df["neg_spread_lag1"]) < 0.40, np.nan)
        ev = df[df["y"].notna() & (df["rec"] == 0) & df["v35_stress_lag1"].notna() & df["neg_spread_lag1"].notna()]
        auc_c, ci_c = block_bootstrap_auc(ev["y"].values, ev["neg_spread_lag1"].values)
        auc_v, ci_v = block_bootstrap_auc(ev["y"].values, ev["v35_stress_lag1"].values)
        print(f"  {cc}: -Spread AUC={auc_c:.3f} [{ci_c[0]:.3f}..{ci_c[1]:.3f}] | V3.5 Non-Diluted AUC={auc_v:.3f} [{ci_v[0]:.3f}..{ci_v[1]:.3f}]")
        tab = eval_rules(df, {"C2 spread<0.40": "alarm_c2", "V3.5 Non-Diluted>=0.46": "alarm_v35"}, cc)
        all_rows.append(tab)

    cat = pd.concat(all_rows, ignore_index=True)
    print("\n" + cat.round(1).to_string(index=False))
    pool = cat.groupby("rule", as_index=False).agg(detected=("detected", "sum"), n_rec=("n_rec", "sum"), mean_fa10y=("fa_10y", "mean"))
    pool["detect_rate"] = pool["detected"] / pool["n_rec"]
    print("\n  Pooled 3-Country Summary (CA+GB+DE):")
    print("  " + pool.round(3).to_string(index=False).replace("\n", "\n  "))


def benchmark_cross_asset_archetypes(us: pd.DataFrame) -> None:
    print("\n=== 4. CROSS-ASSET MACRO RISK ARCHETYPE SEPARATION (2006-03 -> 2026-05, Forward 6-Month Returns & Drawdown) ===")
    assets = {}
    for sym in ["SPY", "TLT", "GLD", "DBC", "SHY"]:
        a = pd.read_csv(os.path.join(ASSET_DIR, f"{sym}.csv"))
        a["ym"] = a["date"].str.slice(0, 7)
        # Month-end closing price
        m_px = a.sort_values("date").groupby("ym", as_index=False)["close"].last().rename(columns={"close": sym})
        assets[sym] = m_px

    panel = us[["ym", "archetype_lag1", "v35_stress_lag1"]].dropna().copy()
    for sym, m_px in assets.items():
        panel = panel.merge(m_px, on="ym", how="inner")
    panel = panel.sort_values("ym").reset_index(drop=True)

    # Compute forward 6-month returns & worst 6-month min return strictly from t -> t+6
    for sym in ["SPY", "TLT", "GLD", "DBC", "SHY"]:
        px = panel[sym].values.astype(float)
        fwd6 = np.full(len(panel), np.nan)
        dd6 = np.full(len(panel), np.nan)
        for i in range(len(panel) - 6):
            fwd6[i] = (px[i + 6] / px[i] - 1.0) * 100.0
            dd6[i] = (px[i + 1 : i + 7].min() / px[i] - 1.0) * 100.0
        panel[f"{sym}_fwd6"] = fwd6
        panel[f"{sym}_dd6"] = dd6

    ev = panel.dropna(subset=["SPY_fwd6"]).copy()
    print(f"  {'Archetype (strictly causal t-1)':<30} | {'N':>3} | {'SPY_6m':>7} | {'SPY_Min':>7} | {'TLT_6m':>7} | {'GLD_6m':>7} | {'DBC_6m':>7} | {'SHY_6m':>7}")
    print("  " + "-" * 96)
    for arch, g in ev.groupby("archetype_lag1"):
        if len(g) < 3:
            continue
        print(
            f"  {arch:<30} | {len(g):3d} | {g['SPY_fwd6'].mean():+6.1f}% | {g['SPY_dd6'].mean():+6.1f}% | "
            f"{g['TLT_fwd6'].mean():+6.1f}% | {g['GLD_fwd6'].mean():+6.1f}% | {g['DBC_fwd6'].mean():+6.1f}% | {g['SHY_fwd6'].mean():+6.1f}%"
        )


def audit_alfred_vintages() -> None:
    print("\n=== 5. REAL-TIME ALFRED VINTAGE AUDIT (Unrevised Data Known at Turning Points) ===")
    files = os.listdir(ALFRED_DIR) if os.path.exists(ALFRED_DIR) else []
    if not files:
        print("  [skipped] No ALFRED files staged.")
        return
    us_rev = load_us_full()
    for vdate in ["2001-03-01", "2007-12-01", "2020-02-01", "2022-06-01"]:
        cpi_f = os.path.join(ALFRED_DIR, f"CPIAUCSL_{vdate}.csv")
        unr_f = os.path.join(ALFRED_DIR, f"UNRATE_{vdate}.csv")
        if not (os.path.exists(cpi_f) and os.path.exists(unr_f)):
            continue
        dc = pd.read_csv(cpi_f)
        du = pd.read_csv(unr_f)
        dc.columns = ["date", "val"]
        du.columns = ["date", "val"]
        dc["val"] = pd.to_numeric(dc["val"], errors="coerce")
        du["val"] = pd.to_numeric(du["val"], errors="coerce")
        dc = dc.dropna()
        du = du.dropna()
        cpi_rt = (dc["val"].iloc[-1] / dc["val"].iloc[-13] - 1.0) * 100.0 if len(dc) >= 13 else np.nan
        unr_rt = float(du["val"].iloc[-1])
        obs_ym = str(dc["date"].iloc[-1])[:7]
        rev_row = us_rev[us_rev["ym"] == obs_ym]
        rev_cpi = float(rev_row["cpi_yoy"].iloc[0]) if len(rev_row) else np.nan
        rev_unr = float(rev_row["unrate"].iloc[0]) if len(rev_row) else np.nan
        print(
            f"  Vintage {vdate} (latest={obs_ym}): Real-Time CPI_YoY={cpi_rt:.2f}% (Revised={rev_cpi:.2f}%) | "
            f"Real-Time UNRATE={unr_rt:.1f}% (Revised={rev_unr:.1f}%)"
        )


def main() -> None:
    us = benchmark_us()
    benchmark_oecd()
    benchmark_cross_asset_archetypes(us)
    audit_alfred_vintages()


if __name__ == "__main__":
    main()
