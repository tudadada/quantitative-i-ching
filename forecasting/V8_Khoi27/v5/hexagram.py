"""V5 — Mã hóa 6 hào / 64 quẻ cho dữ liệu vĩ mô Mỹ.

Kế thừa:
- V3 (`economic_radar_v3/macro_leading.py`): các biến dẫn dắt (T10Y2Y, fed_tight12, cpi_yoy, baa_chg6),
  phát hiện "hậu đảo ngược" (curve_min_18m), quy tắc Sahm.
- V4 (`fuzzy_hypercube_platform/core/engine_v4.py`): hàm thành viên sigmoid bất đối xứng quanh tâm ngưỡng
  thực (`center`, `scale_low`, `scale_high`), chế độ FixedPhysical (không hiệu chuẩn trượt).
Bỏ đi (theo kết quả đánh giá 2026-11-27): vector đặc trưng 28/84 chiều, ma trận ghép trục, các định lý chưa khớp code.
Mới ở V5: hào động (n_near), chập chờn (flips12), số hào nguy hiểm (n_danger) — có tiền đăng ký trước.
"""

import os
from dataclasses import dataclass
from typing import List
import numpy as np
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


@dataclass(frozen=True)
class Hao:
    name: str
    col: str
    danger_high: bool  # True: giá trị cao = nguy hiểm; False: thấp = nguy hiểm
    center: float
    scale_low: float
    scale_high: float
    steepness: float = 3.0


# Cố định theo PREREGISTRATION.md mục 5 — không chỉnh sau khi xem kết quả.
SIX_HAO: List[Hao] = [
    Hao("Đường cong (min 18 tháng)", "curve_min18", False, 0.0, 0.5, 1.0),
    Hao("Thắt chặt Fed 12 tháng", "fed_tight12", True, 1.5, 1.5, 1.5),
    Hao("Lạm phát CPI YoY", "cpi_yoy", True, 4.0, 2.0, 2.0),
    Hao("Tín dụng BAA Δ6 tháng", "baa_chg6", True, 0.3, 0.4, 0.6),
    Hao("Thất nghiệp (Sahm)", "sahm", True, 0.5, 0.3, 0.5),
    Hao("Sản xuất CN YoY", "indpro_yoy", False, 0.0, 2.0, 3.0),
]
HAO_COLS = [h.col for h in SIX_HAO]


def _load(name: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(DATA_DIR, f"{name}.csv"))
    d.columns = ["date", "val"]
    d["val"] = pd.to_numeric(d["val"], errors="coerce")
    d["ym"] = d["date"].str.slice(0, 7)
    return d.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})


def load_monthly() -> pd.DataFrame:
    """Gộp FRED theo tháng, tính biến thô, nhãn, và trễ đặc trưng 1 tháng (độ trễ công bố)."""
    m = _load("USREC")
    for s in ["T10Y2Y", "UNRATE", "INDPRO", "CPIAUCSL", "FEDFUNDS", "BAA10YM"]:
        m = m.merge(_load(s), on="ym", how="inner")
    m = m.sort_values("ym").reset_index(drop=True)

    u3 = m["UNRATE"].rolling(3).mean()
    raw = pd.DataFrame({"ym": m["ym"], "USREC": m["USREC"]})
    raw["T10Y2Y"] = m["T10Y2Y"]
    raw["curve_min18"] = m["T10Y2Y"].rolling(18, min_periods=18).min()
    raw["fed_tight12"] = m["FEDFUNDS"].diff(12)
    raw["cpi_yoy"] = m["CPIAUCSL"].pct_change(12) * 100.0
    raw["baa_chg6"] = m["BAA10YM"].diff(6)
    raw["sahm"] = u3 - u3.shift(1).rolling(12).min()
    raw["indpro_yoy"] = m["INDPRO"].pct_change(12) * 100.0
    raw["d_unrate"] = m["UNRATE"].diff()
    raw["d_baa"] = m["BAA10YM"].diff()

    feat_cols = [c for c in raw.columns if c not in ("ym", "USREC")]
    out = raw.copy()
    out[feat_cols] = raw[feat_cols].shift(1)  # quyết định ở tháng t chỉ dùng số liệu tới t-1

    rec = m["USREC"].values.astype(int)
    n = len(rec)
    y = np.full(n, np.nan)
    for t in range(n - 12):
        y[t] = 1.0 if (rec[t] == 0 and rec[t + 1 : t + 13].max() == 1) else 0.0
    out["y"] = y
    out["in_rec"] = rec
    # Thời điểm bắt đầu các cuộc suy thoái (đỉnh chu kỳ: tháng đầu USREC=1)
    out["rec_start"] = (rec == 1) & (np.r_[0, rec[:-1]] == 0)
    return out.dropna(subset=HAO_COLS + ["T10Y2Y"]).reset_index(drop=True)


def membership(h: Hao, x: np.ndarray) -> np.ndarray:
    """μ ∈ (0,1), μ cao = nguy hiểm. Sigmoid bất đối xứng kế thừa V4 (FixedPhysical)."""
    diff = x - h.center
    phi = np.where(diff < 0, diff / h.scale_low, diff / h.scale_high)
    mu = 1.0 / (1.0 + np.exp(-np.clip(h.steepness * phi, -30, 30)))
    return mu if h.danger_high else 1.0 - mu


def encode_hexagram(df: pd.DataFrame) -> pd.DataFrame:
    """Thêm μ, hào (bit), mã quẻ 0..63, hào động, chập chờn, áp lực."""
    out = df.copy()
    mus = np.column_stack([membership(h, df[h.col].values.astype(float)) for h in SIX_HAO])
    bits = (mus > 0.5).astype(int)
    for i in range(6):
        out[f"mu{i+1}"] = mus[:, i]
        out[f"bit{i+1}"] = bits[:, i]
    out["hexagram"] = (bits * (1 << np.arange(6))).sum(axis=1)
    out["n_danger"] = bits.sum(axis=1)
    out["n_near"] = ((mus > 0.3) & (mus < 0.7)).sum(axis=1)
    flips = np.r_[[0], np.abs(np.diff(bits, axis=0)).sum(axis=1)]
    out["flips12"] = pd.Series(flips).rolling(12, min_periods=1).sum().values
    out["pressure"] = mus.mean(axis=1)
    out["moving_lines"] = [
        ", ".join(SIX_HAO[i].name for i in range(6) if 0.3 < mus[t, i] < 0.7) for t in range(len(mus))
    ]
    return out


def add_classic_ews(df: pd.DataFrame, win: int = 24) -> pd.DataFrame:
    """Chỉ báo cảnh báo sớm kinh điển (critical slowing down): độ lệch chuẩn & AR1 trượt."""
    out = df.copy()
    for c in ["d_unrate", "d_baa"]:
        s = out[c]
        out[f"{c}_sd{win}"] = s.rolling(win, min_periods=win).std()
        out[f"{c}_ar1_{win}"] = s.rolling(win, min_periods=win).apply(
            lambda a: np.corrcoef(a[:-1], a[1:])[0, 1] if np.std(a) > 1e-12 else 0.0, raw=True
        )
    return out
