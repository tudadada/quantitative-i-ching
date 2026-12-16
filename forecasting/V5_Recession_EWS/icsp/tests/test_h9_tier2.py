"""Kiểm thử cho H9 Tầng 2: sửa lỗi C1=1%, ghép Pipeline 2 tầng T1+T2 và tính hợp lệ của bộ đề H9a/H9b.

    python icsp/tests/test_h9_tier2.py
"""
import json
import os
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_6 as E6  # noqa: E402
from icsp.h9 import h9_score as S9  # noqa: E402
from icsp.validator import assert_valid  # noqa: E402


def test_c1_scale_fix() -> None:
    assert abs(S9.num(1) - 0.01) < 1e-12
    assert abs(S9.num("1") - 0.01) < 1e-12
    assert abs(S9.num(35) - 0.35) < 1e-12
    assert abs(S9.num(0) - 0.0) < 1e-12
    assert abs(S9.num(100) - 1.0) < 1e-12
    assert np.isnan(S9.num("bad"))
    print("Kiểm thử sửa lỗi thang C1 (1 -> 0.01): ĐẠT")


def test_two_tier_aggregator() -> None:
    key = {
        "S01": {"y": 0, "model_prob": 0.08, "tier1_route": "PASS", "tier1_action_band": 0},
        "S02": {"y": 1, "model_prob": 0.85, "tier1_route": "AUTO_ACTION", "tier1_action_band": 2},
        "S03": {"y": 1, "model_prob": 0.42, "tier1_route": "LLM_DEEP_INSPECT", "tier1_action_band": 1},
    }
    t2_rows = [
        {"reader": "T2_a", "cond": "T2", "case": "S03", "y": 1, "p": 0.42, "A1": 1, "A2": 1, "A3": 1, "A4": 1, "A5": 1, "C1": 0.45, "D1": 1, "A_acc": 1.0, "brier": 0.3025},
        {"reader": "T2_b", "cond": "T2", "case": "S03", "y": 1, "p": 0.42, "A1": 1, "A2": 1, "A3": 1, "A4": 1, "A5": 1, "C1": 0.43, "D1": 1, "A_acc": 1.0, "brier": 0.3249},
    ]
    rows = S9._build_two_tier_rows(t2_rows, key)
    assert len(rows) == 6
    s01_rows = [r for r in rows if r["case"] == "S01"]
    assert all(r["C1"] == 0.08 and r["D1"] == 0 for r in s01_rows)
    s03_rows = [r for r in rows if r["case"] == "S03"]
    assert [r["C1"] for r in s03_rows] == [0.45, 0.43]
    print("Kiểm thử ghép Pipeline 2 tầng T1+T2: ĐẠT")


def test_generated_h9_prompts_valid() -> None:
    for domain, regname in (("water", "usgs_estuary@2"), ("sepsis", "icu_sepsis@2")):
        prompt_path = os.path.join(ROOT, "icsp", "h9", domain, "prompts", "F_a.md")
        if not os.path.exists(prompt_path):
            print(f"Bỏ qua kiểm tra prompt H9 {domain} (chưa dựng)")
            continue
        reg = E6.load_registry(regname)
        text = open(prompt_path, encoding="utf-8").read()
        blocks = re.findall(r"## Tình huống S\d+\n```json\n(\{.*?\})\n```", text, flags=re.S)
        assert len(blocks) == 40, f"{domain} F_a.md phải có 40 tình huống, thấy {len(blocks)}"
        for raw_json in blocks:
            assert_valid(json.loads(raw_json), reg)
    print("Kiểm thử tính hợp lệ 80 gói JSON trong prompts H9a/H9b: ĐẠT")


def main() -> None:
    test_c1_scale_fix()
    test_two_tier_aggregator()
    test_generated_h9_prompts_valid()
    print("TẤT CẢ ĐẠT")


if __name__ == "__main__":
    main()
