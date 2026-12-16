"""Dựng H4 v0.4 (theo PREREGISTRATION_H4_v0.4.md): J / F (v0.4) / P (v0.3 lặp lại).

    python icsp/h4/h4v4_build.py
"""
import json
import os
import sys
import numpy as np

H4 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H4))
sys.path.insert(0, ROOT)
sys.path.insert(0, H4)
from icsp import encoder_v0_3 as E3  # noqa: E402
from icsp import encoder_v0_4 as E  # noqa: E402
from h4_build import QUESTIONS, json_plain  # noqa: E402
from v5.hexagram import encode_hexagram, load_monthly  # noqa: E402
from h3.h3_build import _raw_monthly  # noqa: E402

SEED = 4404 + 4
READERS = {"J": ["J_a", "J_b"], "F": ["F_a", "F_b"], "P": ["P_a", "P_b"]}
OUT = os.path.join(H4, "v0.4")


def main() -> None:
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
        vals6 = {a["id"]: float(hx.loc[yms[pos - 6], a["id"]]) for a in reg["axes"]}
        last = raw.iloc[i - 1]
        levels = {"UNRATE": last["UNRATE"], "FEDFUNDS": last["FEDFUNDS"], "T10Y2Y": last["T10Y2Y"], "BAA10YM": last["BAA10YM"]}
        model = {"name": "yield_curve_logit", "p_event_12m": round(prob, 2)}
        msgs[cid] = {"J": json_plain(raw, i, prob),
                     "F": E.encode(reg, vals, vals6, prev_codes=prev, levels=levels, model=model, with_label=True),
                     "P": E3.encode(reg, vals, prev_codes=prev, levels=levels, model=model, with_label=True)}
    specs = {c: "\n\n".join(open(os.path.join(ROOT, "icsp", f"SPEC_ICSP_v{v}.md"), encoding="utf-8").read() for v in vs) + "\n\n" + E.registry_card(reg)
             for c, vs in {"F": ("0.1", "0.2", "0.3", "0.4"), "P": ("0.1", "0.2", "0.3")}.items()}
    rng = np.random.default_rng(SEED)
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    sizes, assign = {c: [] for c in READERS}, {}
    for cond, readers in READERS.items():
        for rk in readers:
            order = list(rng.permutation(sorted(key.keys())))
            assign[rk] = {"cond": cond, "order": order}
            intro = ["# Bộ đề H4 — bạn là Agent B (bộ phận quyết định của một quỹ)",
                     "Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái kinh tế Mỹ (ngày tháng thật bị che; T−1 là tháng gần nhất).",
                     "Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.",
                     'Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Cxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"...","A6":"...","B1":"có|không|không đủ thông tin","B2":"...","C1":35,"D1":1}']
            if cond in ("F", "P"):
                ver = "0.4" if cond == "F" else "0.3"
                intro += ["", f"Thông điệp theo chuẩn ICSP v{ver}. Đặc tả chuẩn (bản mới thay thế các điểm khác biệt của bản cũ):", "", specs[cond]]
            intro += ["", QUESTIONS]
            parts = ["\n".join(intro)]
            for cid in order:
                m = json.dumps(msgs[cid][cond], ensure_ascii=False)
                sizes[cond].append(len(m))
                parts.append(f"\n---\n## Tình huống {cid}\n```json\n{m}\n```")
            open(os.path.join(OUT, "prompts", f"{rk}.md"), "w", encoding="utf-8").write("\n".join(parts))
    os.makedirs(os.path.join(OUT, "cases"), exist_ok=True)
    json.dump(assign, open(os.path.join(OUT, "cases", "assignment.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({c: float(np.mean(v)) for c, v in sizes.items()}, open(os.path.join(OUT, "cases", "message_sizes.json"), "w"), indent=1)
    print("Độ dài thông điệp TB (ký tự):", {c: int(np.mean(v)) for c, v in sizes.items()})
    print(json.dumps(msgs["C01"]["F"], ensure_ascii=False)[:700])


if __name__ == "__main__":
    main()
