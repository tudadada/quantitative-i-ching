"""Sinh bổ sung điều kiện đối chứng phẳng C (CSV chuỗi thời gian thô) trên đúng 40 ca H9a/H9b.

    python icsp/h9/h9_cross.py --domain water
    python icsp/h9/h9_cross.py --domain sepsis
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

H9 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H9))
sys.path.insert(0, ROOT)
from icsp.h78 import h78_build as H78B  # noqa: E402


def _data_dir() -> str:
    default_data = os.path.join(os.path.dirname(ROOT), "fuzzy_hypercube_platform", "benchmarks", "data")
    return os.environ.get("BENCH_DATA", default_data)


def _format_water_csv(df: pd.DataFrame, t: int, p: float) -> str:
    cols = list(H78B.WATER_COLS.values())
    lines = [
        f"source: USGS 073802512 Hackberry Bay (hourly) | model: logreg_hypoxia12h, p_hypoxia_12h={round(p, 3)}",
        "units: do_mgl=mg/L, temp_c=C, cond_us=uS/cm, ph=, turb_fnu=FNU",
        "t," + ",".join(cols),
    ]
    for idx_pos, s in enumerate(range(t - 11, t + 1)):
        lbl = f"T-{11 - idx_pos}" if idx_pos < 11 else "T"
        vals = ["" if not np.isfinite(df.at[s, c]) else f"{round(float(df.at[s, c]), 2):g}" for c in cols]
        lines.append(lbl + "," + ",".join(vals))
    return "\n".join(lines)


def _format_sepsis_csv(df: pd.DataFrame, t: int, p: float) -> str:
    cols = [H78B.SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC") for k in H78B.SEPSIS_MAP]
    lines = [
        f"source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis={round(p, 3)}",
        "t," + ",".join(cols),
    ]
    for idx_pos, s in enumerate(range(t - 5, t + 1)):
        lbl = f"T-{5 - idx_pos}" if idx_pos < 5 else "T"
        vals = ["" if pd.isna(df.at[s, c]) else f"{round(float(df.at[s, c]), 2):g}" for c in cols]
        lines.append(lbl + "," + ",".join(vals))
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["water", "sepsis"], required=True)
    args = ap.parse_args()

    base = os.path.join(H9, args.domain)
    key = json.load(open(os.path.join(base, "cases", "answer_key.json"), encoding="utf-8"))
    asg = json.load(open(os.path.join(base, "cases", "assignment.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(base, "cases", "message_sizes.json"), encoding="utf-8"))
    data_dir = _data_dir()

    if args.domain == "water":
        df = pd.read_csv(os.path.join(data_dir, "usgs_water", "hackberry_073802512_hourly.csv"))
        for c in H78B.WATER_COLS.values():
            df[c] = df[c].ffill(limit=6)
        questions, role = H78B.WATER_Q, "trạm quan trắc chất lượng nước cửa sông"
        fmt = lambda cid: _format_water_csv(df, key[cid]["t"], key[cid]["model_prob"])
    else:
        df = pd.read_csv(os.path.join(data_dir, "physionet2019", "icu_cohort_1500.csv")).sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)
        raw = [c for c in H78B.SEPSIS_MAP.values() if c] + ["Temp", "WBC"]
        df[raw] = df.groupby("patient_id")[raw].ffill(limit=24)
        questions, role = H78B.SEPSIS_Q, "bác sĩ hồi sức tích cực"
        fmt = lambda cid: _format_sepsis_csv(df, key[cid]["t"], key[cid]["model_prob"])

    c_msgs = {cid: fmt(cid) for cid in sorted(key)}
    rng = np.random.default_rng(2907 if args.domain == "water" else 2909)
    for rk in ("C_a", "C_b"):
        order = list(rng.permutation(sorted(key)))
        asg[rk] = {"cond": "C", "order": order}
        intro = [
            f"# Bộ đề H9 ({args.domain}) — bạn là Agent B ({role})",
            "Mỗi tình huống, Agent A gửi cho bạn MỘT bảng CSV chuỗi thời gian mô tả trạng thái tới thời điểm T (ô trống = thiếu số liệu).",
            "Chỉ dùng thông tin trong bảng. Trả lời từng tình huống độc lập.",
            'Trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}',
            "Lưu ý: C1 bắt buộc dùng thang 0–100 (ví dụ 1% ghi 1, 35% ghi 35).",
            "",
            questions,
        ]
        parts = ["\n".join(intro)]
        for cid in order:
            parts.append(f"\n---\n## Tình huống {cid}\n```csv\n{c_msgs[cid]}\n```")
        with open(os.path.join(base, "prompts", f"{rk}.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(parts))

    sizes["C"] = float(np.mean([len(v) for v in c_msgs.values()]))
    with open(os.path.join(base, "cases", "assignment.json"), "w", encoding="utf-8") as f:
        json.dump(asg, f, ensure_ascii=False, indent=1)
    with open(os.path.join(base, "cases", "message_sizes.json"), "w", encoding="utf-8") as f:
        json.dump(sizes, f, indent=1)

    print(f"H9-Cross ({args.domain}) | Độ dài TB (ký tự): C(CSV)={sizes['C']:.1f} vs J={sizes['J']:.1f} vs F={sizes['F']:.1f} vs T1+T2={sizes['T1_T2_effective']:.1f}")


if __name__ == "__main__":
    main()
