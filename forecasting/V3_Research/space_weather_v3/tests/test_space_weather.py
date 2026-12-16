"""Verification tests for space_weather_v3."""

import os
import sys

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from backtest_space_weather import load_space_weather_snapshots
from core_bridge import FuzzyHypercubeEngine, HierarchicalHypercubeNetwork
from run_daily_space_weather import run_live_space_radar


def test_space_weather_data_and_live() -> None:
    core_file = os.path.join(os.path.dirname(PKG_DIR), "aiops_copilot_v3", "core", "engine_v3.py")
    assert os.path.exists(core_file)
    assert FuzzyHypercubeEngine is not None and HierarchicalHypercubeNetwork is not None
    snap = load_space_weather_snapshots(step_hours=12)
    assert len(snap) > 8000
    r = run_live_space_radar()
    assert 0.0 <= r["v3_risk"] <= 1.0
    for tk in ("y_g1_6h", "y_g1_24h", "y_g2_24h"):
        assert 0.0 <= r["preds"][tk]["histgb"] <= 1.0
        assert 0.0 <= r["preds"][tk]["hybrid"] <= 1.0
    print(f"[PASS] NASA OMNI2 snapshots={len(snap)} (12h steps), live={r['live_time']}, Kp={r['kp_now']:.1f}")


if __name__ == "__main__":
    test_space_weather_data_and_live()
    print("ALL SPACE WEATHER TESTS PASSED")
