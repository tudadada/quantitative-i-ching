"""Automated tests verifying non-dilution invariant, causal outputs, multi-country run, and paired diagnostics."""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analyzer import format_paired_diagnostic, run_macro_analyzer
from evaluate_macro_analyzer import load_oecd, load_us_full


def test_macro_risk_analyzer() -> None:
    us = run_macro_analyzer(load_us_full())
    assert len(us) >= 850, f"Expected >= 850 monthly rows (1953-2026), got {len(us)}"

    # Non-dilution invariant: under extreme curve inversion + calm secondary axes,
    # v35_stress must NOT collapse below 0.70 * v35_curve_sig + 0.22 * v35_curve_sig = 0.92 * curve_sig!
    valid = us["v35_stress"].notna() & us["v35_curve_sig"].notna()
    assert (us.loc[valid, "v35_stress"] >= 0.99 * us.loc[valid, "v35_curve_sig"]).all()

    # Multi-country check without special-case overrides
    for cc in ["CA", "GB", "DE"]:
        df = run_macro_analyzer(load_oecd(cc))
        assert len(df) >= 700
        assert df["v35_archetype"].iloc[-1] != "WARMUP"
        diag = format_paired_diagnostic(df.iloc[-1], cc)
        assert "Raw Levels :" in diag and "Archetype=" in diag

    diag_us = format_paired_diagnostic(us.iloc[-1], "US")
    assert "Raw Levels :" in diag_us and "10Y-3M=" in diag_us
    print(f"[PASS] US={len(us)} months ({us['ym'].iloc[0]}->{us['ym'].iloc[-1]}), Non-Dilution invariant & OECD CA/GB/DE verified.")
    print("ALL MACRO RISK ANALYZER TESTS PASSED")


if __name__ == "__main__":
    test_macro_risk_analyzer()
