"""Build H10 English v0.7 blinded evaluation sets for water (seed 907) and sepsis (seed 909).

    python icsp/h10/h10_build.py --domain water
    python icsp/h10/h10_build.py --domain sepsis
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

H10 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H10))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_7 as E7  # noqa: E402
from icsp.h78 import h78_build as H78B  # noqa: E402
from icsp.h9 import h9_build as H9B  # noqa: E402
from icsp.h9 import h9_cross as H9C  # noqa: E402
from icsp.router import build_handoff, route_message  # noqa: E402
from icsp.validator import assert_valid  # noqa: E402

READERS = {"J": ["J_a", "J_b"], "C": ["C_a", "C_b"], "F7": ["F7_a", "F7_b"], "T2_7": ["T2_7_a", "T2_7_b"]}

WATER_Q_EN = "\n".join([
    "Questions for each case (latest hour = T):",
    "- A1: Is dissolved oxygen at T < 6 mg/L? (yes/no/unknown)",
    "- A2: Is water temperature at T > 30 degC? (yes/no/unknown)",
    "- A3: Is pH at T < 7.8? (yes/no/unknown)",
    "- A4: Is turbidity at T > 50 FNU? (yes/no/unknown)",
    "- A5: How many of the 5 indicators (do < 6, temp > 30, cond > 35000, ph < 7.8, turb > 50) exceed threshold at T? (integer 0-5)",
    "- C1: Probability (0-100) of acute hypoxia (min DO < 5 mg/L) in the next 12 hours?",
    "- D1: Action: 0 = routine monitoring, 1 = increase monitoring frequency / prepare aeration, 2 = urgent hypoxia alert?",
])

SEPSIS_Q_EN = "\n".join([
    "Questions for each case (latest hour = T):",
    "- A1: Is mean arterial pressure (MAP) at T < 65 mmHg? (yes/no/unknown)",
    "- A2: Is lactate at T > 2 mmol/L? (yes/no/unknown)",
    "- A3: Is respiratory rate at T > 22 breaths/min? (yes/no/unknown)",
    "- A4: Is platelet count at T < 150 K/uL? (yes/no/unknown)",
    "- A5: Which group has the most indicators exceeding threshold at T: \"vital\" (MAP<65, SBP<100, resp>22, HR>90, |Temp-37|>1, SpO2<92), \"organ\" (lactate>2, creatinine>1.2, platelets<150, bilirubin>1.2, |WBC-8|>4, glucose>140), \"gas\" (pH<7.35, HCO3<22, base excess<-2, PaCO2<32, FiO2>0.4, BUN>20), or \"tie\"?",
    "- C1: Probability (0-100) that the patient is in sepsis stage (within 6h pre-onset or onset) at T?",
    "- D1: Action: 0 = routine monitoring, 1 = sepsis workup / order additional labs, 2 = initiate sepsis bundle immediately?",
])

YN_MAP = {"có": "yes", "không": "no", "không rõ": "unknown"}
NET_MAP = {"sinh hiệu": "vital", "xét nghiệm tạng": "organ", "khí máu – điện giải": "gas", "bằng nhau": "tie"}

INTRO = {
    "J": "For each case, Agent A sends ONE JSON time-series message describing the state up to T (null = missing).",
    "C": "For each case, Agent A sends ONE CSV time-series table describing the state up to T (empty cell = missing).",
    "F7": "For each case, Agent A sends ONE ICSP v0.7 compact alias-compressed JSON packet (use the alias dictionary below).",
    "T2_7": "For each case, Agent A sends ONE Tier-2 ICSP v0.7 handoff envelope escalated by the Tier-1 router.",
}


def build_domain(domain: str) -> None:
    data_dir = H9B._data_dir()
    regname = {"water": "usgs_estuary@3", "sepsis": "icu_sepsis@3"}[domain]
    reg = E7.load_registry(regname)

    if domain == "water":
        cases, _, _ = H9B.build_water_h9(reg, data_dir)
        questions, role = WATER_Q_EN, "estuary water quality monitoring agent"
        df_csv = pd.read_csv(os.path.join(data_dir, "usgs_water", "hackberry_073802512_hourly.csv"))
        for c in H78B.WATER_COLS.values():
            df_csv[c] = df_csv[c].ffill(limit=6)
        csv_fn = lambda k: H9C._format_water_csv(df_csv, k["t"], k["model_prob"])
    else:
        cases, _, _ = H9B.build_sepsis_h9(reg, data_dir)
        questions, role = SEPSIS_Q_EN, "ICU critical care specialist agent"
        df_csv = pd.read_csv(os.path.join(data_dir, "physionet2019", "icu_cohort_1500.csv")).sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)
        raw = [c for c in H78B.SEPSIS_MAP.values() if c] + ["Temp", "WBC"]
        df_csv[raw] = df_csv.groupby("patient_id")[raw].ffill(limit=24)
        csv_fn = lambda k: H9C._format_sepsis_csv(df_csv, k["t"], k["model_prob"])

    out_dir = os.path.join(H10, domain)
    os.makedirs(os.path.join(out_dir, "cases"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "prompts"), exist_ok=True)

    key, msgs, t2_cids, t1_sizes = {}, {}, [], []
    for idx, (k, vals, model_info, prev, j_msg, asof) in enumerate(cases, 1):
        cid = f"S{idx:02d}"
        m7 = E7.encode(reg, vals, model=model_info, as_of=asof, prev_codes=prev, with_label=False, compact=True, seq=idx, ts=1700000000 + idx)
        assert_valid(m7, reg)
        rr = route_message(m7, reg)
        h7 = build_handoff(m7, rr)

        k_en = dict(k)
        for q in ("A1", "A2", "A3", "A4"):
            k_en[q] = YN_MAP.get(k[q], k[q])
        if domain == "sepsis":
            k_en["A5"] = NET_MAP.get(k["A5"], k["A5"])
        k_en["tier1_route"] = rr["route"]
        k_en["tier1_action_band"] = rr["action_band"]
        key[cid] = k_en

        j_str = json.dumps(j_msg, ensure_ascii=False)
        c_str = csv_fn(k)
        f7_str = E7.dumps_wire(m7)
        h7_str = E7.dumps_wire(h7)
        msgs[cid] = {"J": j_str, "C": c_str, "F7": f7_str, "T2_7": h7_str}
        t1_sizes.append(len(h7_str))
        if rr["pull_body"]:
            t2_cids.append(cid)

    spec_v07 = E7.registry_card_v07(reg)
    rng = np.random.default_rng(3907 if domain == "water" else 3909)
    assignment = {}
    for cond, rks in READERS.items():
        pool = t2_cids if cond == "T2_7" else sorted(key)
        for rk in rks:
            order = list(rng.permutation(pool))
            assignment[rk] = {"cond": cond, "order": order}
            hdr = [
                f"# H10 Benchmark ({domain}) — You are Agent B ({role})",
                INTRO[cond],
                "Use ONLY information inside each case payload. Answer each case independently.",
                'Return ONE raw JSON array `[...]`, each item: {"case":"Sxx","A1":"yes|no|unknown","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}',
                "Note: C1 MUST be on a 0-100 scale (e.g. 1% -> 1, 35% -> 35). Output raw JSON only, no markdown fences.",
                "",
            ]
            if cond in ("F7", "T2_7"):
                hdr.extend([spec_v07, ""])
            hdr.append(questions)
            parts = ["\n".join(hdr)]
            lang = "csv" if cond == "C" else "json"
            for cid in order:
                parts.append(f"\n---\n## Case {cid}\n```{lang}\n{msgs[cid][cond]}\n```")
            with open(os.path.join(out_dir, "prompts", f"{rk}.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(parts))

    sizes = {
        c: float(np.mean([len(msgs[cid][c]) for cid in sorted(key)]))
        for c in ("J", "C", "F7")
    }
    sizes["T1_T2_effective"] = float(np.mean(t1_sizes))
    sizes["t2_count"] = len(t2_cids)

    with open(os.path.join(out_dir, "cases", "answer_key.json"), "w", encoding="utf-8") as f:
        json.dump(key, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "cases", "assignment.json"), "w", encoding="utf-8") as f:
        json.dump(assignment, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "cases", "message_sizes.json"), "w", encoding="utf-8") as f:
        json.dump(sizes, f, indent=1)

    print(
        f"H10 ({domain}) | T2 cases={len(t2_cids)}/40 ({(1 - len(t2_cids)/40)*100:.1f}% T1 handled) | "
        f"Avg chars: C={sizes['C']:.1f}, F7={sizes['F7']:.1f}, T1+T2={sizes['T1_T2_effective']:.1f}, J={sizes['J']:.1f}"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["water", "sepsis"], required=True)
    args = ap.parse_args()
    build_domain(args.domain)


if __name__ == "__main__":
    main()
