"""V7 — Khối Tam Tài 4×4×4 (theo PREREGISTRATION_V7.md)."""
import numpy as np
import pandas as pd

from v5.hexagram import SIX_HAO, membership

AXES = {"dia": ["sahm", "indpro_yoy"], "nhan": ["baa_chg6", "cpi_yoy"], "thien": ["curve_min18", "fed_tight12"]}
AXIS_NAMES = list(AXES)
PHASE = {(0, 0): 0, (0, 1): 1, (1, 1): 2, (1, 0): 3}  # Thái âm, Thiếu dương, Thái dương, Thiếu âm
PHASE_NAME = ["Thái âm", "Thiếu dương", "Thái dương", "Thiếu âm"]
_H = {h.col: h for h in SIX_HAO}


def cyc(a, b):
    d = np.abs(np.asarray(a) - np.asarray(b)) % 4
    return np.minimum(d, 4 - d)


def add_cube(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for ax, cols in AXES.items():
        s = np.max(np.column_stack([membership(_H[c], out[c].values.astype(float)) for c in cols]), axis=1)
        s = pd.Series(s, index=out.index)
        L = (s > 0.5).astype(int)
        D = (s - s.shift(6) > 0).astype(int)
        out[f"s_{ax}"] = s
        out[f"p_{ax}"] = [PHASE[(l, d)] for l, d in zip(L, D)]
        out.loc[s.shift(6).isna(), f"p_{ax}"] = np.nan
    P = out[[f"p_{a}" for a in AXIS_NAMES]]
    out["cell"] = np.where(P.notna().all(axis=1), P.fillna(0).values @ np.array([1, 4, 16]), np.nan)
    sp = sum(cyc(out[f"p_{a}"], out[f"p_{a}"].shift(1)) for a in AXIS_NAMES)
    out["cube_speed6"] = pd.Series(sp, index=out.index).rolling(6, min_periods=6).sum()
    # siêu lập phương V5: 6 bit mức
    bits = np.column_stack([(membership(h, out[h.col].values.astype(float)) > 0.5).astype(int) for h in SIX_HAO])
    out["hex6"] = (bits * (1 << np.arange(6))).sum(axis=1)
    return out


def _coords(cell):
    c = int(cell)
    return np.array([c % 4, (c // 4) % 4, c // 16])


CUBE_D = np.array([[cyc(_coords(a), _coords(b)).sum() for b in range(64)] for a in range(64)], dtype=float)
HEX_D = np.array([[bin(a ^ b).count("1") for b in range(64)] for a in range(64)], dtype=float)


def smoothed_risk(cells: np.ndarray, y: np.ndarray, D: np.ndarray, a: float = 5.0) -> np.ndarray:
    """r̂(c) = (Σ K pos + a·p̄) / (Σ K n + a), K = exp(−d)."""
    ok = np.isfinite(cells) & np.isfinite(y)
    c, yy = cells[ok].astype(int), y[ok]
    n = np.bincount(c, minlength=64).astype(float)
    pos = np.bincount(c, weights=yy, minlength=64)
    K = np.exp(-D)
    pbar = yy.mean()
    return (K @ pos + a * pbar) / (K @ n + a)
