"""Kiểm thử lịch sử cho radar kinh tế V3 gốc (tầng vĩ mô của economic_radar_v3).

Chạy lõi V3 NGUYÊN VĂN (bản sao trong v3_frozen/, đối chiếu MD5 trong v3_frozen/README_FROZEN.md)
trên từng tháng 1977–2026, rồi đo nó báo trước suy thoái tốt đến đâu.

    python run_v3_radar_backtest.py

Đo hai thứ của V3:
  1. `leading_risk` — điểm rủi ro dẫn dắt 0..1 của động cơ 4 trục (T10Y2Y, fed_tight12, cpi_yoy, baa_chg6).
  2. Luật cảnh báo vĩ mô của V3 (economic_lexicon.py): `leading_risk >= 0.45` HOẶC
     (`post_inversion_watch` VÀ `UNRATE >= 4.4`)  → "MACRO_EARLY_WARNING".
Tầng thị trường hàng ngày của V3 chỉ có dữ liệu từ 2016 (1 cuộc suy thoái) nên không kiểm thử được.
"""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "v3_frozen"))
sys.path.insert(0, HERE)

from macro_leading import LEAD_COLS, build_leading_macro_engine, load_macro_dataframe  # noqa: E402  (V3 nguyên văn)
from v5.evaluate import block_bootstrap_auc  # noqa: E402

OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)


def run_v3_series() -> pd.DataFrame:
    m = load_macro_dataframe(os.path.join(HERE, "data"))
    eng = build_leading_macro_engine()
    risk = np.full(len(m), np.nan)
    X = m[LEAD_COLS].values.astype(float)
    for t in range(1, len(m)):
        res = eng.infer(X[t], X[t] - X[t - 1], top_k=1)
        risk[t] = float(res.system_risk)
    m["v3_leading_risk"] = risk
    m["v3_alarm"] = (m["v3_leading_risk"] >= 0.45) | (m["post_inversion_watch"] & (m["UNRATE"] >= 4.4))
    rec = m["USREC"].values.astype(int)
    y = np.full(len(m), np.nan)
    for t in range(len(m) - 12):
        y[t] = 1.0 if (rec[t] == 0 and rec[t + 1 : t + 13].max() == 1) else 0.0
    m["y"] = y
    m["rec_start"] = (rec == 1) & (np.r_[0, rec[:-1]] == 0)
    # Bản "thực tế": quyết định ở tháng t chỉ có số liệu tới t-1 (độ trễ công bố)
    for c in ["v3_leading_risk", "v3_alarm", "T10Y2Y"]:
        m[f"{c}_lag1"] = m[c].shift(1)
    return m


def lead_and_false_alarms(df: pd.DataFrame, alarm_col: str) -> dict:
    ev = df[df["y"].notna() & (df["USREC"] == 0)]
    alarm = ev[alarm_col].fillna(False).astype(bool).values
    y = ev["y"].values.astype(int)
    years = len(ev) / 12.0
    out = {"false_alarm_months_per_decade": float((alarm & (y == 0)).sum() / years * 10.0),
           "alarm_share_of_normal_months": float(alarm[y == 0].mean())}
    for s in np.where(df["rec_start"].values)[0]:
        win = df.iloc[max(0, s - 12): s]
        hit = np.where(win[alarm_col].fillna(False).astype(bool).values)[0]
        out[df["ym"].iloc[s]] = int(12 - hit[0]) if len(hit) else 0
    return out


def main() -> None:
    df = run_v3_series()
    df.to_csv(os.path.join(OUT, "v3_radar_series.csv"), index=False)
    print(f"Mẫu: {df['ym'].iloc[1]} → {df['ym'].iloc[-1]} | suy thoái: {', '.join(df.loc[df['rec_start'], 'ym'])}")

    rows = []
    for window, start in [("Toàn mẫu", "0000"), ("1990→nay", "1990-01")]:
        ev = df[df["y"].notna() & (df["USREC"] == 0) & (df["ym"] >= start)]
        for name, col, sign in [
            ("V3 leading_risk (cùng tháng, như bản gốc)", "v3_leading_risk", 1),
            ("V3 leading_risk (trễ 1 tháng, thực tế)", "v3_leading_risk_lag1", 1),
            ("Chỉ T10Y2Y đảo dấu (trễ 1 tháng)", "T10Y2Y_lag1", -1),
        ]:
            e = ev[ev[col].notna()]
            auc, ci = block_bootstrap_auc(e["y"].values.astype(int), sign * e[col].values)
            rows.append({"window": window, "indicator": name, "AUC": auc, "CI95_lo": ci[0], "CI95_hi": ci[1], "n": len(e)})
    auc_tab = pd.DataFrame(rows)

    # So với các mô hình V5 trong cùng cửa sổ thời gian thực (1990→nay), nếu đã chạy run_v5.py
    p1_path = os.path.join(OUT, "p1_realtime_predictions.csv")
    if os.path.exists(p1_path):
        p1 = pd.read_csv(p1_path)
        mrg = df[["ym", "v3_leading_risk_lag1"]].merge(p1, on="ym")
        mrg = mrg[mrg["y"].notna() & (mrg["in_rec"] == 0)]
        for k in ["B1_YieldCurve", "M1_HexOnly", "M2_YC_plus_Hex"]:
            e = mrg[mrg[f"p_{k}"].notna()]
            auc_tab.loc[len(auc_tab)] = {"window": "1990→nay", "indicator": f"V5 {k} (thời gian thực)",
                                         "AUC": roc_auc_score(e["y"].astype(int), e[f"p_{k}"]), "CI95_lo": np.nan, "CI95_hi": np.nan, "n": len(e)}
    auc_tab.to_csv(os.path.join(OUT, "v3_radar_auc.csv"), index=False)
    print("\n=== AUC: phân biệt 12 tháng trước suy thoái vs tháng bình thường ===")
    print(auc_tab.round(3).to_string(index=False))

    # Luật đối chứng đơn giản nhất: "đường cong 10Y-2Y từng đảo ngược trong 18 tháng qua" (trễ 1 tháng)
    df["curve_inverted18_lag1"] = (df["curve_min_18m"] < 0.0).shift(1)
    # Đối chứng cùng mức báo động giả: T10Y2Y dưới ngưỡng q, q chọn để tỉ lệ báo động ở tháng bình thường bằng V3
    ev_all = df[df["y"].notna() & (df["USREC"] == 0)]
    share = ev_all.loc[ev_all["y"] == 0, "v3_alarm_lag1"].fillna(False).astype(bool).mean()
    q = float(np.nanquantile(ev_all.loc[ev_all["y"] == 0, "T10Y2Y_lag1"], share))
    df["curve_below_q_lag1"] = df["T10Y2Y_lag1"] < q
    al = []
    for name, col in [("Luật cảnh báo V3 (cùng tháng)", "v3_alarm"), ("Luật cảnh báo V3 (trễ 1 tháng)", "v3_alarm_lag1"),
                      ("Đối chứng: từng đảo ngược trong 18 tháng", "curve_inverted18_lag1"),
                      (f"Đối chứng: T10Y2Y < {q:+.2f} (cùng mức báo động giả)", "curve_below_q_lag1")]:
        r = lead_and_false_alarms(df, col)
        r["rule"] = name
        al.append(r)
    al = pd.DataFrame(al).set_index("rule")
    al.to_csv(os.path.join(OUT, "v3_radar_alarm_rule.csv"))
    print("\n=== Luật 'MACRO_EARLY_WARNING' của V3: số tháng báo trước mỗi cuộc suy thoái & báo động giả ===")
    print(al.round(3).T.to_string())

    # Trạng thái báo động hiện tại
    last = df.iloc[-1]
    print(f"\nTháng {last['ym']}: leading_risk = {last['v3_leading_risk']:.3f} | luật cảnh báo V3 = {'BẬT' if last['v3_alarm'] else 'TẮT'}")


if __name__ == "__main__":
    main()
