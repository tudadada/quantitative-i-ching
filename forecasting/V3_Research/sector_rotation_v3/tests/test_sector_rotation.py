"""Verification tests for sector_rotation_v3."""

import os
import sys

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from champion_model import run_champion_signal
from core_bridge import FuzzyHypercubeEngine
from features import ASSETS, load_sector_dataset


def test_core_preserved_and_data_loaded() -> None:
    core_file = os.path.join(os.path.dirname(PKG_DIR), "aiops_copilot_v3", "core", "engine_v3.py")
    assert os.path.exists(core_file)
    assert FuzzyHypercubeEngine is not None
    df, macro_f, asset_feats = load_sector_dataset()
    assert len(df) > 5000, f"Expected >5000 aligned trading days, got {len(df)}"
    assert len(ASSETS) == 7
    assert not macro_f.isna().any().any()
    print(f"[PASS] Core preserved & {len(df)} trading days ({df['date'].iloc[0]} -> {df['date'].iloc[-1]}) loaded cleanly")


def test_champion_outperforms_spy_and_outputs_valid_weights() -> None:
    out = run_champion_signal(top_k=3, horizon=20, cost_bps=10.0)
    cm, sm = out["champion_metrics"], out["spy_metrics"]
    assert cm["cagr"] > sm["cagr"], f"Expected Champion CAGR > SPY, got {cm['cagr']} vs {sm['cagr']}"
    assert cm["sharpe"] > sm["sharpe"]
    assert abs(cm["mdd"]) < abs(sm["mdd"])
    w_sum = sum(r["target_weight"] for r in out["ranking"])
    assert abs(w_sum - 1.0) < 1e-6, f"Weights must sum to 1.0, got {w_sum}"
    print(f"[PASS] Champion verified: CAGR={cm['cagr']:.2f}% (SPY {sm['cagr']:.2f}%), Sharpe={cm['sharpe']:.2f}, MaxDD={cm['mdd']:+.1f}%, live={out['as_of']}")


if __name__ == "__main__":
    test_core_preserved_and_data_loaded()
    test_champion_outperforms_spy_and_outputs_valid_weights()
    print("ALL SECTOR ROTATION TESTS PASSED")
