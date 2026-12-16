"""Chấm H4 theo PREREGISTRATION_H4.md. Câu trả lời: icsp/h4/responses/<set>/<reader>.json

    python icsp/h4/h4_score.py --set agent-X
"""

import argparse
import glob
import json
import os
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

H4 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H4))
sys.path.insert(0, ROOT)
from h3.h3_score import _norm, _num, A_Q, B_Q  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="agent-X")
    ap.add_argument("--version", default="0.1", choices=["0.1", "0.2", "0.3", "0.4"])
    args = ap.parse_args()
    BASE = H4 if args.version == "0.1" else os.path.join(H4, "v" + args.version)
    rdir = os.path.join(BASE, "responses", args.set)
    key = json.load(open(os.path.join(ROOT, "h3", "cases", "answer_key.json"), encoding="utf-8"))
    asg = json.load(open(os.path.join(BASE, "cases", "assignment.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(BASE, "cases", "message_sizes.json")))
    rows = []
    for p in sorted(glob.glob(os.path.join(rdir, "*_*.json"))):
        rk = os.path.splitext(os.path.basename(p))[0]
        if rk not in asg:
            continue
        for a in json.load(open(p, encoding="utf-8")):
            g = key[a["case"]]
            r = {"reader": rk, "cond": asg[rk]["cond"], "case": a["case"], "y": g["y"]}
            for q in A_Q + B_Q:
                r[q] = int(_norm(a.get(q)) == g[q])
            r["C1"] = _num(a.get("C1"))
            try:
                r["D1"] = int(float(a.get("D1")))
            except (TypeError, ValueError):
                r["D1"] = np.nan
            rows.append(r)
    df = pd.DataFrame(rows)
    df["A_acc"] = df[A_Q].mean(axis=1)
    df["B_acc"] = df[B_Q].mean(axis=1)
    df["brier"] = (df["C1"] - df["y"]) ** 2
    df.to_csv(os.path.join(rdir, "scored_rows.csv"), index=False)

    res = {}
    for cond in sorted(set(df["cond"])):
        d = df[df["cond"] == cond]
        w = d.pivot_table(index="case", columns="reader", values="C1")
        wd = d.pivot_table(index="case", columns="reader", values="D1")
        a_ag = d.pivot_table(index="case", columns="reader", values="A_acc")
        res[cond] = {
            "A_acc": d["A_acc"].mean(), "B_acc": d["B_acc"].mean(), "brier": d["brier"].mean(),
            "AUC_C1": roc_auc_score(d["y"], d["C1"]),
            "mean_abs_dC1_pp": float((w.iloc[:, 0] - w.iloc[:, 1]).abs().mean() * 100) if w.shape[1] == 2 else np.nan,
            "D1_agree": float((wd.iloc[:, 0] == wd.iloc[:, 1]).mean()) if wd.shape[1] == 2 else np.nan,
            "D1_mean": d["D1"].mean(), "msg_chars": sizes[cond], "n": len(d),
        }
        # bootstrap CI cho |ΔC1|
        if w.shape[1] == 2:
            diffs = (w.iloc[:, 0] - w.iloc[:, 1]).abs().values * 100
            rng = np.random.default_rng(5)
            b = [rng.choice(diffs, len(diffs)).mean() for _ in range(5000)]
            res[cond]["dC1_CI95"] = [float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]
    tab = pd.DataFrame(res).T
    print(tab[["A_acc", "B_acc", "brier", "AUC_C1", "mean_abs_dC1_pp", "D1_agree", "D1_mean", "msg_chars"]].round(3).to_string())

    F, J = res["F"], res["J"]
    c1 = (J["mean_abs_dC1_pp"] - F["mean_abs_dC1_pp"] >= 2.0) and (F["D1_agree"] >= J["D1_agree"])
    c2 = F["A_acc"] >= J["A_acc"] - 0.01
    c3 = F["B_acc"] >= 0.95
    c4 = F["brier"] <= J["brier"] + 0.01
    c5 = F["msg_chars"] < J["msg_chars"]
    for name, ok, txt in [("1 nhất quán", c1, f"|ΔC1| J={J['mean_abs_dC1_pp']:.1f} F={F['mean_abs_dC1_pp']:.1f} điểm %; D1 trùng J={J['D1_agree']:.2f} F={F['D1_agree']:.2f}"),
                          ("2 đúng nhóm A", c2, f"J={J['A_acc']:.3f} F={F['A_acc']:.3f}"),
                          ("3 thông tin nhóm B", c3, f"F={F['B_acc']:.3f}"),
                          ("4 Brier", c4, f"J={J['brier']:.3f} F={F['brier']:.3f}"),
                          ("5 gọn", c5, f"J={J['msg_chars']:.0f} F={F['msg_chars']:.0f} ký tự")]:
        print(f"Tiêu chí {name}: {'ĐẠT' if ok else 'KHÔNG ĐẠT'} ({txt})")
    allok = all([c1, c2, c3, c4, c5])
    print(f"\nKẾT LUẬN H4 (ICSP đủ lớp so với JSON thường): {'ĐẠT' if allok else 'KHÔNG ĐẠT'}")
    json.dump({"by_cond": res, "criteria": {"consistency": c1, "A": c2, "B": c3, "brier": c4, "size": c5}, "pass": allok},
              open(os.path.join(rdir, "h4_result.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)


if __name__ == "__main__":
    main()
