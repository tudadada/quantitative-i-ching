"""V5 — Mô hình so sánh và giao thức đánh giá (theo PREREGISTRATION.md mục 7–9)."""

from typing import Callable, Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .hexagram import HAO_COLS

EMA_COLS = [f"ema_{c}" for c in HAO_COLS]
EWS_COLS = ["d_unrate_sd24", "d_unrate_ar1_24", "d_baa_sd24", "d_baa_ar1_24"]
MU_COLS = [f"mu{i}" for i in range(1, 7)]

FEATURES: Dict[str, List[str]] = {
    "B1_YieldCurve": ["T10Y2Y", "curve_min18"],
    "B3_EMA_Logit": EMA_COLS,
    "B4_HistGB": HAO_COLS + ["T10Y2Y"],
    "B5_ClassicEWS": EWS_COLS,
    "M1_HexOnly": MU_COLS + ["n_danger", "n_near", "flips12"],
    "M2_YC_plus_Hex": ["T10Y2Y", "curve_min18", "n_danger", "n_near", "flips12"],
}
UNSUP: Dict[str, str] = {"B2_Sahm": "sahm", "M0_HexPressure": "pressure"}


def add_ema(df: pd.DataFrame, alpha: float = 0.5) -> pd.DataFrame:
    out = df.copy()
    for c in HAO_COLS:
        out[f"ema_{c}"] = out[c].ewm(alpha=alpha, adjust=False).mean()
    return out


def _make(name: str):
    if name == "B4_HistGB":
        return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05, class_weight="balanced", random_state=42)
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000))


def _threshold_at_fpr(p_tr: np.ndarray, y_tr: np.ndarray, fpr: float = 0.10) -> float:
    neg = p_tr[y_tr == 0]
    return float(np.quantile(neg, 1.0 - fpr)) if len(neg) else 0.5


def realtime_predictions(df: pd.DataFrame, start_ym: str = "1990-01", label_lag: int = 24, refit: int = 12) -> pd.DataFrame:
    """P1: dự báo thời gian thực giả lập — chỉ dùng nhãn đã biết (s <= t - label_lag)."""
    ev = df.index[(df["ym"] >= start_ym)].tolist()
    preds = {k: np.full(len(df), np.nan) for k in list(FEATURES) + list(UNSUP)}
    thr = {k: np.full(len(df), np.nan) for k in preds}
    models: Dict[str, object] = {}
    last_fit = -10 ** 9
    for t in ev:
        if t - last_fit >= refit:
            last_fit = t
            tr = df.index[(df.index <= t - label_lag) & df["y"].notna() & (df["in_rec"] == 0)]
            ytr = df.loc[tr, "y"].values.astype(int)
            for k, cols in FEATURES.items():
                ok = df.loc[tr, cols].notna().all(axis=1).values
                m = _make(k).fit(df.loc[tr, cols].values[ok], ytr[ok])
                models[k] = (m, _threshold_at_fpr(m.predict_proba(df.loc[tr, cols].values[ok])[:, 1], ytr[ok]))
            for k, col in UNSUP.items():
                models[k] = (None, _threshold_at_fpr(df.loc[tr, col].values, ytr))
        for k, cols in FEATURES.items():
            row = df.loc[[t], cols].values
            if np.isfinite(row).all():
                preds[k][t] = models[k][0].predict_proba(row)[0, 1]
            thr[k][t] = models[k][1]
        for k, col in UNSUP.items():
            preds[k][t] = df.loc[t, col]
            thr[k][t] = models[k][1]
    out = df[["ym", "y", "in_rec", "rec_start"]].copy()
    for k in preds:
        out[f"p_{k}"] = preds[k]
        out[f"thr_{k}"] = thr[k]
    return out


def recession_blocks(df: pd.DataFrame) -> List[Tuple[str, int, int]]:
    """Khối LORO: [đỉnh-24, đáy+6]; gộp các cuộc chồng lấn (1980 & 1981-82)."""
    rec = df["in_rec"].values
    starts = np.where(df["rec_start"].values)[0]
    blocks = []
    for s in starts:
        e = s
        while e + 1 < len(rec) and rec[e + 1] == 1:
            e += 1
        lo, hi = max(0, s - 24), min(len(df) - 1, e + 6)
        if blocks and lo <= blocks[-1][2]:
            name, plo, _ = blocks[-1]
            blocks[-1] = (name + "+" + df["ym"].iloc[s][:4], plo, hi)
        else:
            blocks.append((df["ym"].iloc[s][:4], lo, hi))
    return blocks


def loro_predictions(df: pd.DataFrame, buffer: int = 12) -> pd.DataFrame:
    """P2: bỏ ra từng cuộc suy thoái."""
    out = df[["ym", "y", "in_rec", "rec_start"]].copy()
    for k in list(FEATURES) + list(UNSUP):
        out[f"p_{k}"] = np.nan
        out[f"thr_{k}"] = np.nan
    out["block"] = ""
    valid = df["y"].notna() & (df["in_rec"] == 0)
    for name, lo, hi in recession_blocks(df):
        te = np.arange(lo, hi + 1)
        out.loc[te, "block"] = name
        mask_tr = valid.copy()
        mask_tr.iloc[max(0, lo - buffer) : hi + buffer + 1] = False
        tr = df.index[mask_tr]
        ytr = df.loc[tr, "y"].values.astype(int)
        for k, cols in FEATURES.items():
            ok = df.loc[tr, cols].notna().all(axis=1).values
            m = _make(k).fit(df.loc[tr, cols].values[ok], ytr[ok])
            th = _threshold_at_fpr(m.predict_proba(df.loc[tr, cols].values[ok])[:, 1], ytr[ok])
            Xte = df.loc[te, cols].values
            fin = np.isfinite(Xte).all(axis=1)
            p = np.full(len(te), np.nan)
            p[fin] = m.predict_proba(Xte[fin])[:, 1]
            out.loc[te, f"p_{k}"] = p
            out.loc[te, f"thr_{k}"] = th
        for k, col in UNSUP.items():
            out.loc[te, f"p_{k}"] = df.loc[te, col].values
            out.loc[te, f"thr_{k}"] = _threshold_at_fpr(df.loc[tr, col].values, ytr)
    return out


def summarize(pred: pd.DataFrame, models: List[str]) -> pd.DataFrame:
    ev = pred[pred["y"].notna() & (pred["in_rec"] == 0)]
    rows = []
    years = len(ev) / 12.0
    for k in models:
        e = ev[ev[f"p_{k}"].notna()]
        y, p = e["y"].values.astype(int), e[f"p_{k}"].values
        alarm = p >= e[f"thr_{k}"].values
        fa = int((alarm & (y == 0)).sum())
        row = {"model": k, "AUC": roc_auc_score(y, p), "months_eval": len(e),
               "false_alarm_months_per_decade": fa / max(years, 1e-9) * 10.0}
        if not k.startswith(("B2", "M0")):
            row["Brier"] = brier_score_loss(y, np.clip(p, 0, 1))
        rows.append(row)
    return pd.DataFrame(rows)


def per_recession(pred: pd.DataFrame, models: List[str]) -> pd.DataFrame:
    """Với mỗi cuộc suy thoái trong vùng đánh giá: báo trước bao nhiêu tháng (lần đầu vượt ngưỡng trong 12 tháng trước đỉnh)."""
    rows = []
    starts = np.where(pred["rec_start"].values)[0]
    for s in starts:
        win = pred.iloc[max(0, s - 12) : s]
        if win[[f"p_{k}" for k in models]].isna().all().all():
            continue
        row = {"recession_start": pred["ym"].iloc[s]}
        for k in models:
            p, th = win[f"p_{k}"].values, win[f"thr_{k}"].values
            hit = np.where(np.isfinite(p) & (p >= th))[0]
            row[k] = int(12 - hit[0]) if len(hit) else 0  # 0 = không báo trước
        rows.append(row)
    return pd.DataFrame(rows)


def block_bootstrap_auc_diff(y: np.ndarray, pa: np.ndarray, pb: np.ndarray, block: int = 24, n_boot: int = 2000, seed: int = 7):
    rng = np.random.default_rng(seed)
    n = len(y)
    obs = roc_auc_score(y, pa) - roc_auc_score(y, pb)
    diffs = []
    nb = int(np.ceil(n / block))
    for _ in range(n_boot):
        idx = np.concatenate([(np.arange(s, s + block) % n) for s in rng.integers(0, n, nb)])[:n]
        yy = y[idx]
        if yy.min() == yy.max():
            continue
        diffs.append(roc_auc_score(yy, pa[idx]) - roc_auc_score(yy, pb[idx]))
    diffs = np.array(diffs)
    return obs, float(np.mean(diffs <= 0)), (float(np.quantile(diffs, 0.025)), float(np.quantile(diffs, 0.975)))


def block_bootstrap_auc(y: np.ndarray, s: np.ndarray, block: int = 24, n_boot: int = 2000, seed: int = 11):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    vals = []
    for _ in range(n_boot):
        idx = np.concatenate([(np.arange(st, st + block) % n) for st in rng.integers(0, n, nb)])[:n]
        if y[idx].min() == y[idx].max():
            continue
        vals.append(roc_auc_score(y[idx], s[idx]))
    return roc_auc_score(y, s), (float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975)))
