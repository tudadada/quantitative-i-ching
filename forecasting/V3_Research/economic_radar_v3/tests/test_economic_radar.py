"""End-to-end verification tests for economic_radar_v3."""

import os
import sys
import numpy as np

PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PKG_DIR not in sys.path:
    sys.path.insert(0, PKG_DIR)

from analog_matcher import find_macro_analogs, find_market_analogs
from core_bridge import FuzzyHypercubeEngine, HierarchicalHypercubeNetwork
from economic_lexicon import EconomicLexicon, classify_cross_horizon_regime
from macro_leading import inspect_latest_macro, load_macro_dataframe
from market_radar import inspect_latest_market, load_us_market_features, run_market_walk_forward


def test_core_bridge_unchanged() -> None:
    core_file = os.path.join(os.path.dirname(PKG_DIR), "aiops_copilot_v3", "core", "engine_v3.py")
    assert os.path.exists(core_file), "Canonical engine_v3.py missing"
    assert FuzzyHypercubeEngine is not None and HierarchicalHypercubeNetwork is not None
    print("[PASS] Canonical engine_v3 imported cleanly without duplication")


def test_economic_lexicon_and_matrix() -> None:
    lex = EconomicLexicon()
    assert "Cổ phiếu" in lex.regime_name(3) or "Hoảng loạn" in lex.regime_name(3)
    v_local = classify_cross_horizon_regime(0.60, 0.33, 0.30, 0.21, 4.08, 4.10, True)
    assert v_local["code"] == "LOCAL_EQUITY_PANIC"
    v_contagion = classify_cross_horizon_regime(0.65, 0.60, 0.30, 0.25, 4.08, 4.10, True)
    assert v_contagion["code"] == "FINANCIAL_CONTAGION"
    v_crisis = classify_cross_horizon_regime(0.65, 0.60, 0.60, 0.50, 4.50, 4.80, True)
    assert v_crisis["code"] == "SYSTEMIC_CRISIS_WINDOW"
    print("[PASS] EconomicLexicon & Cross-Horizon Decision Matrix")


def test_market_radar_and_analogs() -> None:
    f = load_us_market_features()
    assert len(f) > 2000, f"Expected >2000 US trading days, got {len(f)}"
    snap = inspect_latest_market(f)
    assert 0.0 <= snap["us_risk"] <= 1.0
    assert len(snap["clusters"]) == 4
    walk = run_market_walk_forward(f, refit_days=63, epochs=5)
    assert not walk[["us_risk", "eq_risk", "vol_risk", "rate_risk", "cred_risk"]].isna().any().any()
    analogs = find_market_analogs(walk, f, snap)
    assert isinstance(analogs["episodes"], list)
    print(f"[PASS] US Market Radar ({snap['date']}, US_Risk={snap['us_risk']*100:.1f}%, analogs={len(analogs['episodes'])})")


def test_macro_leading_and_analogs() -> None:
    m = load_macro_dataframe()
    assert len(m) > 500
    mac = inspect_latest_macro()
    assert 0.0 <= mac["leading_risk"] <= 1.0
    assert isinstance(mac["post_inversion_watch"], bool)
    analogs = find_macro_analogs(m, mac)
    assert len(analogs["rule_episodes"]) >= 5
    assert len(analogs["nearest_neighbors"]) == 8
    print(f"[PASS] Macro Leading Engine ({mac['month']}, Risk={mac['leading_risk']*100:.1f}%, rule_analogs={len(analogs['rule_episodes'])})")


if __name__ == "__main__":
    test_core_bridge_unchanged()
    test_economic_lexicon_and_matrix()
    test_market_radar_and_analogs()
    test_macro_leading_and_analogs()
    print("ALL ECONOMIC RADAR TESTS PASSED")
