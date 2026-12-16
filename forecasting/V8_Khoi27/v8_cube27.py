"""V8 — Khối 3×3×3, tọa độ −1/0/+1, gom trục theo tương quan nhỏ nhất (theo PREREGISTRATION_V8.md)."""
import numpy as np
import pandas as pd

from v5.hexagram import SIX_HAO, HAO_COLS, membership
from explore_pairings import pairings

_H = {h.col: h for h in SIX_HAO}
ALL_PAIRINGS = list(pairings(list(HAO_COLS)))
COORDS = np.array([[x, y, z] for z in (-1, 0, 1) for y in (-1, 0, 1) for x in (-1, 0, 1)])
D27 = np.abs(COORDS[:, None, :] - COORDS[None, :, :]).sum(axis=2).astype(float)


def choose_pairing(df: pd.DataFrame, rows) -> list:
    """Cách ghép có tổng |tương quan| trong cặp nhỏ nhất — chỉ dùng đặc trưng của các hàng cho phép (không nhãn)."""
    C = df.loc[rows, HAO_COLS].dropna().corr().abs()
    return min(ALL_PAIRINGS, key=lambda P: sum(C.loc[a, b] for a, b in P))


def tern(s: np.ndarray) -> np.ndarray:
    return np.where(s < 0.3, -1, np.where(s > 0.7, 1, 0))


def add_c27(df: pd.DataFrame, P: list) -> pd.DataFrame:
    out = df.copy()
    xyz = []
    for a, b in P:
        s = np.maximum(membership(_H[a], out[a].values.astype(float)), membership(_H[b], out[b].values.astype(float)))
        xyz.append(tern(s))
    X = np.column_stack(xyz)
    out["c27"] = ((X[:, 0] + 1) + 3 * (X[:, 1] + 1) + 9 * (X[:, 2] + 1)).astype(int)
    step = np.r_[np.nan, np.abs(np.diff(X, axis=0)).sum(axis=1)]
    out["c27_speed6"] = pd.Series(step, index=out.index).rolling(6, min_periods=6).sum()
    return out


def smoothed_risk27(cells, y, a=5.0):
    ok = np.isfinite(y)
    c, yy = cells[ok].astype(int), y[ok]
    n = np.bincount(c, minlength=27).astype(float)
    pos = np.bincount(c, weights=yy, minlength=27)
    K = np.exp(-D27)
    return (K @ pos + a * yy.mean()) / (K @ n + a)
