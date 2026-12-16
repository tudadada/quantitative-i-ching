"""Build blinded mnemonic + explicit_missing verification prompts for H10 sepsis (targeted check on flash_lite).

    python icsp/h10/h10_mnemonic_build.py
"""
import json
import os
import sys

import numpy as np

H10 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H10))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_7 as E7  # noqa: E402
from icsp.h9 import h9_build as H9B  # noqa: E402
from icsp.h10 import h10_build as H10B  # noqa: E402
from icsp.router import build_handoff, route_message  # noqa: E402
from icsp.validator import assert_valid  # noqa: E402

READERS = {"F7m": ["F7m_a", "F7m_b"], "T2_7m": ["T2_7m_a", "T2_7m_b"]}
INTRO_M = {
    "F7m": "For each case, Agent A sends ONE ICSP v0.7 mnemonic-keyed JSON packet (missing axes appear explicitly as null).",
    "T2_7m": "For each case, Agent A sends ONE Tier-2 ICSP v0.7 mnemonic-keyed handoff envelope escalated by the Tier-1 router (missing axes appear explicitly as null).",
}


def main() -> None:
    data_dir = H9B._data_dir()
    reg = E7.load_registry("icu_sepsis@3")
    cases, _, _ = H9B.build_sepsis_h9(reg, data_dir)
    out_dir = os.path.join(H10, "sepsis")

    msgs, t2_cids, t1_sizes = {}, [], []
    for idx, (k, vals, model_info, prev, _, asof) in enumerate(cases, 1):
        cid = f"S{idx:02d}"
        m7m = E7.encode(
            reg,
            vals,
            model=model_info,
            as_of=asof,
            prev_codes=prev,
            with_label=False,
            compact=True,
            alias_mode="mnemonic",
            explicit_missing=True,
            seq=idx,
            ts=1700000000 + idx,
        )
        assert_valid(m7m, reg)
        rr = route_message(m7m, reg)
        h7m = build_handoff(m7m, rr)
        f7m_str = E7.dumps_wire(m7m)
        h7m_str = E7.dumps_wire(h7m)
        msgs[cid] = {"F7m": f7m_str, "T2_7m": h7m_str}
        t1_sizes.append(len(h7m_str))
        if rr["pull_body"]:
            t2_cids.append(cid)

    spec_m = E7.registry_card_v07(reg, alias_mode="mnemonic", explicit_missing=True)
    rng = np.random.default_rng(4909)
    assignment = {}
    all_cids = [f"S{i:02d}" for i in range(1, len(cases) + 1)]
    for cond, rks in READERS.items():
        pool = t2_cids if cond == "T2_7m" else all_cids
        for rk in rks:
            order = list(rng.permutation(pool))
            assignment[rk] = {"cond": cond, "order": order}
            hdr = [
                "# H10-Mnemonic Verification (sepsis) — You are Agent B (ICU critical care specialist agent)",
                INTRO_M[cond],
                "Use ONLY information inside each case payload. Answer each case independently.",
                'Return ONE raw JSON array `[...]`, each item: {"case":"Sxx","A1":"yes|no|unknown","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}',
                "Note: C1 MUST be on a 0-100 scale (e.g. 1% -> 1, 35% -> 35). Output raw JSON only, no markdown fences.",
                "",
                spec_m,
                "",
                H10B.SEPSIS_Q_EN,
            ]
            parts = ["\n".join(hdr)]
            for cid in order:
                parts.append(f"\n---\n## Case {cid}\n```json\n{msgs[cid][cond]}\n```")
            with open(os.path.join(out_dir, "prompts", f"{rk}.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(parts))

    sizes = {
        "F7m": float(np.mean([len(msgs[cid]["F7m"]) for cid in all_cids])),
        "T1_T2m_effective": float(np.mean(t1_sizes)),
        "t2_count": len(t2_cids),
    }
    with open(os.path.join(out_dir, "cases", "mnemonic_assignment.json"), "w", encoding="utf-8") as f:
        json.dump(assignment, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "cases", "mnemonic_sizes.json"), "w", encoding="utf-8") as f:
        json.dump(sizes, f, indent=1)

    print(
        f"H10-Mnemonic (sepsis) | T2 cases={len(t2_cids)}/40 ({(1 - len(t2_cids)/40)*100:.1f}% T1 handled) | "
        f"Avg chars: F7m={sizes['F7m']:.1f}, T1+T2m={sizes['T1_T2m_effective']:.1f}"
    )


if __name__ == "__main__":
    main()
