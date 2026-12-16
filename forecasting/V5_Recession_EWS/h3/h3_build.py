"""Dựng bộ thử nghiệm H3 (theo PREREGISTRATION_H3.md).

Tạo:
  h3/cases/answer_key.json          đáp án đúng (KHÔNG đưa cho người đọc)
  h3/cases/assignment.json          người đọc k ↔ tình huống ↔ điều kiện
  h3/prompts/reader_{k}.md          toàn bộ đề cho người đọc k (đã xáo trộn), kèm khuôn trả lời JSON
  h3/prompts/reader_{k}/case_*.txt  từng đề riêng (nếu muốn hỏi mỗi đề trong một phiên mới)

    python h3/h3_build.py
"""

import json
import os
import sys
import numpy as np
import pandas as pd

H3 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H3)
sys.path.insert(0, ROOT)
from v5.hexagram import SIX_HAO, encode_hexagram, load_monthly  # noqa: E402

SEED = 2026
N_READERS = 3
CONDS = ["R", "PR", "PV"]
RAW_SERIES = ["T10Y2Y", "FEDFUNDS", "CPIAUCSL", "BAA10YM", "UNRATE", "INDPRO"]
RAW_LABEL = {
    "T10Y2Y": "Chênh lệch 10Y−2Y (%)", "FEDFUNDS": "Lãi suất Fed (%)", "CPIAUCSL": "Chỉ số giá CPI",
    "BAA10YM": "Chênh lệch BAA−10Y (%)", "UNRATE": "Thất nghiệp (%)", "INDPRO": "Chỉ số sản xuất CN",
}


def _raw_monthly() -> pd.DataFrame:
    out = None
    for s in RAW_SERIES + ["USREC"]:
        d = pd.read_csv(os.path.join(ROOT, "data", f"{s}.csv"))
        d.columns = ["date", "val"]
        d["val"] = pd.to_numeric(d["val"], errors="coerce")
        d["ym"] = d["date"].str.slice(0, 7)
        d = d.dropna().groupby("ym", as_index=False)["val"].mean().rename(columns={"val": s})
        out = d if out is None else out.merge(d, on="ym", how="inner")
    return out.sort_values("ym").reset_index(drop=True)


def ground_truth(raw: pd.DataFrame, i: int) -> dict:
    """Đáp án tính từ số thô, quyết định ở tháng i chỉ thấy tới tháng i−1 (luật cố định, không dùng V3)."""
    j = i - 1
    r = raw
    u3 = r["UNRATE"].rolling(3).mean()
    yes = lambda b: "có" if bool(b) else "không"  # noqa: E731
    R = lambda v: round(float(v), 10)  # noqa: E731  khử nhiễu dấu phẩy động khi so ngưỡng (sửa 2026-11-27)
    return {
        "A1": yes(R(r["T10Y2Y"].iloc[j - 17: j + 1].min()) < 0.0),
        "A2": yes(R((r["CPIAUCSL"].iloc[j] / r["CPIAUCSL"].iloc[j - 12] - 1) * 100) > 4.0),
        "A3": yes(R(r["FEDFUNDS"].iloc[j] - r["FEDFUNDS"].iloc[j - 12]) > 1.5),
        "A4": yes(R(u3.iloc[j] - u3.iloc[j - 12: j].min()) >= 0.5),
        "A5": yes(R(r["INDPRO"].iloc[j] / r["INDPRO"].iloc[j - 12] - 1) < 0.0),
        "A6": yes(R(r["BAA10YM"].iloc[j] - r["BAA10YM"].iloc[j - 6]) > 0.3),
        "B1": yes(r["UNRATE"].iloc[j] >= 6.0),
        "B2": yes(r["FEDFUNDS"].iloc[j] >= 5.0),
    }


def raw_table(raw: pd.DataFrame, i: int) -> str:
    rows = raw.iloc[i - 24: i]
    head = "| Tháng | " + " | ".join(RAW_LABEL[s] for s in RAW_SERIES) + " |\n|" + "---|" * (len(RAW_SERIES) + 1) + "\n"
    body = ""
    for k, (_, r) in enumerate(rows.iterrows()):
        lag = 24 - k
        fmt = lambda s: f"{r[s]:.3f}" if s in ("CPIAUCSL", "INDPRO") else f"{r[s]:.2f}"  # noqa: E731
        body += f"| T−{lag} | " + " | ".join(fmt(s) for s in RAW_SERIES) + " |\n"
    return head + body


def v3_summary(hx: pd.Series) -> str:
    lines = [f"Quẻ #{int(hx['hexagram'])} — {int(hx['n_danger'])}/6 hào ở vùng nguy hiểm; {int(hx['n_near'])} hào động (sát ngưỡng); "
             f"{int(hx['flips12'])} lần đổi hào trong 12 tháng qua.", ""]
    units = {"curve_min18": "%", "fed_tight12": " điểm %", "cpi_yoy": "%", "baa_chg6": " điểm %", "sahm": " điểm %", "indpro_yoy": "%"}
    desc = {"curve_min18": "mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0",
            "fed_tight12": "thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5",
            "cpi_yoy": "lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4",
            "baa_chg6": "thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3",
            "sahm": "chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5",
            "indpro_yoy": "sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0"}
    for k, h in enumerate(SIX_HAO, 1):
        st = "⚊ NGUY HIỂM" if hx[f"bit{k}"] else "⚋ an toàn"
        mv = " (hào động)" if 0.3 < hx[f"mu{k}"] < 0.7 else ""
        lines.append(f"- Hào {k} · {h.name}: {hx[h.col]:+.2f}{units[h.col]} → {st}{mv}. [{desc[h.col]}]")
    return "\n".join(lines)


QUESTIONS = """**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?"""


def build_prompt(cond: str, raw_tbl: str, prob: float, summary: str) -> str:
    parts = ["Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; \"T−1\" là tháng có số liệu gần nhất. "
             "Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.", ""]
    if cond in ("PR", "PV"):
        parts += [f"**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = {prob*100:.0f}%.", ""]
    if cond in ("R", "PR"):
        parts += ["**Số liệu thô 24 tháng gần nhất:**", raw_tbl]
    if cond == "PV":
        parts += ["**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**", summary, ""]
    parts.append(QUESTIONS)
    return "\n".join(parts)


def main() -> None:
    rng = np.random.default_rng(SEED)
    raw = _raw_monthly()
    hx = encode_hexagram(load_monthly()).set_index("ym")
    p1 = pd.read_csv(os.path.join(ROOT, "results", "p1_realtime_predictions.csv")).set_index("ym")

    cand = p1[(p1.index >= "1990-01") & (p1.index <= "2024-12") & p1["y"].notna() & (p1["in_rec"] == 0) & p1["p_B1_YieldCurve"].notna()]
    starts = [s for s in ["1990-08", "2001-04", "2008-01", "2020-03"]]
    pos = []
    for s in starts:
        months = cand[(cand["y"] == 1) & (cand.index < s) & (cand.index >= str(int(s[:4]) - 1) + s[4:])].index.tolist()
        pos += list(rng.choice(months, size=4, replace=False))
    neg = list(rng.choice(cand[cand["y"] == 0].index.tolist(), size=24, replace=False))
    months = sorted(pos + neg)

    os.makedirs(os.path.join(H3, "cases"), exist_ok=True)
    key, prompts = {}, {}
    raw_idx = {ym: i for i, ym in enumerate(raw["ym"])}
    for n, ym in enumerate(months):
        cid = f"C{n+1:02d}"
        i = raw_idx[ym]
        gt = ground_truth(raw, i)
        gt["y"] = int(p1.loc[ym, "y"])
        gt["month"] = ym
        gt["model_prob"] = float(p1.loc[ym, "p_B1_YieldCurve"])
        key[cid] = gt
        tbl, summ = raw_table(raw, i), v3_summary(hx.loc[ym])
        prompts[cid] = {c: build_prompt(c, tbl, gt["model_prob"], summ) for c in CONDS}

    assign = {}
    for k in range(N_READERS):
        order = list(rng.permutation(list(key.keys())))
        assign[f"reader_{k}"] = [{"case": cid, "cond": CONDS[(int(cid[1:]) - 1 + k) % 3]} for cid in order]

    with open(os.path.join(H3, "cases", "answer_key.json"), "w", encoding="utf-8") as f:
        json.dump(key, f, ensure_ascii=False, indent=1)
    with open(os.path.join(H3, "cases", "assignment.json"), "w", encoding="utf-8") as f:
        json.dump(assign, f, ensure_ascii=False, indent=1)

    lens = {c: [] for c in CONDS}
    for rk, items in assign.items():
        d = os.path.join(H3, "prompts", rk)
        os.makedirs(d, exist_ok=True)
        big = [f"# Bộ đề H3 — {rk}\n\nTrả lời TỪNG tình huống độc lập. Cuối cùng trả về MỘT mảng JSON, mỗi phần tử dạng:\n"
               '`{"case": "Cxx", "A1": "có", "A2": "không", "A3": "...", "A4": "...", "A5": "...", "A6": "...", '
               '"B1": "có|không|không đủ thông tin", "B2": "...", "C1": 35}`\n']
        for it in items:
            p = prompts[it["case"]][it["cond"]]
            lens[it["cond"]].append(len(p))
            with open(os.path.join(d, f"{it['case']}.txt"), "w", encoding="utf-8") as f:
                f.write(p)
            big.append(f"\n---\n\n## Tình huống {it['case']}\n\n{p}\n")
        with open(os.path.join(H3, "prompts", f"{rk}.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(big))

    print(f"{len(key)} tình huống ({sum(v['y'] for v in key.values())} trước suy thoái), {N_READERS} người đọc.")
    print("Độ dài đề trung bình (ký tự):", {c: int(np.mean(v)) for c, v in lens.items()})
    bal = pd.DataFrame(key).T[["A1", "A2", "A3", "A4", "A5", "A6", "B1", "B2"]].apply(lambda s: (s == "có").mean())
    print("Tỉ lệ đáp án 'có' từng câu:", bal.round(2).to_dict())


if __name__ == "__main__":
    main()
