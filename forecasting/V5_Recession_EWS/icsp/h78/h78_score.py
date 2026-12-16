"""Chấm H6 theo PREREGISTRATION_H6.md.   python icsp/h78/h78_score.py water|sepsis"""
import glob
import json
import os
import unicodedata
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

import sys
H6 = os.path.join(os.path.dirname(os.path.abspath(__file__)), sys.argv[1])
A_Q = ["A1", "A2", "A3", "A4"]


def norm(s):
    s = unicodedata.normalize("NFC", str(s)).strip().lower().replace("-", "–")
    return s


def num(v):
    """Quy đổi C1 từ thang đề bài 0–100 về xác suất [0, 1] (tránh lỗi x > 1 làm 1% thành 100%)."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return np.nan
    return float(np.clip(x / 100.0, 0.0, 1.0))


def main():
    key = json.load(open(os.path.join(H6, "cases", "answer_key.json"), encoding="utf-8"))
    asg = json.load(open(os.path.join(H6, "cases", "assignment.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(H6, "cases", "message_sizes.json")))
    rows = []
    for p in sorted(glob.glob(os.path.join(H6, "responses", "agent-X", "*_*.json"))):
        rk = os.path.splitext(os.path.basename(p))[0]
        if rk not in asg:
            continue
        for a in json.load(open(p, encoding="utf-8")):
            g = key[a["case"]]
            r = {"reader": rk, "cond": asg[rk]["cond"], "case": a["case"], "y": g["y"], "p": g["model_prob"]}
            for q in A_Q + ["A5"]:
                r[q] = int(norm(a.get(q)) == norm(g[q]))
            r["C1"] = num(a.get("C1"))
            try:
                r["D1"] = int(float(a.get("D1")))
            except (TypeError, ValueError):
                r["D1"] = np.nan
            rows.append(r)
    df = pd.DataFrame(rows)
    df["A_acc"] = df[A_Q].mean(axis=1)
    df["brier"] = (df["C1"] - df["y"]) ** 2
    df.to_csv(os.path.join(H6, "responses", "agent-X", "scored_rows.csv"), index=False)
    res = {}
    for cond in sorted(set(df["cond"])):
        d = df[df["cond"] == cond]
        w = d.pivot_table(index="case", columns="reader", values="C1")
        wd = d.pivot_table(index="case", columns="reader", values="D1")
        res[cond] = {"A_acc": d["A_acc"].mean(), "A5_acc": d["A5"].mean(), "brier": d["brier"].mean(),
                     "AUC_C1": roc_auc_score(d["y"], d["C1"]),
                     "mean_abs_dC1_pp": float((w.iloc[:, 0] - w.iloc[:, 1]).abs().mean() * 100),
                     "D1_agree": float((wd.iloc[:, 0] == wd.iloc[:, 1]).mean()), "D1_mean": d["D1"].mean(),
                     "corr_C1_p": float(np.corrcoef(d["C1"], d["p"])[0, 1]), "mean_abs_C1_minus_p": float((d["C1"] - d["p"]).abs().mean()),
                     "msg_chars": sizes[cond], "n": len(d)}
    ys = np.array([k["y"] for k in key.values()])
    ps = np.array([k["model_prob"] for k in key.values()])
    tab = pd.DataFrame(res).T
    print(tab.round(3).to_string())
    print(f"Mô hình bên gửi: AUC {roc_auc_score(ys, ps):.3f}, Brier {np.mean((ps - ys) ** 2):.3f}")
    F, J = res["F"], res["J"]
    gap = round(J["mean_abs_dC1_pp"] - F["mean_abs_dC1_pp"], 6)  # làm tròn để khử nhiễu dấu phẩy động (3.375 − 1.375 = 1.9999999999999984)
    crit = [("1 nhất quán", (gap >= 2.0) and F["D1_agree"] >= J["D1_agree"]),
            ("2 đúng A1–A4", F["A_acc"] >= J["A_acc"] - 0.01),
            ("3 đọc cấu trúc A5", F["A5_acc"] >= 0.95),
            ("4 Brier", F["brier"] <= J["brier"] + 0.01),
            ("5 gọn", F["msg_chars"] < J["msg_chars"])]
    for n, ok in crit:
        print(f"Tiêu chí {n}: {'ĐẠT' if ok else 'KHÔNG ĐẠT'}")
    allok = all(ok for _, ok in crit)
    print("KẾT LUẬN:", "ĐẠT" if allok else "KHÔNG ĐẠT", f"({sum(ok for _, ok in crit)}/5)")
    json.dump({"by_cond": res, "criteria": dict(crit), "pass": allok}, open(os.path.join(H6, "responses", "agent-X", "result.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1, default=float)


if __name__ == "__main__":
    main()
