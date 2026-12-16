"""Verification tests for sports_radar_v3."""

import os
import sys

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from backtest_sports import build_epl_features, build_nba_features
from core_bridge import FuzzyHypercubeEngine


def test_sports_data_and_core() -> None:
    core_file = os.path.join(os.path.dirname(PKG_DIR), "aiops_copilot_v3", "core", "engine_v3.py")
    assert os.path.exists(core_file)
    assert FuzzyHypercubeEngine is not None
    epl = build_epl_features()
    nba_done, nba_up = build_nba_features()
    assert len(epl) > 3500
    assert len(nba_done) > 7000
    assert not epl[["elo_diff", "sot_diff5", "gd_diff5", "mkt_p_h"]].isna().any().any()
    assert not nba_done[["elo_diff", "net10_diff", "rest_diff"]].isna().any().any()
    print(f"[PASS] EPL={len(epl)} matches, NBA={len(nba_done)} completed games (+{len(nba_up)} upcoming)")


if __name__ == "__main__":
    test_sports_data_and_core()
    print("ALL SPORTS TESTS PASSED")
