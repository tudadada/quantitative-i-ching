"""Kiểm thử NGOÀI MẪU cho radar kinh tế V3: giai đoạn 1955–1977 (4 cuộc suy thoái V3 chưa từng "thấy").

Giữ NGUYÊN mọi ngưỡng của V3 (bounds 4 trục, 0.45, 4.4, 18 tháng) và ngưỡng đối chứng +0.16 đã chọn ở
run_v3_radar_backtest.py — không chỉnh gì sau khi xem dữ liệu 1955–1977.

Vấn đề dữ liệu: T10Y2Y (10 năm − 2 năm) chỉ có từ 1976-06. Trước đó dùng đại diện:
    proxy = a + b × (GS10 − TB3MS)
với a, b ước lượng trên giai đoạn trùng 1976-06 → 2026-10 (chỉ quy đổi đơn vị lãi suất, không dùng nhãn suy thoái).
Luật đối chứng "10Y−3M từng đảo ngược trong 18 tháng" dùng trực tiếp GS10 − TB3MS, không cần quy đổi.

    python run_v3_oos_1953.py
"""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "v3_frozen"))
sys.path.insert(0, HERE)

from macro_leading import LEAD_COLS, build_leading_macro_engine  # noqa: E402  (V3 nguyên văn)
from v5.evaluate import block_bootstrap_auc  # noqa: E402

DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "results")
EVAL_START, EVAL_END = "1955-07", "1977-06"
FIXED_CURVE_THR = 0.16  # ngưỡng đối chứng đã chọn trên 1977–2026, giữ nguyên


def _load(name: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(DATA, f"{name}.csv"))
    d.columns = ["date", "val"]
    d["val"] = pd.to_numeric(d["val"], errors="coerce")
    d["ym"] = d["date"].str.slice(0, 7)
    return d.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})


def build() -> tuple:
    m = _load("USREC")
    for s in ["UNRATE", "INDPRO", "CPIAUCSL", "FEDFUNDS", "BAA10YM", "GS10", "TB3MS"]:
        m = m.merge(_load(s), on="ym", how="inner")
    m = m.merge(_load("T10Y2Y"), on="ym", how="left").sort_values("ym").reset_index(drop=True)
    m["s10y3m"] = m["GS10"] - m["TB3MS"]
    ov = m["T10Y2Y"].notna()
    b, a = np.polyfit(m.loc[ov, "s10y3m"], m.loc[ov, "T10Y2Y"], 1)
    r2 = float(np.corrcoef(m.loc[ov, "s10y3m"], m.loc[ov, "T10Y2Y"])[0, 1] ** 2)
    m["T10Y2Y_used"] = np.where(ov, m["T10Y2Y"], a + b * m["s10y3m"])
    m["curve_is_proxy"] = ~ov

    # Đặc trưng y hệt macro_leading.load_macro_dataframe của V3
    m["indpro_yoy"] = m["INDPRO"].pct_change(12) * 100.0
    m["cpi_yoy"] = m["CPIAUCSL"].pct_change(12) * 100.0
    m["unrate_sahm"] = m["UNRATE"] - m["UNRATE"].rolling(12).min()
    m["fed_tight12"] = m["FEDFUNDS"].diff(12)
    m["baa_chg6"] = m["BAA10YM"].diff(6)
    m["curve_min_18m"] = m["T10Y2Y_used"].rolling(18, min_periods=1).min()
    m["post_inversion_watch"] = (m["curve_min_18m"] < 0.0) & (m["T10Y2Y_used"] >= -0.05) & (m["T10Y2Y_used"] <= 0.80)
    m["T10Y2Y"] = m["T10Y2Y_used"]  # V3 đọc cột tên T10Y2Y
    m = m.dropna(subset=["indpro_yoy", "cpi_yoy", "fed_tight12", "baa_chg6"]).reset_index(drop=True)

    eng = build_leading_macro_engine()
    X = m[LEAD_COLS].values.astype(float)
    risk = np.full(len(m), np.nan)
    for t in range(1, len(m)):
        risk[t] = float(eng.infer(X[t], X[t] - X[t - 1], top_k=1).system_risk)
    m["v3_leading_risk"] = risk
    m["v3_alarm"] = (m["v3_leading_risk"] >= 0.45) | (m["post_inversion_watch"] & (m["UNRATE"] >= 4.4))

    rec = m["USREC"].values.astype(int)
    y = np.full(len(m), np.nan)
    for t in range(len(m) - 12):
        y[t] = 1.0 if (rec[t] == 0 and rec[t + 1: t + 13].max() == 1) else 0.0
    m["y"] = y
    m["rec_start"] = (rec == 1) & (np.r_[0, rec[:-1]] == 0)
    # Trễ 1 tháng (độ trễ công bố) cho mọi luật
    m["A_v3"] = m["v3_alarm"].shift(1)
    m["A_inv18_10y3m"] = (m["s10y3m"].rolling(18, min_periods=1).min() < 0).shift(1)
    m["A_curve_thr"] = (m["T10Y2Y_used"] < FIXED_CURVE_THR).shift(1)
    m["risk_lag1"] = m["v3_leading_risk"].shift(1)
    m["neg_curve_lag1"] = -m["T10Y2Y_used"].shift(1)
    m["neg_10y3m_lag1"] = -m["s10y3m"].shift(1)
    return m, (a, b, r2)


def main() -> None:
    m, (a, b, r2) = build()
    m.to_csv(os.path.join(OUT, "v3_oos_1955_1977_series.csv"), index=False)
    w = m[(m["ym"] >= EVAL_START) & (m["ym"] <= EVAL_END)]
    print(f"Quy đổi: T10Y2Y ≈ {a:+.3f} + {b:.3f}×(GS10−TB3MS), R²={r2:.3f} (giai đoạn trùng 1976–2026)")
    print(f"Cửa sổ ngoài mẫu: {EVAL_START} → {EVAL_END} | suy thoái: {', '.join(w.loc[w['rec_start'], 'ym'])}")

    ev = w[w["y"].notna() & (w["USREC"] == 0)]
    yrs = len(ev) / 12.0
    rows = []
    for name, col in [("Luật cảnh báo V3 (ngưỡng gốc, không chỉnh)", "A_v3"),
                      ("Đối chứng: 10Y−3M từng đảo ngược 18 tháng", "A_inv18_10y3m"),
                      (f"Đối chứng: T10Y2Y < +{FIXED_CURVE_THR:.2f} (ngưỡng cố định từ 1977–2026)", "A_curve_thr")]:
        alarm = ev[col].fillna(False).astype(bool).values
        r = {"rule": name, "false_alarm_months_per_decade": (alarm & (ev["y"].values == 0)).sum() / yrs * 10.0}
        for s in np.where(w["rec_start"].values)[0]:
            idx = w.index[s]
            win = m.loc[max(0, idx - 12): idx - 1, col].fillna(False).astype(bool).values
            hit = np.where(win)[0]
            r[w["ym"].iloc[s]] = int(len(win) - hit[0]) if len(hit) else 0
        rows.append(r)
    tab = pd.DataFrame(rows).set_index("rule")
    tab.to_csv(os.path.join(OUT, "v3_oos_alarm_rule.csv"))
    print("\n=== Số tháng báo trước (0 = không báo) & báo động giả — NGOÀI MẪU ===")
    print(tab.round(1).T.to_string())

    auc_rows = []
    for name, col in [("V3 leading_risk", "risk_lag1"), ("−T10Y2Y (quy đổi)", "neg_curve_lag1"), ("−(GS10−TB3MS)", "neg_10y3m_lag1")]:
        e = ev[ev[col].notna()]
        auc, ci = block_bootstrap_auc(e["y"].values.astype(int), e[col].values)
        auc_rows.append({"indicator": name, "AUC": auc, "CI95_lo": ci[0], "CI95_hi": ci[1], "n": len(e)})
    auc_tab = pd.DataFrame(auc_rows)
    auc_tab.to_csv(os.path.join(OUT, "v3_oos_auc.csv"), index=False)
    print("\n=== AUC ngoài mẫu ===")
    print(auc_tab.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
