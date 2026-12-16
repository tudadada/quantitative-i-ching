"""Universal streaming monitor & walk-forward causal runner for V3.0 and V4.0."""

from typing import Any, Dict, List, Optional, Sequence, Union
import numpy as np

from core import (
    DomainProfile,
    HierarchicalHypercubeNetwork,
    HierarchicalNetworkV4,
    IncidentManager,
    IncidentManagerV4,
    MultiScaleFilter36,
    MultiScaleFilter36V4,
    build_network_from_profile,
    build_v4_network_from_profile,
    extract_noncollinear_features,
)


class UniversalMonitor:
    """Stateful streaming monitor wrapping filter + hierarchical hypercube + incident debouncer."""

    def __init__(
        self,
        profile: DomainProfile,
        network: Optional[Union[HierarchicalHypercubeNetwork, HierarchicalNetworkV4]] = None,
        instance_id: str = "default-unit",
        engine_version: str = "v3",
        feature_mode: Optional[str] = None,
    ):
        self.profile = profile
        self.instance_id = instance_id
        self.engine_version = engine_version.lower()
        assert self.engine_version in ("v3", "v4"), f"Unsupported engine_version '{engine_version}'"
        self.feature_mode = feature_mode or profile.feature_mode
        self.lexicon = profile.create_lexicon()

        if self.engine_version == "v4":
            self.flt: Union[MultiScaleFilter36, MultiScaleFilter36V4] = MultiScaleFilter36V4(
                alpha_fast=profile.alpha_fast,
                alpha_slow=profile.alpha_slow,
                n_subsystems=len(profile.clusters),
            )
            self.network: Union[HierarchicalHypercubeNetwork, HierarchicalNetworkV4] = (
                network if network is not None else build_v4_network_from_profile(profile)
            )
            self.incident_mgr: Union[IncidentManager, IncidentManagerV4] = IncidentManagerV4(
                high_threshold=profile.high_threshold,
                low_threshold=profile.low_threshold,
                open_streak_required=profile.open_streak_required,
                resolve_streak_required=profile.resolve_streak_required,
                lexicon=self.lexicon,
            )
        else:
            self.flt = profile.create_filter()
            self.network = network if network is not None else build_network_from_profile(profile, auto_tune=False)
            self.incident_mgr = IncidentManager(
                high_threshold=profile.high_threshold,
                low_threshold=profile.low_threshold,
                open_streak_required=profile.open_streak_required,
                resolve_streak_required=profile.resolve_streak_required,
                lexicon_mode="engineering",
            )
            self.incident_mgr.lexicon = self.lexicon

    def step(
        self,
        flat_values: Sequence[float],
        dt_sec: float = 1.0,
        top_k: int = 2,
        obs_mask_flat: Optional[Sequence[bool]] = None,
    ) -> Dict[str, Any]:
        """Processes one causal observation vector aligned with `profile.all_columns`."""
        if self.engine_version == "v4":
            assert isinstance(self.flt, MultiScaleFilter36V4)
            assert isinstance(self.network, HierarchicalNetworkV4)
            assert isinstance(self.incident_mgr, IncidentManagerV4)
            xs, dxs, stales = self.flt.step_flat(
                flat_values, self.profile.split_sizes, obs_mask_flat=obs_mask_flat, dt_sec=dt_sec
            )
            sub_results, macro_res = self.network.infer_network(xs, dxs, stales=stales, top_k=top_k)
            ev = self.incident_mgr.process_tick(self.instance_id, self.network, sub_results, macro_res)
            feats = self.network.extract_features(sub_results, macro_res, mode=self.feature_mode)
            coherence = round(float(macro_res.coherence), 4)
        else:
            assert isinstance(self.flt, MultiScaleFilter36)
            assert isinstance(self.network, HierarchicalHypercubeNetwork)
            assert isinstance(self.incident_mgr, IncidentManager)
            xs, dxs = self.flt.step_flat(flat_values, self.profile.split_sizes, dt_sec=dt_sec)
            sub_results, macro_res = self.network.infer_network(xs, dxs, top_k=top_k)
            ev = self.incident_mgr.process_tick(self.instance_id, self.network, sub_results, macro_res)
            feats = extract_noncollinear_features(sub_results, macro_res)
            coherence = round(float(macro_res.structural_harmony), 4)

        return {
            "event": ev["event"],
            "risk": ev["risk"],
            "internal_tension": round(float(macro_res.internal_tension), 4),
            "structural_harmony": coherence,
            "polarity_balance": round(float(macro_res.polarity_balance), 4),
            "high_streak": ev["high_streak"],
            "suppressed_spikes": ev["suppressed_spikes"],
            "incident": ev["incident"],
            "subsystems": [
                {
                    "name": name,
                    "risk": round(float(sr.system_risk), 4),
                    "tension": round(float(sr.internal_tension), 4),
                }
                for name, sr in sub_results
            ],
            "features_noncollinear": feats,
        }

    def calibrate_baseline(
        self,
        history_x: np.ndarray,
        auto_tune: bool = True,
        tune_epochs: int = 5,
        calibrate_thresholds: bool = True,
        min_high_floor: float = 0.48,
    ) -> None:
        """Calibrates engine bounds & hysteresis thresholds causally from clean history."""
        X = np.asarray(history_x, dtype=float)
        dX = np.zeros_like(X)
        if len(X) > 1:
            dX[1:] = X[1:] - X[:-1]

        if self.engine_version == "v4":
            self.network = build_v4_network_from_profile(
                self.profile, history_x=X, history_dx=dX, force_recenter=auto_tune
            )
            if calibrate_thresholds and len(X) >= 20:
                cal_flt = MultiScaleFilter36V4(
                    alpha_fast=self.profile.alpha_fast,
                    alpha_slow=self.profile.alpha_slow,
                    n_subsystems=len(self.profile.clusters),
                )
                risks: List[float] = []
                for row in X:
                    xs, dxs, st = cal_flt.step_flat(row, self.profile.split_sizes, dt_sec=1.0)
                    _, mac = self.network.infer_network(xs, dxs, stales=st, top_k=1)
                    risks.append(float(mac.system_risk))
                assert isinstance(self.incident_mgr, IncidentManagerV4)
                self.incident_mgr.auto_calibrate_thresholds(
                    risks[min(10, len(risks) // 4) :], min_high_floor=min_high_floor
                )
        else:
            self.network = build_network_from_profile(
                self.profile, history_x=X, history_dx=dX, auto_tune=auto_tune, tune_epochs=tune_epochs
            )
            if calibrate_thresholds and len(X) >= 20:
                cal_flt = self.profile.create_filter()
                risks = []
                for row in X:
                    xs, dxs = cal_flt.step_flat(row, self.profile.split_sizes, dt_sec=1.0)
                    _, mac = self.network.infer_network(xs, dxs, top_k=1)
                    risks.append(float(mac.system_risk))
                assert isinstance(self.incident_mgr, IncidentManager)
                self.incident_mgr.auto_calibrate_thresholds(risks[min(10, len(risks) // 4) :])


def run_walkforward_batch(
    profile: DomainProfile,
    X: np.ndarray,
    warmup: int = 60,
    refit_every: int = 0,
    auto_tune: bool = True,
    dt_sec: float = 1.0,
    engine_version: str = "v3",
    feature_mode: Optional[str] = None,
    obs_mask: Optional[np.ndarray] = None,
) -> Dict[str, Any]:
    """Runs strictly causal step-by-step monitoring over a matrix X of shape (T, total_axes)."""
    X_arr = np.asarray(X, dtype=float)
    assert X_arr.ndim == 2 and X_arr.shape[1] == profile.total_axes
    n_steps = len(X_arr)

    dX_arr = np.zeros_like(X_arr)
    if n_steps > 1:
        dX_arr[1:] = X_arr[1:] - X_arr[:-1]

    fmode = feature_mode or profile.feature_mode
    monitor = UniversalMonitor(
        profile,
        instance_id=f"{profile.domain_id}-batch",
        engine_version=engine_version,
        feature_mode=fmode,
    )
    if warmup > 0 and n_steps > warmup:
        monitor.calibrate_baseline(X_arr[:warmup], auto_tune=auto_tune, calibrate_thresholds=True)

    if engine_version.lower() == "v4":
        per_unit = 16 if fmode == "dense" else 28
    else:
        per_unit = 21
    feat_dim = (len(profile.clusters) + 1) * per_unit
    risks = np.zeros(n_steps, dtype=float)
    tensions = np.zeros(n_steps, dtype=float)
    events: List[str] = []
    features = np.zeros((n_steps, feat_dim), dtype=float)

    for t in range(n_steps):
        if refit_every > 0 and t >= warmup and (t - warmup) % refit_every == 0 and t >= 20:
            start = max(0, t - max(warmup, 20))
            if engine_version.lower() == "v4":
                monitor.network = build_v4_network_from_profile(
                    profile,
                    history_x=X_arr[start:t],
                    history_dx=dX_arr[start:t],
                    force_recenter=auto_tune,
                )
            else:
                monitor.network = build_network_from_profile(
                    profile,
                    history_x=X_arr[start:t],
                    history_dx=dX_arr[start:t],
                    auto_tune=auto_tune,
                )
        m_t = None if obs_mask is None else obs_mask[t]
        out = monitor.step(X_arr[t], dt_sec=dt_sec, top_k=1, obs_mask_flat=m_t)
        risks[t] = out["risk"]
        tensions[t] = out["internal_tension"]
        events.append(out["event"])
        features[t] = out["features_noncollinear"]

    return {
        "risks": risks,
        "tensions": tensions,
        "events": events,
        "features": features,
        "suppressed_spikes": monitor.incident_mgr.suppressed_spikes,
        "active_incidents": len(monitor.incident_mgr.active_incidents),
        "history_incidents": len(monitor.incident_mgr.history_incidents),
    }
