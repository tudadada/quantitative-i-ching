"""Chạy toàn bộ đánh giá V5 và ghi kết quả vào results/.

    python run_v5.py
"""

import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from v5.hexagram import SIX_HAO, add_classic_ews, encode_hexagram, load_monthly
from v5.evaluate import (
    EWS_COLS, FEATURES, UNSUP, add_ema, block_bootstrap_auc, block_bootstrap_auc_diff,
    loro_predictions, per_recession, realtime_predictions, summarize,
)

OUT = os.path.join(HERE, "results")
os.makedirs(OUT, exist_ok=True)
ALL = list(FEATURES) + list(UNSUP)


def main() -> None:
    df = add_ema(add_classic_ews(encode_hexagram(load_monthly())))
    print(f"Mẫu: {df['ym'].iloc[0]} → {df['ym'].iloc[-1]} ({len(df)} tháng), "
          f"suy thoái bắt đầu trong mẫu: {', '.join(df.loc[df['rec_start'], 'ym'])}")

    # ---------- H1: chập chờn (flips12) vs chỉ báo kinh điển ----------
    ev = df[df["y"].notna() & (df["in_rec"] == 0)]
    h1 = []
    for col in ["flips12", "n_near", "n_danger", "pressure"] + EWS_COLS:
        e = ev[ev[col].notna()]
        auc, ci = block_bootstrap_auc(e["y"].values.astype(int), e[col].values)
        h1.append({"indicator": col, "AUC_pre_recession_vs_normal": auc, "CI95_lo": ci[0], "CI95_hi": ci[1], "n": len(e)})
    h1 = pd.DataFrame(h1)
    h1.to_csv(os.path.join(OUT, "h1_flickering.csv"), index=False)
    print("\n=== H1: Chỉ báo không nhãn — phân biệt 12 tháng trước suy thoái vs bình thường (toàn mẫu) ===")
    print(h1.round(3).to_string(index=False))

    # ---------- P1: thời gian thực giả lập ----------
    rt = realtime_predictions(df)
    rt.to_csv(os.path.join(OUT, "p1_realtime_predictions.csv"), index=False)
    s1 = summarize(rt, ALL)
    s1.to_csv(os.path.join(OUT, "p1_realtime_summary.csv"), index=False)
    pr1 = per_recession(rt, ALL)
    pr1.to_csv(os.path.join(OUT, "p1_realtime_lead_months.csv"), index=False)
    print("\n=== P1: Thời gian thực giả lập (1990→nay, nhãn trễ 24 tháng) ===")
    print(s1.round(3).to_string(index=False))
    print("\nSố tháng báo trước (0 = không báo trong 12 tháng trước đỉnh):")
    print(pr1.to_string(index=False))

    # H2: M2 vs B1 — toàn bộ và bỏ COVID
    e = rt[rt["y"].notna() & (rt["in_rec"] == 0) & rt["p_M2_YC_plus_Hex"].notna() & rt["p_B1_YieldCurve"].notna()]
    h2_rows = []
    for lbl, sub in [("all", e), ("excl_2020", e[(e["ym"] < "2019-01") | (e["ym"] > "2020-12")])]:
        d, p, ci = block_bootstrap_auc_diff(sub["y"].values.astype(int), sub["p_M2_YC_plus_Hex"].values, sub["p_B1_YieldCurve"].values)
        h2_rows.append({"sample": lbl, "dAUC_M2_minus_B1": d, "p_one_sided": p, "CI95_lo": ci[0], "CI95_hi": ci[1]})
        for other in ["B3_EMA_Logit", "B4_HistGB", "M1_HexOnly"]:
            sub2 = sub[sub[f"p_{other}"].notna()]
            d2, p2, ci2 = block_bootstrap_auc_diff(sub2["y"].values.astype(int), sub2[f"p_{other}"].values, sub2["p_B1_YieldCurve"].values)
            h2_rows.append({"sample": lbl, "dAUC_M2_minus_B1": np.nan, "p_one_sided": p2, "CI95_lo": ci2[0], "CI95_hi": ci2[1],
                            "note": f"{other} − B1: dAUC={d2:+.3f}"})
    h2 = pd.DataFrame(h2_rows)
    h2.to_csv(os.path.join(OUT, "h2_value_added.csv"), index=False)
    print("\n=== H2: Giá trị cộng thêm so với đường cong lợi suất (P1, bootstrap khối 24 tháng) ===")
    print(h2.round(3).to_string(index=False))

    # ---------- P2: LORO ----------
    lo = loro_predictions(df)
    lo.to_csv(os.path.join(OUT, "p2_loro_predictions.csv"), index=False)
    s2 = summarize(lo[lo["block"] != ""], ALL)
    s2.to_csv(os.path.join(OUT, "p2_loro_summary.csv"), index=False)
    pr2 = per_recession(lo, ALL)
    pr2.to_csv(os.path.join(OUT, "p2_loro_lead_months.csv"), index=False)
    print("\n=== P2: Bỏ ra từng cuộc suy thoái (LORO) ===")
    print(s2.round(3).to_string(index=False))
    print("\nSố tháng báo trước:")
    print(pr2.to_string(index=False))

    # ---------- Trạng thái mới nhất (bản đọc cho người/LLM) ----------
    last = df.iloc[-1]
    lines = [f"Tháng dữ liệu: {last['ym']} (đặc trưng dùng số liệu tới tháng trước)",
             f"Quẻ #{int(last['hexagram'])} | hào nguy hiểm: {int(last['n_danger'])}/6 | hào động: {int(last['n_near'])} | đổi hào 12 tháng: {int(last['flips12'])}"]
    for i, h in enumerate(SIX_HAO, 1):
        lines.append(f"  Hào {i} {h.name:<28} giá trị={last[h.col]:+.2f}  μ={last[f'mu{i}']:.2f}  {'⚊ nguy hiểm' if last[f'bit{i}'] else '⚋ an toàn'}")
    lines.append(f"Hào động: {last['moving_lines'] or 'không có'}")
    rpt = "\n".join(lines)
    with open(os.path.join(OUT, "latest_state.txt"), "w", encoding="utf-8") as f:
        f.write(rpt + "\n")
    print("\n=== Trạng thái mới nhất ===\n" + rpt)
    df.to_csv(os.path.join(OUT, "hexagram_series.csv"), index=False)


if __name__ == "__main__":
    main()
