"""Automated tests verifying RTDSM Point-in-Time Vintage & Causal-Quantile V3.5."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from v35_causal_vintage import eval_rare_event_metrics, load_us_point_in_time, run_causal_v35


def test_pit_and_causal_quantiles() -> None:
    pit_raw, rev_raw = load_us_point_in_time()
    pit = run_causal_v35(pit_raw)
    pit_sub = pit[pit["is_full_pit"] & pit["y"].notna()].reset_index(drop=True)
    assert len(pit_sub) >= 350, f"Expected >= 350 full Point-in-Time months (1994-2025), got {len(pit_sub)}"
    r_v35 = eval_rare_event_metrics(pit_sub, "v35_stress_lag1", target_fa_per_decade=15.0)
    assert 0.70 <= r_v35["roc_auc"] <= 0.99
    assert 0.0 <= r_v35["pr_auc"] <= 1.0
    assert r_v35["brier"] < 0.25
    print(f"[PASS] Full PIT vintage months={len(pit_sub)} (1994-08->2025-07), V3.5 Causal ROC={r_v35['roc_auc']:.3f}, PR-AUC={r_v35['pr_auc']:.3f}, Brier={r_v35['brier']:.4f}")
    print("ALL CAUSAL VINTAGE TESTS PASSED")


if __name__ == "__main__":
    test_pit_and_causal_quantiles()
