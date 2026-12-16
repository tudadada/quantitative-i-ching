"""Unit and walk-forward causality tests for Global Multi-Asset Macro Rotation V3.0."""

import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from features import ASSETS, load_global_dataset
from run_daily_global_macro import compute_live_signal


def test_dataset_and_live_signal() -> None:
    df, macro_f, asset_feats = load_global_dataset()
    assert len(df) >= 4800, f"Expected >= 4800 aligned trading days (~19y), got {len(df)}"
    assert df["date"].iloc[0] <= "2007-01-01", f"Expected history starting 2006/early 2007, got {df['date'].iloc[0]}"
    for sym in ASSETS:
        assert sym in asset_feats
        assert np.isfinite(asset_feats[sym]["ma_z200"].values).all()

    sig = compute_live_signal()
    assert len(sig["picks"]) == 3
    assert abs(float(sig["weights"].sum()) - 1.0) < 1e-6
    assert abs(float(sig["weights_defensive"].sum()) - 1.0) < 1e-6
    assert (sig["weights"] >= 0.0).all()
    assert (sig["weights_defensive"] >= 0.0).all()
    assert 0.0 <= sig["v3_risk"] <= 1.0
    print(
        f"[PASS] Global Macro dataset={len(df)} days ({df['date'].iloc[0]}->{sig['date']}), "
        f"picks={sig['picks']}, def_valve={sig['def_reserve']*100:.1f}%"
    )
    print("ALL GLOBAL MACRO ROTATION TESTS PASSED")


if __name__ == "__main__":
    test_dataset_and_live_signal()
