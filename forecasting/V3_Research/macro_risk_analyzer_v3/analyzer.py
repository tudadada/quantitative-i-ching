"""V3.5 Non-Diluting Macroeconomic Risk Analyzer built on untouched engine_v3.py.

Addresses all 5 core limitations identified in the V3 macro_leading.py audit:
1. Replaces hardcoded post-1977 US CPI/UNRATE bounds with universal causal regime-neutral axes (10Y-3M curve, 12m tightening, 10y rolling real-rate Z, inflation deviation vs 10y median, post-inversion re-steepening).
2. Replaces averaging dilution (`system_risk`) with a Non-Diluted Dominance Envelope so secondary calm axes can never suppress a flashing yield curve, while preserving the 45-dim V3 Fuzzy state for Macro Risk Archetype classification.
3. Incorporates dynamic state flickering (`flips12`) and intrinsic `Tension` alongside static thresholds.
4. Pairs every diagnostic summary/archetype with exact raw underlying macro numbers (never drops absolute levels).
5. Enables cross-country generalization (CA, GB, DE) and cross-asset drawdown/return separation testing (SPY, TLT, GLD, DBC, SHY).
"""

from typing import Dict, List, Optional
import numpy as np
import pandas as pd

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, PolarityMode

CUBE_COLS: List[str] = [
    "curve_now",
    "curve_min18",
    "tight12",
    "real_rate_z",
    "infl_abs_shock",
    "post_inv_steepen",
]


def build_universal_macro_engine() -> FuzzyHypercubeEngine:
    """Create the universal regime-neutral 6-axis V3 Fuzzy Hypercube Engine (identical across US/CA/GB/DE)."""
    return FuzzyHypercubeEngine(
        [
            AxisBounds("Curve_Now", -0.8, 2.2, 0.8, polarity=PolarityMode.OneSidedLow),
            AxisBounds("Curve_Min18", -0.8, 2.0, 0.6, polarity=PolarityMode.OneSidedLow),
            AxisBounds("Tight12", 0.0, 3.5, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("RealRate_Z", -0.5, 2.5, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("Infl_AbsShock", 0.5, 4.0, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("PostInv_Steepen", 0.0, 1.5, 0.5, polarity=PolarityMode.OneSidedHigh),
        ],
        CouplingMode.StructuralPriorBlend,
    )


def build_universal_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compute strictly causal macro features from universal inputs: ym, long, short, cpi_yoy, rec, [baa]."""
    out = df.copy().sort_values("ym").reset_index(drop=True)
    out["spread"] = out["long"] - out["short"]
    out["curve_now"] = out["spread"]
    out["curve_min18"] = out["spread"].rolling(18, min_periods=1).min()
    out["tight12"] = out["short"].diff(12)

    out["real_rate"] = out["short"] - out["cpi_yoy"]
    rr_mean = out["real_rate"].shift(1).rolling(120, min_periods=24).mean()
    rr_std = out["real_rate"].shift(1).rolling(120, min_periods=24).std().clip(lower=0.5)
    out["real_rate_z"] = (out["real_rate"] - rr_mean) / rr_std

    cpi_med = out["cpi_yoy"].shift(1).rolling(120, min_periods=24).median()
    out["infl_up"] = out["cpi_yoy"] - cpi_med
    out["infl_abs_shock"] = np.abs(out["infl_up"])

    steepen6 = np.maximum(out["spread"].diff(6), 0.0)
    out["post_inv_steepen"] = np.where(out["curve_min18"] < 0.25, steepen6, 0.0)

    if "baa" in out.columns:
        out["baa_chg6"] = out["baa"].diff(6)
        baa_mean = out["baa"].shift(1).rolling(120, min_periods=24).mean()
        baa_std = out["baa"].shift(1).rolling(120, min_periods=24).std().clip(lower=0.25)
        out["baa_z"] = (out["baa"] - baa_mean) / baa_std
    else:
        out["baa_chg6"] = np.nan
        out["baa_z"] = np.nan

    return out


def _classify_archetype(
    spread: float,
    curve_min18: float,
    cpi_yoy: float,
    infl_up: float,
    mu: np.ndarray,
    tension: float,
    flips12: float,
    baa_chg6: Optional[float],
    baa_z: Optional[float],
    v35_stress: float,
) -> str:
    """Classify the qualitative Macro Risk Archetype without hiding or altering raw drivers."""
    credit_blowout = (
        (baa_chg6 is not None and np.isfinite(baa_chg6) and baa_chg6 >= 0.45)
        or (baa_z is not None and np.isfinite(baa_z) and baa_z >= 1.25)
    )
    if credit_blowout or (curve_min18 < 0.20 and mu[5] >= 0.40 and tension >= 0.35):
        return "CREDIT_LIQUIDITY_STRESS"

    if (infl_up >= 1.5 or (np.isfinite(cpi_yoy) and cpi_yoy >= 4.0 and mu[4] >= 0.35)) and (
        mu[0] >= 0.30 or mu[2] >= 0.40 or mu[3] >= 0.40
    ):
        return "STAGFLATION_COST_SHOCK"

    if infl_up <= -1.8 and (mu[0] >= 0.35 or mu[1] >= 0.40 or spread < 0.50):
        return "DEFLATIONARY_SLOWDOWN"

    if spread < 0.50 or curve_min18 < 0.05 or mu[2] >= 0.50 or mu[3] >= 0.50:
        return "MONETARY_TIGHTENING_PRESSURE"

    if flips12 >= 4 or v35_stress >= 0.35:
        return "TRANSITIONAL_INSTABILITY"

    return "CALM_EXPANSION"


def run_macro_analyzer(df: pd.DataFrame) -> pd.DataFrame:
    """Run the V3.5 Non-Diluting Macro Risk Analyzer causally over any country dataframe."""
    feat = build_universal_features(df)
    eng = build_universal_macro_engine()
    X = feat[CUBE_COLS].values.astype(float)
    n, k = X.shape

    fuzzy45 = np.full((n, 45), np.nan)
    mu_mat = np.full((n, k), np.nan)
    tension = np.full(n, np.nan)
    raw_v3_risk = np.full(n, np.nan)
    hex_code = np.full(n, np.nan)
    flips12 = np.full(n, np.nan)
    v35_stress = np.full(n, np.nan)
    curve_sig_arr = np.full(n, np.nan)
    sec_stress_arr = np.full(n, np.nan)
    archetypes: List[str] = ["WARMUP"] * n

    binary_states = np.full((n, k), np.nan)
    for t in range(1, n):
        if not (np.isfinite(X[t]).all() and np.isfinite(X[t - 1]).all()):
            continue
        res = eng.infer(X[t], X[t] - X[t - 1], top_k=1)
        fvec = res.to_feature_vector()
        fuzzy45[t] = fvec
        mu = np.array(res.mu[:k], dtype=float)
        mu_mat[t] = mu
        tension[t] = float(res.internal_tension)
        raw_v3_risk[t] = float(res.system_risk)

        bits = (mu >= 0.50).astype(int)
        binary_states[t] = bits
        code = int(sum(int(b) << i for i, b in enumerate(bits)))
        hex_code[t] = float(code)

        flips = 0.0
        if t >= 13 and np.isfinite(binary_states[t - 12 : t + 1]).all():
            flips = float(np.sum(np.abs(np.diff(binary_states[t - 12 : t + 1], axis=0))))
        flips12[t] = flips

        # Non-Diluting Stress Envelope:
        # Yield-curve inversion/flatness is preserved strictly without dilution by calm secondary axes,
        # while co-occurring monetary tightening, real-rate jump, or post-inversion re-steepening lift stress.
        spread_t = float(feat["spread"].iloc[t])
        c_sig = float(0.65 * (1.0 / (1.0 + np.exp((spread_t - 0.45) / 0.55))) + 0.35 * max(mu[0], 0.7 * mu[1]))
        sec_stress = float(max(mu[2], mu[3], 0.65 * mu[4], mu[5]))
        flicker_norm = float(np.clip(flips / 8.0, 0.0, 1.0))
        envelope = float(
            0.70 * c_sig
            + 0.22 * max(c_sig, sec_stress)
            + 0.05 * max(c_sig, float(res.internal_tension))
            + 0.03 * max(c_sig, flicker_norm)
        )
        curve_sig_arr[t] = c_sig
        sec_stress_arr[t] = sec_stress
        v35_stress[t] = envelope

        baa_c6 = float(feat["baa_chg6"].iloc[t]) if np.isfinite(feat["baa_chg6"].iloc[t]) else None
        baa_zt = float(feat["baa_z"].iloc[t]) if np.isfinite(feat["baa_z"].iloc[t]) else None
        archetypes[t] = _classify_archetype(
            spread=spread_t,
            curve_min18=float(feat["curve_min18"].iloc[t]),
            cpi_yoy=float(feat["cpi_yoy"].iloc[t]),
            infl_up=float(feat["infl_up"].iloc[t]),
            mu=mu,
            tension=float(res.internal_tension),
            flips12=flips,
            baa_chg6=baa_c6,
            baa_z=baa_zt,
            v35_stress=envelope,
        )

    out = feat.copy()
    for i, c in enumerate(CUBE_COLS):
        out[f"mu_{c}"] = mu_mat[:, i]
    out["v3_raw_risk"] = raw_v3_risk
    out["v35_tension"] = tension
    out["v35_flips12"] = flips12
    out["v35_hex_code"] = hex_code
    out["v35_curve_sig"] = curve_sig_arr
    out["v35_sec_stress"] = sec_stress_arr
    out["v35_stress"] = v35_stress
    out["v35_archetype"] = archetypes

    # 1-month publication lag (zero leakage)
    for c in ["v35_stress", "v35_curve_sig", "v3_raw_risk", "v35_flips12", "v35_tension"]:
        out[f"{c}_lag1"] = out[c].shift(1)
    out["neg_spread_lag1"] = -out["spread"].shift(1)
    out["archetype_lag1"] = out["v35_archetype"].shift(1)

    rec = out["rec"].values.astype(float)
    y = np.full(n, np.nan)
    for t in range(n - 12):
        fut = rec[t + 1 : t + 13]
        if np.isfinite(rec[t]) and np.isfinite(fut).all():
            y[t] = 1.0 if (rec[t] == 0 and fut.max() == 1) else 0.0
    out["y"] = y
    prev = np.r_[np.nan, rec[:-1]]
    out["rec_start"] = (rec == 1) & (prev == 0)
    return out


def format_paired_diagnostic(row: pd.Series, country: str = "US") -> str:
    """Format a paired Raw + V3.5 Structural Archetype record (never drops absolute raw numbers)."""
    baa_txt = f" | BAA={row['baa']:.2f}% (Δ6m={row['baa_chg6']:+.2f})" if "baa" in row and np.isfinite(row["baa"]) else ""
    return (
        f"[{country} {row['ym']}] Archetype={row['v35_archetype']} | Stress={row['v35_stress']*100:.1f}% "
        f"(CurveSig={row['v35_curve_sig']*100:.1f}%, CoStress={row['v35_sec_stress']*100:.1f}%) | "
        f"Tension={row['v35_tension']*100:.1f}% | Flips12={int(row['v35_flips12']) if np.isfinite(row['v35_flips12']) else 0}\n"
        f"  Raw Levels : 10Y-3M={row['spread']:+.2f}% (18mMin={row['curve_min18']:+.2f}%) | "
        f"Short={row['short']:.2f}% (Δ12m={row['tight12']:+.2f}%, RealRate={row['real_rate']:+.2f}%, Z={row['real_rate_z']:+.2f}) | "
        f"CPI_YoY={row['cpi_yoy']:.2f}% (vs10yMed={row['infl_up']:+.2f}%){baa_txt}\n"
        f"  Axis Stress: CurveNow={row['mu_curve_now']:.2f}, CurveMin18={row['mu_curve_min18']:.2f}, "
        f"Tight12={row['mu_tight12']:.2f}, RealRateZ={row['mu_real_rate_z']:.2f}, "
        f"InflShock={row['mu_infl_abs_shock']:.2f}, PostInvSteepen={row['mu_post_inv_steepen']:.2f}"
    )
