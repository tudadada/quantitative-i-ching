"""US Real-Economy Macro Leading Engine (FRED monthly indicators + post-inversion awareness)."""

import os
from typing import Dict, List
import numpy as np
import pandas as pd

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, PolarityMode

DEFAULT_MACRO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "macro")
LEAD_COLS: List[str] = ["T10Y2Y", "fed_tight12", "cpi_yoy", "baa_chg6"]


def _load_fred_monthly(data_dir: str, name: str) -> pd.DataFrame:
    df = pd.read_csv(os.path.join(data_dir, f"{name}.csv"))
    df.columns = ["date", "val"]
    df["val"] = pd.to_numeric(df["val"], errors="coerce")
    df["ym"] = df["date"].str.slice(0, 7)
    df = df.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean()
    return df.rename(columns={"val": name})


def load_macro_dataframe(data_dir: str = DEFAULT_MACRO_DIR) -> pd.DataFrame:
    """Load and merge FRED monthly series, computing strictly causal YoY and change features."""
    m = _load_fred_monthly(data_dir, "USREC")
    for s in ["T10Y2Y", "UNRATE", "INDPRO", "CPIAUCSL", "FEDFUNDS", "BAA10YM"]:
        m = m.merge(_load_fred_monthly(data_dir, s), on="ym", how="inner")
    m = m.sort_values("ym").reset_index(drop=True)

    m["indpro_yoy"] = m["INDPRO"].pct_change(12) * 100.0
    m["cpi_yoy"] = m["CPIAUCSL"].pct_change(12) * 100.0
    m["unrate_sahm"] = m["UNRATE"] - m["UNRATE"].rolling(12).min()
    m["fed_tight12"] = m["FEDFUNDS"].diff(12)
    m["baa_chg6"] = m["BAA10YM"].diff(6)

    # Post-inversion & re-steepening awareness (solves late-cycle curve un-inversion blind spot)
    m["curve_min_18m"] = m["T10Y2Y"].rolling(18, min_periods=1).min()
    m["post_inversion_watch"] = (m["curve_min_18m"] < 0.0) & (m["T10Y2Y"] >= -0.05) & (m["T10Y2Y"] <= 0.80)

    return m.dropna(subset=["indpro_yoy", "cpi_yoy", "fed_tight12", "baa_chg6"]).reset_index(drop=True)


def load_latest_raw_macro(data_dir: str = DEFAULT_MACRO_DIR) -> Dict[str, Dict]:
    """Read latest available date/value for each individual FRED series (even beyond inner join)."""
    out: Dict[str, Dict] = {}
    for s in ["T10Y2Y", "UNRATE", "INDPRO", "CPIAUCSL", "FEDFUNDS", "BAA10YM", "USREC"]:
        d = pd.read_csv(os.path.join(data_dir, f"{s}.csv"))
        d.columns = ["date", "val"]
        d["val"] = pd.to_numeric(d["val"], errors="coerce")
        d = d.dropna().reset_index(drop=True)
        entry = {"date": str(d["date"].iloc[-1]), "val": float(d["val"].iloc[-1])}
        if s in ("INDPRO", "CPIAUCSL") and len(d) > 13:
            entry["yoy"] = float((d["val"].iloc[-1] / d["val"].iloc[-13] - 1.0) * 100.0)
        out[s] = entry
    return out


def build_leading_macro_engine() -> FuzzyHypercubeEngine:
    """Create the verified 4-axis Leading Macro Engine using the untouched core engine."""
    return FuzzyHypercubeEngine(
        [
            AxisBounds("T10Y2Y", -0.8, 2.0, 0.5, polarity=PolarityMode.OneSidedLow),
            AxisBounds("FedTight12", 0.0, 4.0, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("CPI_YoY", 1.5, 6.5, 1.0, polarity=PolarityMode.OneSidedHigh),
            AxisBounds("BAA_Chg6", -0.5, 1.5, 0.5, polarity=PolarityMode.OneSidedHigh),
        ],
        CouplingMode.StructuralPriorBlend,
    )


def inspect_latest_macro(data_dir: str = DEFAULT_MACRO_DIR) -> Dict:
    """Evaluate latest monthly macro state and post-inversion watch."""
    m = load_macro_dataframe(data_dir)
    eng = build_leading_macro_engine()
    x = m.iloc[-1][LEAD_COLS].values.astype(float)
    dx = x - m.iloc[-2][LEAD_COLS].values.astype(float)
    res = eng.infer(x, dx, top_k=2)

    raw_latest = load_latest_raw_macro(data_dir)
    last = m.iloc[-1]
    return {
        "month": str(last["ym"]),
        "leading_risk": float(res.system_risk),
        "leading_tension": float(res.internal_tension),
        "axes_delta": [float(v) for v in res.delta[:4]],
        "t10y2y_month_avg": float(last["T10Y2Y"]),
        "t10y2y_latest": float(raw_latest["T10Y2Y"]["val"]),
        "t10y2y_latest_date": str(raw_latest["T10Y2Y"]["date"]),
        "fed_tight12": float(last["fed_tight12"]),
        "fedfunds": float(last["FEDFUNDS"]),
        "cpi_yoy": float(last["cpi_yoy"]),
        "unrate": float(last["UNRATE"]),
        "unrate_sahm": float(last["unrate_sahm"]),
        "indpro_yoy": float(last["indpro_yoy"]),
        "indpro_latest_yoy": float(raw_latest["INDPRO"].get("yoy", last["indpro_yoy"])),
        "baa10ym": float(last["BAA10YM"]),
        "baa_chg6": float(last["baa_chg6"]),
        "usrec": float(last["USREC"]),
        "curve_min_18m": float(last["curve_min_18m"]),
        "post_inversion_watch": bool(last["post_inversion_watch"]),
    }
