"""Chấm H9 (cả chế độ 40 ca J/F/H lẫn Pipeline 2 tầng T1+T2) cho bất kỳ họ LLM nào.

    python icsp/h9/h9_score.py --domain water --set agent-X
    python icsp/h9/h9_score.py --domain sepsis --set gemini
"""
import argparse
import glob
import json
import os
import sys
import unicodedata
from typing import Dict

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

H9 = os.path.dirname(os.path.abspath(__file__))
A_Q = ["A1", "A2", "A3", "A4"]


def norm(s) -> str:
    return unicodedata.normalize("NFC", str(s)).strip().lower().replace("-", "–")


def num(v) -> float:
    """Quy đổi C1 trên thang đề bài 0–100 về xác suất [0, 1]."""
    try:
        x = float(v)
    except (TypeError, ValueError):
        return np.nan
    return float(np.clip(x / 100.0, 0.0, 1.0))


def _safe_auc(y, c1) -> float:
    m = np.isfinite(c1)
    if m.sum() < 2 or len(set(y[m])) < 2:
        return np.nan
    return float(roc_auc_score(y[m], c1[m]))


def _safe_corr(c1, p) -> float:
    m = np.isfinite(c1) & np.isfinite(p)
    if m.sum() < 2 or np.std(c1[m]) == 0 or np.std(p[m]) == 0:
        return np.nan
    return float(np.corrcoef(c1[m], p[m])[0, 1])


def _score_df(df: pd.DataFrame, sizes: dict, key: dict) -> Dict[str, dict]:
    res = {}
    for cond in sorted(set(df["cond"])):
        d = df[df["cond"] == cond]
        w = d.pivot_table(index="case", columns="reader", values="C1")
        wd = d.pivot_table(index="case", columns="reader", values="D1")
        has_pair = w.shape[1] >= 2 and wd.shape[1] >= 2
        res[cond] = {
            "A_acc": float(d["A_acc"].mean()),
            "A5_acc": float(d["A5"].mean()),
            "brier": float(d["brier"].dropna().mean()) if d["brier"].notna().any() else np.nan,
            "AUC_C1": _safe_auc(d["y"].to_numpy(), d["C1"].to_numpy()),
            "mean_abs_dC1_pp": float((w.iloc[:, 0] - w.iloc[:, 1]).abs().mean() * 100) if has_pair else np.nan,
            "D1_agree": float((wd.iloc[:, 0] == wd.iloc[:, 1]).mean()) if has_pair else np.nan,
            "corr_C1_p": _safe_corr(d["C1"].to_numpy(), d["p"].to_numpy()),
            "mean_abs_C1_minus_p": float((d["C1"] - d["p"]).abs().mean()),
            "msg_chars": float(sizes.get("T1_T2_effective" if cond == "T1+T2" else cond, np.nan)),
            "n": int(len(d)),
        }
    return res


def _eval_criteria(lhs: dict, rhs: dict) -> list:
    gap = round(rhs["mean_abs_dC1_pp"] - lhs["mean_abs_dC1_pp"], 6)
    return [
        ("1 nhất quán", bool((gap >= 2.0) and lhs["D1_agree"] >= rhs["D1_agree"])),
        ("2 đúng A1–A4", bool(lhs["A_acc"] >= rhs["A_acc"] - 0.01)),
        ("3 đọc cấu trúc A5", bool(lhs["A5_acc"] >= 0.95)),
        ("4 Brier", bool(lhs["brier"] <= rhs["brier"] + 0.01)),
        ("5 gọn", bool(lhs["msg_chars"] < rhs["msg_chars"])),
    ]


def _build_two_tier_rows(t2_rows: list, key: dict) -> list:
    """Ghép quyết định tất định Tầng 1 (ca không pull_body) với kết quả LLM Tầng 2 (ca LLM_DEEP_INSPECT)."""
    if not t2_rows:
        return []
    readers = sorted({r["reader"] for r in t2_rows})
    if len(readers) < 2:
        return []
    by_reader_case = {(r["reader"], r["case"]): r for r in t2_rows}
    combined = []
    for idx, rk in enumerate(readers[:2]):
        synth_name = f"T1T2_{chr(97 + idx)}"
        for cid, g in sorted(key.items()):
            if (rk, cid) in by_reader_case:
                row = dict(by_reader_case[(rk, cid)])
                row["reader"] = synth_name
                row["cond"] = "T1+T2"
                combined.append(row)
            else:
                d1 = g.get("tier1_action_band")
                combined.append(
                    {
                        "reader": synth_name,
                        "cond": "T1+T2",
                        "case": cid,
                        "y": g["y"],
                        "p": g["model_prob"],
                        "A1": 1,
                        "A2": 1,
                        "A3": 1,
                        "A4": 1,
                        "A5": 1,
                        "C1": round(float(g["model_prob"]), 3),
                        "D1": 0 if d1 is None else int(d1),
                        "A_acc": 1.0,
                        "brier": float((round(float(g["model_prob"]), 3) - g["y"]) ** 2),
                    }
                )
    return combined


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["water", "sepsis"], required=True)
    ap.add_argument("--set", default="agent-X")
    args = ap.parse_args()

    base = os.path.join(H9, args.domain)
    rdir = os.path.join(base, "responses", args.set)
    if not os.path.isdir(rdir):
        print(f"Chưa có thư mục câu trả lời: {rdir}", file=sys.stderr)
        sys.exit(1)

    key = json.load(open(os.path.join(base, "cases", "answer_key.json"), encoding="utf-8"))
    asg = json.load(open(os.path.join(base, "cases", "assignment.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(base, "cases", "message_sizes.json"), encoding="utf-8"))

    rows, t2_rows = [], []
    for p in sorted(glob.glob(os.path.join(rdir, "*_*.json"))):
        rk = os.path.splitext(os.path.basename(p))[0]
        if rk not in asg:
            continue
        cond = asg[rk]["cond"]
        for a in json.load(open(p, encoding="utf-8")):
            g = key[a["case"]]
            r = {"reader": rk, "cond": cond, "case": a["case"], "y": g["y"], "p": g["model_prob"]}
            for q in A_Q + ["A5"]:
                r[q] = int(norm(a.get(q)) == norm(g[q]))
            r["C1"] = num(a.get("C1"))
            try:
                r["D1"] = int(float(a.get("D1")))
            except (TypeError, ValueError):
                r["D1"] = np.nan
            r["A_acc"] = float(np.mean([r[q] for q in A_Q]))
            r["brier"] = float((r["C1"] - r["y"]) ** 2)
            if cond == "T2":
                t2_rows.append(r)
            else:
                rows.append(r)

    rows.extend(_build_two_tier_rows(t2_rows, key))
    if not rows:
        print(f"Không tìm thấy dữ liệu chấm hợp lệ trong {rdir}", file=sys.stderr)
        sys.exit(1)

    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(rdir, "scored_rows.csv"), index=False)
    res = _score_df(df, sizes, key)

    ys = np.array([k["y"] for k in key.values()])
    ps = np.array([k["model_prob"] for k in key.values()])
    print(pd.DataFrame(res).T.round(3).to_string())
    print(f"Mô hình bên gửi: AUC={roc_auc_score(ys, ps):.3f}, Brier={np.mean((ps - ys) ** 2):.3f}")

    if "F" in res and "J" in res:
        crit = _eval_criteria(res["F"], res["J"])
        for nm, ok in crit:
            print(f"Tiêu chí (F vs J) {nm}: {'ĐẠT' if ok else 'KHÔNG ĐẠT'}")
        allok = all(ok for _, ok in crit)
        print("KẾT LUẬN F vs J:", "ĐẠT" if allok else "KHÔNG ĐẠT", f"({sum(ok for _, ok in crit)}/5)")
    else:
        crit, allok = [], False

    if "F" in res and "C" in res:
        crit_c = _eval_criteria(res["F"], res["C"])
        for nm, ok in crit_c:
            print(f"Tiêu chí (F vs C) {nm}: {'ĐẠT' if ok else 'KHÔNG ĐẠT'}")
        allok_c = all(ok for _, ok in crit_c)
        print("KẾT LUẬN F vs C:", "ĐẠT" if allok_c else "KHÔNG ĐẠT", f"({sum(ok for _, ok in crit_c)}/5)")
    else:
        crit_c, allok_c = [], False

    if "T1+T2" in res and "J" in res:
        T, J = res["T1+T2"], res["J"]
        t2_n = sum(1 for k in key.values() if k.get("tier1_route") == "LLM_DEEP_INSPECT")
        c_str = f" vs C={res['C']['msg_chars']:.1f}" if "C" in res else ""
        print(
            f"Pipeline 2-tầng (T1+T2): giảm tải LLM {(1 - t2_n / len(key)) * 100:.1f}%, "
            f"độ dài={T['msg_chars']:.1f} vs J={J['msg_chars']:.1f}{c_str}, "
            f"Brier={T['brier']:.3f} vs J={J['brier']:.3f}, |ΔC1|={T['mean_abs_dC1_pp']:.2f} vs J={J['mean_abs_dC1_pp']:.2f}"
        )

    with open(os.path.join(rdir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(
            {
                "by_cond": res,
                "criteria": dict(crit),
                "pass": allok,
                "criteria_F_vs_C": dict(crit_c),
                "pass_F_vs_C": allok_c,
            },
            f,
            ensure_ascii=False,
            indent=1,
            default=float,
        )


if __name__ == "__main__":
    main()
