"""End-to-end verification tests for vn_air_weather_v3."""

import os
import sys

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from backtest_air_weather import build_daily_snapshots
from core_bridge import FuzzyHypercubeEngine, HierarchicalHypercubeNetwork
from run_daily_radar import run_city_live


def test_core_preserved_and_snapshots() -> None:
    core_file = os.path.join(os.path.dirname(PKG_DIR), "aiops_copilot_v3", "core", "engine_v3.py")
    assert os.path.exists(core_file)
    assert FuzzyHypercubeEngine is not None and HierarchicalHypercubeNetwork is not None
    hn = build_daily_snapshots("hanoi", 55.5)
    hcm = build_daily_snapshots("hcmc", 35.5)
    assert len(hn) > 1400 and len(hcm) > 1400
    print(f"[PASS] Core preserved & daily snapshots loaded (Hanoi={len(hn)}d, HCMC={len(hcm)}d)")


def test_live_radar_runs_cleanly() -> None:
    hn = run_city_live("hanoi", "Hà Nội", 55.5)
    hcm = run_city_live("hcmc", "TP.HCM", 35.5)
    for r in (hn, hcm):
        assert 0.0 <= r["v3_macro_risk"] <= 1.0
        for t_k in ("y_pm24", "y_pm72", "y_rain24"):
            p = r["preds"][t_k]["hybrid"]
            assert 0.0 <= p <= 1.0
    print(f"[PASS] Live radar verified: Hanoi PM2.5={hn['pm25_now']:.1f} (P24h={hn['preds']['y_pm24']['hybrid']*100:.1f}%), HCMC PM2.5={hcm['pm25_now']:.1f} (P24h={hcm['preds']['y_pm24']['hybrid']*100:.1f}%)")


if __name__ == "__main__":
    test_core_preserved_and_snapshots()
    test_live_radar_runs_cleanly()
    print("ALL VN AIR & WEATHER TESTS PASSED")
