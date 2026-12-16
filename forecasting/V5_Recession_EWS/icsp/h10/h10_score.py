"""Score H10 (English @3 + ICSP v0.7) for any LLM set (--set flash / flash_lite).

    python icsp/h10/h10_score.py --domain water --set flash
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

H10 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H10))
sys.path.insert(0, ROOT)
from icsp.h9 import h9_score as S9  # noqa: E402


def _eval_pair(lhs: dict, rhs: dict) -> list:
    gap = round(rhs["mean_abs_dC1_pp"] - lhs["mean_abs_dC1_pp"], 6)
    return [
        ("1 consistency", bool((gap >= 2.0) and lhs["D1_agree"] >= rhs["D1_agree"])),
        ("2 A1-A4 acc", bool(lhs["A_acc"] >= rhs["A_acc"] - 0.01)),
        ("3 A5 acc", bool(lhs["A5_acc"] >= 0.95)),
        ("4 Brier", bool(lhs["brier"] <= rhs["brier"] + 0.01)),
        ("5 compact", bool(lhs["msg_chars"] < rhs["msg_chars"])),
    ]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["water", "sepsis"], required=True)
    ap.add_argument("--set", required=True)
    args = ap.parse_args()

    base = os.path.join(H10, args.domain)
    rdir = os.path.join(base, "responses", args.set)
    if not os.path.isdir(rdir):
        print(f"Response directory not found: {rdir}", file=sys.stderr)
        sys.exit(1)

    key = json.load(open(os.path.join(base, "cases", "answer_key.json"), encoding="utf-8"))
    asg = json.load(open(os.path.join(base, "cases", "assignment.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(base, "cases", "message_sizes.json"), encoding="utf-8"))

    rows, t2_rows = [], []
    for p in sorted(glob.glob(os.path.join(rdir, "*.json"))):
        rk = os.path.splitext(os.path.basename(p))[0]
        if rk not in asg:
            continue
        cond = asg[rk]["cond"]
        for a in json.load(open(p, encoding="utf-8")):
            if a.get("case") not in key:
                continue
            g = key[a["case"]]
            r = {"reader": rk, "cond": cond, "case": a["case"], "y": g["y"], "p": g["model_prob"]}
            for q in S9.A_Q + ["A5"]:
                r[q] = int(S9.norm(a.get(q)) == S9.norm(g[q]))
            r["C1"] = S9.num(a.get("C1"))
            try:
                r["D1"] = int(float(a.get("D1")))
            except (TypeError, ValueError):
                r["D1"] = np.nan
            r["A_acc"] = float(np.mean([r[q] for q in S9.A_Q]))
            r["brier"] = float((r["C1"] - r["y"]) ** 2)
            if cond == "T2_7":
                t2_rows.append(r)
            else:
                rows.append(r)

    rows.extend(S9._build_two_tier_rows(t2_rows, key))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(rdir, "scored_rows.csv"), index=False)
    res = S9._score_df(df, sizes, key)

    ys = np.array([k["y"] for k in key.values()])
    ps = np.array([k["model_prob"] for k in key.values()])
    print(pd.DataFrame(res).T.round(3).to_string())
    print(f"Sender model: AUC={roc_auc_score(ys, ps):.3f}, Brier={np.mean((ps - ys) ** 2):.3f}")

    out = {"by_cond": res}
    for base_cond in ("J", "C"):
        if "F7" in res and base_cond in res:
            crit = _eval_pair(res["F7"], res[base_cond])
            ok_cnt = sum(ok for _, ok in crit)
            print(f"F7 vs {base_cond}: {ok_cnt}/5 -> {dict(crit)}")
            out[f"criteria_F7_vs_{base_cond}"] = dict(crit)
            out[f"pass_F7_vs_{base_cond}"] = all(ok for _, ok in crit)

    with open(os.path.join(rdir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, default=float)


if __name__ == "__main__":
    main()
