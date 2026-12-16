"""Score targeted H10-Mnemonic verification (sepsis / flash_lite) side-by-side with J, C, and F7.

    python icsp/h10/h10_mnemonic_score.py
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

H10 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H10))
sys.path.insert(0, ROOT)
from icsp.h9 import h9_score as S9  # noqa: E402
from icsp.h10 import h10_score as S10  # noqa: E402


def main() -> None:
    base = os.path.join(H10, "sepsis")
    rdir = os.path.join(base, "responses", "flash_lite")
    key = json.load(open(os.path.join(base, "cases", "answer_key.json"), encoding="utf-8"))
    asg_orig = json.load(open(os.path.join(base, "cases", "assignment.json"), encoding="utf-8"))
    asg_mnem = json.load(open(os.path.join(base, "cases", "mnemonic_assignment.json"), encoding="utf-8"))
    asg = {**asg_orig, **asg_mnem}

    sz_orig = json.load(open(os.path.join(base, "cases", "message_sizes.json"), encoding="utf-8"))
    sz_mnem = json.load(open(os.path.join(base, "cases", "mnemonic_sizes.json"), encoding="utf-8"))
    sizes = {**sz_orig, **sz_mnem}

    rows, t2_rows, t2m_rows = [], [], []
    err_detail = {}
    for p in sorted(glob.glob(os.path.join(rdir, "*.json"))):
        rk = os.path.splitext(os.path.basename(p))[0]
        if rk not in asg:
            continue
        cond = asg[rk]["cond"]
        data = json.load(open(p, encoding="utf-8"))
        qerrs = {q: 0 for q in ("A1", "A2", "A3", "A4", "A5", "D1")}
        for a in data:
            cid = a.get("case")
            if cid not in key:
                continue
            g = key[cid]
            r = {"reader": rk, "cond": cond, "case": cid, "y": g["y"], "p": g["model_prob"]}
            for q in S9.A_Q + ["A5"]:
                ok = int(S9.norm(a.get(q)) == S9.norm(g[q]))
                r[q] = ok
                if not ok:
                    qerrs[q] += 1
            r["C1"] = S9.num(a.get("C1"))
            try:
                r["D1"] = int(float(a.get("D1")))
            except (TypeError, ValueError):
                r["D1"] = np.nan
            if r["D1"] != g["tier1_action_band"]:
                qerrs["D1"] += 1
            r["A_acc"] = float(np.mean([r[q] for q in S9.A_Q]))
            r["brier"] = float((r["C1"] - r["y"]) ** 2)
            if cond == "T2_7":
                t2_rows.append(r)
            elif cond == "T2_7m":
                t2m_rows.append(r)
            else:
                rows.append(r)
        err_detail[rk] = (len(data), qerrs)

    rows.extend(S9._build_two_tier_rows(t2_rows, key))
    t2m_full = S9._build_two_tier_rows(t2m_rows, key)
    for r in t2m_full:
        r["cond"] = "T1+T2m"
    rows.extend(t2m_full)

    sizes_map = {
        "C": sizes["C"],
        "J": sizes["J"],
        "F7": sizes["F7"],
        "T1_T2_effective": sizes["T1_T2_effective"],
        "F7m": sizes["F7m"],
        "T1+T2m": sizes["T1_T2m_effective"],
    }
    df = pd.DataFrame(rows)
    res = S9._score_df(df, sizes_map, key)
    res["T1+T2m"]["msg_chars"] = float(sizes["T1_T2m_effective"])
    print(pd.DataFrame(res).T.round(3).to_string())
    for base_c in ("J", "C"):
        checks = S10._eval_pair(res["F7m"], res[base_c])
        passed = sum(int(ok) for _, ok in checks)
        print(f"F7m vs {base_c}: {passed}/5 -> {dict(checks)}")
    print("\nPer-reader error counts (sepsis / flash_lite):")
    for rk in ("F7_a", "F7_b", "F7m_a", "F7m_b", "T2_7_a", "T2_7_b", "T2_7m_a", "T2_7m_b"):
        if rk in err_detail:
            n, eq = err_detail[rk]
            print(f"  {rk:8s} (n={n}): {eq}")


if __name__ == "__main__":
    main()
