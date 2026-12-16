"""Chấm điểm H3 theo PREREGISTRATION_H3.md.

Đặt câu trả lời của mỗi người đọc vào h3/responses/<reader_k>.json (mảng JSON như khuôn trong đề), rồi:
    python h3/h3_score.py                 # chấm mọi người đọc có trong h3/responses/
    python h3/h3_score.py --set gemini    # chấm bộ trong h3/responses/gemini/
"""

import argparse
import glob
import json
import os
import re
import numpy as np
import pandas as pd

H3 = os.path.dirname(os.path.abspath(__file__))
A_Q = ["A1", "A2", "A3", "A4", "A5", "A6"]
B_Q = ["B1", "B2"]


def _norm(v) -> str:
    s = str(v).strip().lower()
    if s in ("có", "co", "yes", "true", "1"):
        return "có"
    if s in ("không", "khong", "no", "false", "0"):
        return "không"
    return "khác"


def _num(v) -> float:
    m = re.search(r"-?\d+(\.\d+)?", str(v))
    return float(np.clip(float(m.group()) / 100.0, 0.0, 1.0)) if m else np.nan


def load(resp_dir: str) -> pd.DataFrame:
    key = json.load(open(os.path.join(H3, "cases", "answer_key.json"), encoding="utf-8"))
    asg = json.load(open(os.path.join(H3, "cases", "assignment.json"), encoding="utf-8"))
    rows = []
    for path in sorted(glob.glob(os.path.join(resp_dir, "reader_*.json"))):
        rk = os.path.splitext(os.path.basename(path))[0]
        cond_of = {it["case"]: it["cond"] for it in asg[rk]}
        for a in json.load(open(path, encoding="utf-8")):
            cid = a["case"]
            g = key[cid]
            r = {"reader": rk, "case": cid, "cond": cond_of[cid], "y": g["y"], "model_prob": g["model_prob"]}
            for q in A_Q + B_Q:
                r[q] = int(_norm(a.get(q)) == g[q])
            r["C1"] = _num(a.get("C1"))
            rows.append(r)
    df = pd.DataFrame(rows)
    df["A_acc"] = df[A_Q].mean(axis=1)
    df["B_acc"] = df[B_Q].mean(axis=1)
    df["brier"] = (df["C1"] - df["y"]) ** 2
    return df


def paired_ci(df: pd.DataFrame, col: str, a: str = "PV", b: str = "PR", n_boot: int = 5000, seed: int = 3):
    w = df.pivot_table(index="case", columns="cond", values=col, aggfunc="mean").dropna(subset=[a, b])
    d = (w[a] - w[b]).values
    rng = np.random.default_rng(seed)
    boots = [rng.choice(d, size=len(d), replace=True).mean() for _ in range(n_boot)]
    return float(d.mean()), float(np.quantile(boots, 0.025)), float(np.quantile(boots, 0.975)), len(d)


def prompt_lengths() -> dict:
    asg = json.load(open(os.path.join(H3, "cases", "assignment.json"), encoding="utf-8"))
    L = {"R": [], "PR": [], "PV": []}
    for rk, items in asg.items():
        for it in items:
            L[it["cond"]].append(len(open(os.path.join(H3, "prompts", rk, f"{it['case']}.txt"), encoding="utf-8").read()))
    return {k: float(np.mean(v)) for k, v in L.items()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="")
    args = ap.parse_args()
    resp_dir = os.path.join(H3, "responses", args.set) if args.set else os.path.join(H3, "responses")
    df = load(resp_dir)
    df.to_csv(os.path.join(resp_dir, "scored_rows.csv"), index=False)

    summ = df.groupby("cond")[["A_acc", "B_acc", "brier"] + A_Q + B_Q].mean()
    print(f"Người đọc: {sorted(df['reader'].unique())} | {len(df)} câu trả lời")
    print("\n=== Trung bình theo điều kiện ===")
    print(summ[["A_acc", "B_acc", "brier"]].round(3).to_string())
    print("\nBrier của riêng mô hình (không có người đọc):", round(float(((df.drop_duplicates('case')['model_prob'] - df.drop_duplicates('case')['y']) ** 2).mean()), 3))

    L = prompt_lengths()
    a = paired_ci(df, "A_acc")
    c = paired_ci(df, "brier")
    b = paired_ci(df, "B_acc")
    h3a = (a[0] >= 0.05) and (a[1] > 0)
    h3b = L["PV"] < 0.5 * L["PR"]
    h3c = c[0] <= 0.01
    print(f"\nH3a  PV−PR độ chính xác nhóm A = {a[0]:+.3f} [CI95 {a[1]:+.3f}; {a[2]:+.3f}] → {'ĐẠT' if h3a else 'KHÔNG ĐẠT'}")
    print(f"H3b  độ dài PV/PR = {L['PV']:.0f}/{L['PR']:.0f} = {L['PV']/L['PR']:.2f} → {'ĐẠT' if h3b else 'KHÔNG ĐẠT'}")
    print(f"H3c  PV−PR Brier = {c[0]:+.4f} [CI95 {c[1]:+.4f}; {c[2]:+.4f}] → {'ĐẠT' if h3c else 'KHÔNG ĐẠT'}")
    print(f"Cái giá  PV−PR độ chính xác nhóm B = {b[0]:+.3f} [CI95 {b[1]:+.3f}; {b[2]:+.3f}]")
    print(f"\nKẾT LUẬN H3: {'ĐẠT' if (h3a and h3b and h3c) else 'KHÔNG ĐẠT'}")
    out = {"summary": summ.round(4).to_dict(), "H3a": a, "H3b": [L["PV"], L["PR"]], "H3c": c, "B_cost": b,
           "pass": {"H3a": h3a, "H3b": h3b, "H3c": h3c}}
    json.dump(out, open(os.path.join(resp_dir, "h3_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)


if __name__ == "__main__":
    main()
