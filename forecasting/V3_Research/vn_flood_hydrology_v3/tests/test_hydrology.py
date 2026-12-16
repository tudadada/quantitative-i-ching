"""End-to-end verification tests for vn_flood_hydrology_v3."""

import os
import sys

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from backtest_hydrology import load_basin_features
from core_bridge import FuzzyHypercubeEngine, HierarchicalHypercubeNetwork
from run_daily_hydrology import run_basin_live


def test_core_preserved_and_hydrology_loaded() -> None:
    core_file = os.path.join(os.path.dirname(PKG_DIR), "aiops_copilot_v3", "core", "engine_v3.py")
    assert os.path.exists(core_file)
    assert FuzzyHypercubeEngine is not None and HierarchicalHypercubeNetwork is not None
    rr, q85_r, q20_r = load_basin_features("red_river")
    mk, q85_m, q20_m = load_basin_features("mekong")
    assert len(rr) > 3000 and len(mk) > 3000
    assert q85_r > 5000 and q85_m > 20000
    print(f"[PASS] Core preserved & main-stem river datasets loaded (Red={len(rr)}d Q85={q85_r:.0f}, Mekong={len(mk)}d Q85={q85_m:.0f})")


def test_live_hydrology_outputs() -> None:
    rr = run_basin_live("red_river", "Sông Hồng")
    mk = run_basin_live("mekong", "Sông Mê Kông")
    for r in (rr, mk):
        assert 0.0 <= r["v3_risk"] <= 1.0
        for tk in ("y_flood3", "y_surge20", "y_drought7"):
            assert 0.0 <= r["preds"][tk]["logit"] <= 1.0
            assert 0.0 <= r["preds"][tk]["hybrid"] <= 1.0
    print(f"[PASS] Live hydrology radar verified: Red={rr['q_down']:.1f} m3/s, Mekong={mk['q_down']:.1f} m3/s")


if __name__ == "__main__":
    test_core_preserved_and_hydrology_loaded()
    test_live_hydrology_outputs()
    print("ALL VN HYDROLOGY TESTS PASSED")
