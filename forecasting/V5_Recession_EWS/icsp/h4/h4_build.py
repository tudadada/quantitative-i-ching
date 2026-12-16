"""Dựng thử nghiệm H4 (theo PREREGISTRATION_H4.md): 3 điều kiện J / F / H, 2 người đọc mỗi điều kiện.

    python icsp/h4/h4_build.py
"""

import json
import os
import sys
import numpy as np
import pandas as pd

H4 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H4))
sys.path.insert(0, ROOT)
import argparse  # noqa: E402
from icsp import encoder as enc_v02  # noqa: E402
from icsp import encoder_v0_1 as enc_v01  # noqa: E402
from v5.hexagram import encode_hexagram, load_monthly  # noqa: E402
from h3.h3_build import RAW_SERIES, _raw_monthly  # noqa: E402

SEED = 4404  # v0.2 dùng SEED + 2
READERS = {"J": ["J_a", "J_b"], "F": ["F_a", "F_b"], "H": ["H_a", "H_b"]}

QUESTIONS = """Câu hỏi cho tình huống này:
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?
- D1: Hành động khuyến nghị cho quỹ: 0 = giữ nguyên, 1 = tăng phòng thủ, 2 = phòng thủ tối đa?"""


def json_plain(raw: pd.DataFrame, i: int, prob: float) -> dict:
    rows = raw.iloc[i - 24: i]
    return {"source": "FRED", "as_of": "T-1", "frequency": "monthly",
            "model": {"name": "yield_curve_logit", "p_recession_12m": round(prob, 2)},
            "series": {s: [round(float(v), 3) for v in rows[s].values] for s in RAW_SERIES},
            "index": [f"T-{24 - k}" for k in range(24)]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="0.1", choices=["0.1", "0.2"])
    args = ap.parse_args()
    E = enc_v01 if args.version == "0.1" else enc_v02
    OUT = H4 if args.version == "0.1" else os.path.join(H4, "v0.2")
    reg = E.load_registry("us_macro@1")
    key = json.load(open(os.path.join(ROOT, "h3", "cases", "answer_key.json"), encoding="utf-8"))
    raw = _raw_monthly()
    raw_idx = {ym: k for k, ym in enumerate(raw["ym"])}
    hx = encode_hexagram(load_monthly()).set_index("ym")
    codes = {ym: "".join(str(int(hx.loc[ym, f"bit{k}"])) for k in range(1, 7)) for ym in hx.index}
    yms = list(hx.index)

    msgs = {}
    for cid, g in key.items():
        ym, prob = g["month"], g["model_prob"]
        i = raw_idx[ym]
        pos = yms.index(ym)
        prev = [codes[yms[p]] for p in range(pos - 12, pos)]
        vals = {a["id"]: float(hx.loc[ym, a["id"]]) for a in reg["axes"]}
        last = raw.iloc[i - 1]
        levels = {"UNRATE": last["UNRATE"], "FEDFUNDS": last["FEDFUNDS"], "T10Y2Y": last["T10Y2Y"], "BAA10YM": last["BAA10YM"]}
        model = {"name": "yield_curve_logit", "p_event_12m": round(prob, 2)}
        full = E.encode(reg, vals, prev_codes=prev, levels=levels, model=model)
        assert full["header"]["flips12"] == int(hx.loc[ym, "flips12"]) or args.version == "0.2"
        head = {k: v for k, v in full.items() if k != "body"}
        msgs[cid] = {"J": json_plain(raw, i, prob), "F": full, "H": head}

    spec = open(os.path.join(ROOT, "icsp", "SPEC_ICSP_v0.1.md"), encoding="utf-8").read()
    if args.version == "0.2":
        spec = spec + "\n\n" + open(os.path.join(ROOT, "icsp", "SPEC_ICSP_v0.2.md"), encoding="utf-8").read() + "\n\n" + E.registry_card(reg)
    rng = np.random.default_rng(SEED if args.version == "0.1" else SEED + 2)
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    sizes = {c: [] for c in READERS}
    assign = {}
    for cond, readers in READERS.items():
        for rk in readers:
            order = list(rng.permutation(sorted(key.keys())))
            assign[rk] = {"cond": cond, "order": order}
            intro = ["# Bộ đề H4 — bạn là Agent B (bộ phận quyết định của một quỹ)",
                     "Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái kinh tế Mỹ (ngày tháng thật bị che; T−1 là tháng gần nhất).",
                     "Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.",
                     'Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Cxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"...","A6":"...","B1":"có|không|không đủ thông tin","B2":"...","C1":35,"D1":1}']
            if cond in ("F", "H"):
                intro += ["", f"Thông điệp theo chuẩn ICSP v{args.version}. Đặc tả chuẩn:", "", spec]
            intro.append("")
            intro.append(QUESTIONS)
            parts = ["\n".join(intro)]
            for cid in order:
                m = json.dumps(msgs[cid][cond], ensure_ascii=False)
                sizes[cond].append(len(m))
                parts.append(f"\n---\n## Tình huống {cid}\n```json\n{m}\n```")
            with open(os.path.join(OUT, "prompts", f"{rk}.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(parts))
    os.makedirs(os.path.join(OUT, "cases"), exist_ok=True)
    json.dump(assign, open(os.path.join(OUT, "cases", "assignment.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({c: float(np.mean(v)) for c, v in sizes.items()}, open(os.path.join(OUT, "cases", "message_sizes.json"), "w"), indent=1)
    print("Độ dài thông điệp TB (ký tự):", {c: int(np.mean(v)) for c, v in sizes.items()})


if __name__ == "__main__":
    main()
