"""Automated tests for Fuzzy Hypercube Universal Platform."""

import os
import sys
import numpy as np

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from core import (
    AxisConfigV4,
    AxisSpec,
    CalibrationMode,
    ClusterSpec,
    DomainProfile,
    FuzzyHypercubeV4,
    HierarchicalDiffNetworkV45,
    HierarchicalHypercubeNetwork,
    HierarchicalNetworkV4,
    IncidentManagerV4,
    MultiScaleFilter36V4,
    PolarityMode,
    build_network_from_profile,
)
from domains import get_domain_profile, list_domain_profiles
from pipelines import UniversalMonitor, run_walkforward_batch


def _nominal_row(profile: DomainProfile) -> np.ndarray:
    vals = []
    for cl in profile.clusters:
        for ax in cl.axes:
            lo, hi = ax.min_val, ax.max_val
            if ax.polarity == PolarityMode.OneSidedHigh:
                vals.append(lo + 0.15 * (hi - lo))
            elif ax.polarity == PolarityMode.OneSidedLow:
                vals.append(lo + 0.85 * (hi - lo))
            else:
                vals.append(0.5 * (lo + hi))
    return np.array(vals, dtype=float)


def _stress_row(profile: DomainProfile) -> np.ndarray:
    vals = []
    for cl in profile.clusters:
        for ax in cl.axes:
            lo, hi = ax.min_val, ax.max_val
            if ax.polarity == PolarityMode.OneSidedHigh:
                vals.append(lo + 0.95 * (hi - lo))
            elif ax.polarity == PolarityMode.OneSidedLow:
                vals.append(lo + 0.05 * (hi - lo))
            else:
                vals.append(hi)
    return np.array(vals, dtype=float)


def test_presets_spike_suppression_and_incident_lifecycle():
    for domain_id in list_domain_profiles():
        prof = get_domain_profile(domain_id)
        mon = UniversalMonitor(prof, instance_id=f"{domain_id}-01")
        nom = _nominal_row(prof)
        bad = _stress_row(prof)

        # Warm-up baseline
        for _ in range(6):
            res = mon.step(nom)
            assert res["event"] == "NORMAL", f"{domain_id}: unexpected {res['event']} during baseline"
            assert res["risk"] < 0.25

        # Single-tick spike -> should NOT open an incident (debounced & suppressed)
        ev_spike = mon.step(bad)
        assert ev_spike["event"] in ("DEBOUNCING", "NORMAL")
        ev_recover = mon.step(nom)
        if ev_spike["event"] == "DEBOUNCING":
            assert ev_recover["event"] == "SUPPRESSED_SPIKE"
            assert ev_recover["suppressed_spikes"] >= 1

        # Sustained fault -> must open NEW_INCIDENT with root attribution
        opened = None
        for _ in range(12):
            ev = mon.step(bad)
            if ev["event"] == "NEW_INCIDENT":
                opened = ev["incident"]
                break
        assert opened is not None, f"{domain_id}: sustained stress failed to open incident"
        assert len(opened["root_subsystems"]) >= 1

        # Return to nominal -> RESOLVED
        resolved = False
        for _ in range(15):
            ev = mon.step(nom)
            if ev["event"] == "RESOLVED":
                resolved = True
                break
        assert resolved, f"{domain_id}: failed to resolve after returning to nominal"

        # Feature vector length check: (n_clusters + 1) * 21
        assert len(ev["features_noncollinear"]) == (len(prof.clusters) + 1) * 21

    print("[PASS] All 4 domain presets: spike suppression, incident lifecycle, and 21-dim feature extraction")


def test_walkforward_batch_and_auto_calibration():
    rng = np.random.default_rng(7)
    prof = get_domain_profile("industrial_iot")
    nom = _nominal_row(prof)
    bad = _stress_row(prof)

    # 80 baseline ticks + 15 stress ticks + 20 recovery ticks
    X_base = nom + rng.normal(0.0, 0.02, size=(80, prof.total_axes)) * np.maximum(np.abs(nom), 1.0)
    X_stress = bad + rng.normal(0.0, 0.01, size=(15, prof.total_axes)) * np.maximum(np.abs(nom), 1.0)
    X_rec = nom + rng.normal(0.0, 0.02, size=(20, prof.total_axes)) * np.maximum(np.abs(nom), 1.0)
    X = np.vstack([X_base, X_stress, X_rec])

    out = run_walkforward_batch(prof, X, warmup=50, refit_every=30, auto_tune=True)
    assert out["features"].shape == (len(X), (len(prof.clusters) + 1) * 21)
    assert float(out["risks"][82:95].mean()) > float(out["risks"][50:80].mean()) + 0.25
    assert "NEW_INCIDENT" in out["events"][80:95]
    print("[PASS] Walk-forward batch evaluation and causal calibration")


def test_custom_domain_without_explicit_bounds_and_persistence():
    custom = DomainProfile(
        domain_id="custom_demo",
        title="Custom Telemetry",
        clusters=[
            ClusterSpec(
                name="ClusterA",
                axes=[
                    AxisSpec("Metric1", "m1", PolarityMode.OneSidedHigh),
                    AxisSpec("Metric2", "m2", PolarityMode.OneSidedLow),
                ],
            )
        ],
    )
    rng = np.random.default_rng(123)
    hist = np.column_stack([rng.normal(10.0, 1.0, 60), rng.normal(50.0, 2.0, 60)])
    net = build_network_from_profile(custom, history_x=hist, auto_tune=True)

    # Round-trip JSON dict persistence
    net_reloaded = HierarchicalHypercubeNetwork.from_dict(net.to_dict())
    _, r1 = net.infer_flat([16.0, 40.0], [1.0, -2.0])
    _, r2 = net_reloaded.infer_flat([16.0, 40.0], [1.0, -2.0])
    assert abs(r1.system_risk - r2.system_risk) < 1e-9
    assert r1.system_risk > 0.65
    print("[PASS] Custom domain auto-bounds & JSON persistence")


def test_v4_order_invariance_centering_sparse_and_persistence():
    # 1. Order invariance check on 6 axes
    axes = [
        AxisConfigV4.from_bounds(f"A{i}", 0.0, 100.0, 10.0, PolarityMode.OneSidedHigh, center=50.0 + i * 3.0)
        for i in range(6)
    ]
    vals = [20.0, 40.0, 75.0, 82.0, 30.0, 90.0]
    dvals = [0.0, 2.0, 5.0, -1.0, 0.5, 4.0]
    eng_a = FuzzyHypercubeV4(axes)
    res_a = eng_a.infer(vals, dvals)

    perm = [5, 2, 0, 4, 1, 3]
    eng_b = FuzzyHypercubeV4([axes[p] for p in perm])
    res_b = eng_b.infer([vals[p] for p in perm], [dvals[p] for p in perm])
    assert abs(res_a.system_risk - res_b.system_risk) < 1e-9
    assert abs(res_a.internal_tension - res_b.internal_tension) < 1e-9
    assert abs(res_a.coherence - res_b.coherence) < 1e-9

    # 2. FixedPhysical must NOT re-center when calibrate_from_history runs
    lac = AxisConfigV4.from_bounds(
        "Lactate", 0.5, 4.5, 0.8, PolarityMode.OneSidedHigh, center=2.0, calibration_mode=CalibrationMode.FixedPhysical
    )
    eng_c = FuzzyHypercubeV4([lac])
    eng_c.calibrate_from_history(np.full((40, 1), 1.0))
    assert abs(eng_c.channels[0].center - 2.0) < 1e-9
    r_lac21 = eng_c.infer([2.1], [0.0])
    assert r_lac21.mu[0] > 0.50

    # 3. Sparse recency decay & HierarchicalNetworkV4 persistence
    net4 = HierarchicalNetworkV4(["Sub1", "Sub2"], [FuzzyHypercubeV4(axes[:3]), FuzzyHypercubeV4(axes[3:])])
    flt4 = MultiScaleFilter36V4(0.4, 0.05, n_subsystems=2)
    xs, dxs, st = flt4.step_flat(vals, [3, 3], obs_mask_flat=[True, True, True, False, False, False], dt_sec=1.0)
    assert st[1][0] == 1.0
    sr, mr = net4.infer_network(xs, dxs, stales=st)
    assert len(net4.extract_features(sr, mr)) == 3 * 28

    net4_re = HierarchicalNetworkV4.from_dict(net4.to_dict())
    _, mr_re = net4_re.infer_network(xs, dxs, stales=st)
    assert abs(mr.system_risk - mr_re.system_risk) < 1e-9

    # 4. IncidentManagerV4 MAD calibration floor check
    mgr4 = IncidentManagerV4()
    mgr4.auto_calibrate_thresholds(np.full(50, 0.05), min_high_floor=0.48)
    assert mgr4.high_threshold >= 0.48

    # 5. UniversalMonitor & run_walkforward_batch with engine_version="v4" (dense & full modes)
    from pipelines import UniversalMonitor, run_walkforward_batch

    prof = get_domain_profile("industrial_iot")
    nom = _nominal_row(prof)
    bad = _stress_row(prof)
    mon4 = UniversalMonitor(prof, instance_id="iot-v4", engine_version="v4", feature_mode="dense")
    for _ in range(5):
        r = mon4.step(nom)
        assert r["event"] == "NORMAL"
    assert len(r["features_noncollinear"]) == (len(prof.clusters) + 1) * 16

    X_seq = np.vstack([np.tile(nom, (60, 1)), np.tile(bad, (12, 1)), np.tile(nom, (15, 1))])
    out_v4_dense = run_walkforward_batch(prof, X_seq, warmup=40, engine_version="v4", feature_mode="dense")
    out_v4_full = run_walkforward_batch(prof, X_seq, warmup=40, engine_version="v4", feature_mode="full")
    assert out_v4_dense["features"].shape == (len(X_seq), (len(prof.clusters) + 1) * 16)
    assert out_v4_full["features"].shape == (len(X_seq), (len(prof.clusters) + 1) * 28)
    assert "NEW_INCIDENT" in out_v4_dense["events"][60:72]
    print("[PASS] V4.0 order invariance, fixed centering, sparse recency, MAD floor, streaming monitor, & persistence")


def test_v45_analytic_gradients_and_polarity_theorems():
    rng = np.random.default_rng(2026)
    cfgs = [
        [
            AxisConfigV4("H", center=1.0, scale_low=1.0, scale_high=1.5, polarity=PolarityMode.OneSidedHigh, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("L", center=5.0, scale_low=1.2, scale_high=1.0, polarity=PolarityMode.OneSidedLow, calibration_mode=CalibrationMode.AdaptiveBaseline),
            AxisConfigV4("S", center=0.0, scale_low=1.5, scale_high=1.5, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        ],
        [
            AxisConfigV4("H2", center=2.0, scale_low=0.8, scale_high=1.2, polarity=PolarityMode.OneSidedHigh, calibration_mode=CalibrationMode.FixedPhysical),
            AxisConfigV4("S2", center=3.0, scale_low=1.0, scale_high=1.0, polarity=PolarityMode.Symmetric, calibration_mode=CalibrationMode.AdaptiveBaseline),
        ],
    ]
    net = HierarchicalDiffNetworkV45(cfgs, prior_reg=0.03, head_l2=0.05)
    X = rng.normal(0.0, 1.0, size=(30, 5)) + np.array([1.2, 4.8, 0.3, 2.2, 3.1])
    dX = rng.normal(0.0, 0.3, size=(30, 5))
    y = (X[:, 0] - X[:, 1] + np.abs(X[:, 2]) > -3.5).astype(float)

    net.w_head = rng.normal(0.0, 0.5, size=net.feat_dim)
    net.b_head = 0.1
    _, grads = net.loss_and_grads(X, dX, y)

    eps = 1e-6
    max_err = 0.0
    # Numerical gradient check across all parameter tensors
    for idx in range(len(net.w_head)):
        orig = net.w_head[idx]
        net.w_head[idx] = orig + eps; lp, _ = net.loss_and_grads(X, dX, y)
        net.w_head[idx] = orig - eps; lm, _ = net.loss_and_grads(X, dX, y)
        net.w_head[idx] = orig
        max_err = max(max_err, abs(grads["w_head"][idx] - (lp - lm) / (2 * eps)))

    for b_idx, blk in enumerate(net.blocks):
        for pname in ("c_raw", "alpha", "beta", "eta", "xi", "zeta", "A"):
            arr = getattr(blk, pname)
            g_ana = grads["blocks"][b_idx][pname]
            it = np.nditer(arr, flags=["multi_index"], op_flags=["readwrite"])
            while not it.finished:
                mi = it.multi_index
                orig = float(arr[mi])
                arr[mi] = orig + eps; lp, _ = net.loss_and_grads(X, dX, y)
                arr[mi] = orig - eps; lm, _ = net.loss_and_grads(X, dX, y)
                arr[mi] = orig
                num = (lp - lm) / (2 * eps)
                max_err = max(max_err, abs(float(g_ana[mi]) - num))
                it.iternext()

    assert max_err < 1e-5, f"Analytic gradient mismatch: max_err={max_err}"

    # Verify Theorem 1 (Lipschitz) & Theorem 2 (Polarity invariance after Adam training)
    net.fit(X, dX, y, epochs=50, lr=0.05)
    lb = net.global_lipschitz_summary()
    assert lb["max_L_mu"] > 0.0 and lb["max_L_delta"] > 0.0 and np.isfinite(lb["max_L_delta"])

    # Check monotonicity on OneSidedHigh (axis 0) & OneSidedLow (axis 1)
    grid = np.linspace(-5.0, 10.0, 40)
    Xg = np.zeros((40, 5)); Xg[:, 0] = grid; Xg[:, 1] = 5.0
    Fg = net.encode(Xg, np.zeros_like(Xg))
    assert np.all(np.diff(Fg[:, 3]) >= -1e-9), "Theorem 2 violated on OneSidedHigh delta!"
    Xg2 = np.zeros((40, 5)); Xg2[:, 1] = grid; Xg2[:, 0] = 1.0
    Fg2 = net.encode(Xg2, np.zeros_like(Xg2))
    assert np.all(np.diff(Fg2[:, 4]) <= 1e-9), "Theorem 2 violated on OneSidedLow delta!"
    # Check FixedPhysical center invariance on block 1 axis 0
    assert abs(net.blocks[1].decode_params()["c"][0] - 2.0) < 1e-9
    print(f"[PASS] V4.5 exact analytic gradients (max_err={max_err:.2e}), Theorem 1 Lipschitz, & Theorem 2 monotonicity")


if __name__ == "__main__":
    test_presets_spike_suppression_and_incident_lifecycle()
    test_walkforward_batch_and_auto_calibration()
    test_custom_domain_without_explicit_bounds_and_persistence()
    test_v4_order_invariance_centering_sparse_and_persistence()
    test_v45_analytic_gradients_and_polarity_theorems()
    print("\nALL PLATFORM TESTS PASSED!")
