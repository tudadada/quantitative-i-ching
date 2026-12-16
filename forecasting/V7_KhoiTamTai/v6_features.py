"""V6 — L12 (không Kinh Dịch), I1 "biến từ dưới lên", I2 "quẻ biến thực nghiệm". Theo PREREGISTRATION_V6.md."""

import os
import numpy as np
import pandas as pd

from v5.hexagram import SIX_HAO, HAO_COLS, membership

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
L12_COLS = [f"mu_{c}" for c in HAO_COLS] + [f"v_{c}" for c in HAO_COLS]
I1_COLS = ["C_bot", "dC_bot6", "D_dis"]
I2_COLS = ["hit12", "en6"]


def _load(name):
    d = pd.read_csv(os.path.join(DATA, f"{name}.csv"))
    d.columns = ["date", name]
    d["ym"] = d["date"].str[:7]
    d[name] = pd.to_numeric(d[name], errors="coerce")
    return d.groupby("ym", as_index=False)[name].mean()


def load_monthly(curve: str = "long") -> pd.DataFrame:
    """curve='long': GS10−TB3MS (từ 1950s); curve='v5': T10Y2Y như V5."""
    names = ["USREC", "UNRATE", "INDPRO", "CPIAUCSL", "FEDFUNDS", "BAA10YM"] + (["GS10", "TB3MS"] if curve == "long" else ["T10Y2Y"])
    m = _load(names[0])
    for s in names[1:]:
        m = m.merge(_load(s), on="ym", how="inner")
    m = m.sort_values("ym").reset_index(drop=True)
    spread = (m["GS10"] - m["TB3MS"]) if curve == "long" else m["T10Y2Y"]
    u3 = m["UNRATE"].rolling(3).mean()
    raw = pd.DataFrame({"ym": m["ym"]})
    raw["spread"] = spread
    raw["curve_min18"] = spread.rolling(18, min_periods=18).min()
    raw["fed_tight12"] = m["FEDFUNDS"].diff(12)
    raw["cpi_yoy"] = m["CPIAUCSL"].pct_change(12) * 100.0
    raw["baa_chg6"] = m["BAA10YM"].diff(6)
    raw["sahm"] = u3 - u3.shift(1).rolling(12).min()
    raw["indpro_yoy"] = m["INDPRO"].pct_change(12) * 100.0
    fc = [c for c in raw.columns if c != "ym"]
    out = raw.copy()
    out[fc] = raw[fc].shift(1)
    rec = m["USREC"].values.astype(int)
    n = len(rec)
    y = np.full(n, np.nan)
    for t in range(n - 12):
        y[t] = 1.0 if (rec[t] == 0 and rec[t + 1: t + 13].max() == 1) else 0.0
    out["y"], out["in_rec"] = y, rec
    out["rec_start"] = (rec == 1) & (np.r_[0, rec[:-1]] == 0)
    return out.dropna(subset=HAO_COLS + ["spread"]).reset_index(drop=True)


def add_l12(df: pd.DataFrame, alpha: float = 0.3) -> pd.DataFrame:
    out = df.copy()
    for h in SIX_HAO:
        xe = out[h.col].ewm(alpha=alpha, adjust=False).mean()
        out[f"mu_{h.col}"] = membership(h, xe.values.astype(float))
        out[f"v_{h.col}"] = xe.diff() / h.scale_high
    return out


def add_i1(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    mu = out[[f"mu_{c}" for c in HAO_COLS]].values
    cum = np.cumprod(mu, axis=1)
    out["C_bot"] = cum.mean(axis=1)
    out["dC_bot6"] = out["C_bot"].diff(6)
    off = np.cumprod(1 - mu, axis=1)  # off[:, k] = Π_{i<=k}(1-μ_i)
    out["D_dis"] = np.mean([mu[:, k] * off[:, k - 1] for k in range(1, 6)], axis=0)
    return out


def _prior() -> np.ndarray:
    P = np.zeros((64, 64))
    for a in range(64):
        P[a, a] = 0.70
        for i in range(6):
            P[a, a ^ (1 << i)] = 0.05
    return P


_DANGER = np.array([bin(a).count("1") >= 3 for a in range(64)])
_NB = np.array([bin(a).count("1") for a in range(64)], dtype=float)


def hit_prob(P: np.ndarray, steps: int = 12) -> np.ndarray:
    """h[a] = P(chạm D trong ≤ steps bước | xuất phát a)."""
    h = _DANGER.astype(float)
    for _ in range(steps):
        h = np.where(_DANGER, 1.0, P @ h)
    return h


def add_i2(df: pd.DataFrame, alpha: float = 6.0) -> pd.DataFrame:
    out = df.copy()
    mu = out[[f"mu_{c}" for c in HAO_COLS]].values
    hexa = ((mu > 0.5).astype(int) * (1 << np.arange(6))).sum(axis=1)
    out["hex_l12"] = hexa
    N = np.zeros((64, 64))
    pri = _prior()
    hit, en = np.full(len(out), np.nan), np.full(len(out), np.nan)
    for t in range(len(out)):
        if t > 0:
            N[hexa[t - 1], hexa[t]] += 1  # lần chuyển t−1→t đã quan sát được tại t
        P = (N + alpha * pri) / (N.sum(axis=1, keepdims=True) + alpha)
        hit[t] = hit_prob(P)[hexa[t]]
        v = np.zeros(64)
        v[hexa[t]] = 1.0
        for _ in range(6):
            v = v @ P
        en[t] = v @ _NB
    out["hit12"], out["en6"] = hit, en
    return out


def build(curve: str = "long") -> pd.DataFrame:
    return add_i2(add_i1(add_l12(load_monthly(curve))))
