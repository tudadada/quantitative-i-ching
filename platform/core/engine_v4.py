"""Hierarchical Fuzzy Hypercube Dynamical Engine v4.0.

Upgrades over v3.0 based on cross-domain empirical diagnostics (SKAB, PhysioNet ICU, USGS Water):
1. Explicit Threshold Centering (`center`, `scale_low`, `scale_high`): mu=0.5 sits at the real
   operational/clinical decision boundary instead of 0.5*(min+max).
2. Explicit CalibrationMode (`FixedPhysical` vs `AdaptiveBaseline`): prevents seasonal rolling
   re-centering from destroying absolute physical thresholds (e.g., DO < 5.0, Lactate > 2.0).
3. Robust Quantile/MAD Calibration (replaces v3.0 `target_calm=0.12` loop & uncalibrated OneSided bounds).
4. Order-Invariant Core & Coherence Metrics (removes v3.0 hardcoded index `[1,2,3,2,3,4]` bias).
5. Native Sparse/Irregular Telemetry Support (optional observation mask & exponential recency decay).
6. Clean Non-Collinear Feature Vector (eliminates redundant bilinear `quad_weights` from core readout).
"""

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np

from .engine_v3 import CouplingMode, PolarityMode, QuadPhaseState
from .lexicon import HEX_BITS_STR, SemanticLexicon, get_lexicon


class CalibrationMode(str, Enum):
    FixedPhysical = "fixed_physical"
    AdaptiveBaseline = "adaptive_baseline"


@dataclass
class AxisConfigV4:
    """Configuration for 1 axis in FuzzyHypercubeV4."""

    name: str
    center: float = 0.0
    scale_low: float = 1.0
    scale_high: float = 1.0
    max_rate: float = 1.0
    steepness: float = 3.0
    weight_extreme: float = 0.88
    weight_rate: float = 0.35
    axis_weight: float = 1.0
    polarity: PolarityMode = PolarityMode.Symmetric
    calibration_mode: CalibrationMode = CalibrationMode.FixedPhysical
    baseline_ema: float = 0.0
    baseline_mad: float = 1.0
    recency_tau: float = 6.0
    active: bool = True

    @classmethod
    def from_bounds(
        cls,
        name: str,
        min_val: float,
        max_val: float,
        max_rate: float = 1.0,
        polarity: PolarityMode = PolarityMode.Symmetric,
        center: Optional[float] = None,
        steepness: float = 3.0,
        calibration_mode: CalibrationMode = CalibrationMode.FixedPhysical,
        axis_weight: float = 1.0,
    ) -> "AxisConfigV4":
        mid = 0.5 * (min_val + max_val) if center is None else float(center)
        s_lo = max(mid - min_val, 1e-6)
        s_hi = max(max_val - mid, 1e-6)
        return cls(
            name=name,
            center=float(mid),
            scale_low=float(s_lo),
            scale_high=float(s_hi),
            max_rate=max(float(max_rate), 1e-6),
            steepness=float(steepness),
            axis_weight=float(axis_weight),
            polarity=polarity,
            calibration_mode=calibration_mode,
            baseline_ema=float(mid),
            baseline_mad=float(0.5 * (s_lo + s_hi) / 3.0),
            active=True,
        )

    def normalized_signed_dev(self, x: float) -> float:
        """Asymmetric signed deviation centered at `self.center` (0 at center, +/-1 at scale)."""
        diff = float(x) - self.center
        denom = self.scale_high if diff >= 0.0 else self.scale_low
        return diff / max(denom, 1e-9)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "center": float(self.center),
            "scale_low": float(self.scale_low),
            "scale_high": float(self.scale_high),
            "max_rate": float(self.max_rate),
            "steepness": float(self.steepness),
            "weight_extreme": float(self.weight_extreme),
            "weight_rate": float(self.weight_rate),
            "axis_weight": float(self.axis_weight),
            "polarity": self.polarity.value,
            "calibration_mode": self.calibration_mode.value,
            "baseline_ema": float(self.baseline_ema),
            "baseline_mad": float(self.baseline_mad),
            "recency_tau": float(self.recency_tau),
            "active": bool(self.active),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "AxisConfigV4":
        return cls(
            name=d["name"],
            center=float(d["center"]),
            scale_low=float(d["scale_low"]),
            scale_high=float(d["scale_high"]),
            max_rate=float(d["max_rate"]),
            steepness=float(d.get("steepness", 3.0)),
            weight_extreme=float(d.get("weight_extreme", 0.88)),
            weight_rate=float(d.get("weight_rate", 0.35)),
            axis_weight=float(d.get("axis_weight", 1.0)),
            polarity=PolarityMode(d.get("polarity", "symmetric")),
            calibration_mode=CalibrationMode(d.get("calibration_mode", "fixed_physical")),
            baseline_ema=float(d.get("baseline_ema", d["center"])),
            baseline_mad=float(d.get("baseline_mad", 1.0)),
            recency_tau=float(d.get("recency_tau", 6.0)),
            active=bool(d.get("active", True)),
        )


def _extreme_pressure_v4(polarity: PolarityMode, mu: float) -> float:
    m = float(np.clip(mu, 0.0, 1.0))
    if polarity == PolarityMode.Symmetric:
        return float((2.0 * abs(m - 0.5)) ** 2.2)
    if polarity == PolarityMode.OneSidedHigh:
        # Smoothly ramps across mu=0.5 (decision center) and approaches 1.0 near upper tail
        return float(m ** 2.0)
    return float((1.0 - m) ** 2.0)


class MultiScaleFilterV4:
    """Causal multi-scale filter with optional slow-drift tracking and sparse observation recency."""

    def __init__(
        self,
        alpha_fast: float = 0.35,
        alpha_slow: float = 0.03,
        drift_alpha: float = 0.0,
        n_axes: int = 6,
    ):
        self.alpha_fast = float(np.clip(alpha_fast, 0.01, 1.0))
        self.alpha_slow = float(np.clip(alpha_slow, 0.001, 0.5))
        self.drift_alpha = float(np.clip(drift_alpha, 0.0, 0.1))
        self.n_axes = n_axes
        self.initialized = np.zeros(n_axes, dtype=bool)
        self.ema_fast = np.zeros(n_axes, dtype=float)
        self.ema_slow = np.zeros(n_axes, dtype=float)
        self.ema_var = np.zeros(n_axes, dtype=float)
        self.steps_since_obs = np.zeros(n_axes, dtype=float)

    def step(
        self,
        raw_x: Sequence[float],
        obs_mask: Optional[Sequence[bool]] = None,
        dt_sec: float = 1.0,
    ) -> Dict[str, np.ndarray]:
        dt = float(dt_sec) if np.isfinite(dt_sec) and dt_sec > 1e-9 else 1.0
        raw_arr = np.asarray(raw_x, dtype=float)
        n = min(len(raw_arr), self.n_axes)
        dx_dt = np.zeros(self.n_axes, dtype=float)

        for i in range(n):
            xi = raw_arr[i]
            is_obs = bool(np.isfinite(xi)) and (True if obs_mask is None else bool(obs_mask[i]))
            if not is_obs:
                self.steps_since_obs[i] += dt
                # Decay derivative smoothly toward 0 when sensor is stale/unmeasured
                continue

            self.steps_since_obs[i] = 0.0
            if not self.initialized[i]:
                self.ema_fast[i] = xi
                self.ema_slow[i] = xi
                self.initialized[i] = True
                continue

            prev_f = self.ema_fast[i]
            next_f = self.alpha_fast * xi + (1.0 - self.alpha_fast) * prev_f
            self.ema_fast[i] = next_f
            self.ema_slow[i] = self.alpha_slow * xi + (1.0 - self.alpha_slow) * self.ema_slow[i]
            diff = xi - next_f
            self.ema_var[i] = self.alpha_fast * (diff * diff) + (1.0 - self.alpha_fast) * self.ema_var[i]
            dx_dt[i] = (next_f - prev_f) / dt

        return {
            "x_fast": self.ema_fast.copy(),
            "dx_dt": dx_dt,
            "drift": self.ema_fast - self.ema_slow,
            "rolling_std": np.sqrt(np.maximum(self.ema_var, 0.0)),
            "steps_since_obs": self.steps_since_obs.copy(),
        }


class MultiScaleFilter36V4:
    """Synchronized streaming filter for 1..6 subsystems (up to 36 channels) with recency tracking."""

    def __init__(self, alpha_fast: float = 0.35, alpha_slow: float = 0.03, n_subsystems: int = 6):
        self.n_subsystems = min(max(n_subsystems, 1), 6)
        self.filters = [MultiScaleFilterV4(alpha_fast, alpha_slow, n_axes=6) for _ in range(6)]

    def step_flat(
        self,
        flat_x: Sequence[float],
        split_sizes: Sequence[int],
        obs_mask_flat: Optional[Sequence[bool]] = None,
        dt_sec: float = 1.0,
    ) -> Tuple[List[np.ndarray], List[np.ndarray], List[np.ndarray]]:
        arr = np.asarray(flat_x, dtype=float)
        mask_arr = None if obs_mask_flat is None else np.asarray(obs_mask_flat, dtype=bool)
        xs, dxs, stales = [], [], []
        offset = 0
        for k, sz in enumerate(split_sizes[:6]):
            chunk = arr[offset : offset + sz]
            m_chunk = None if mask_arr is None else mask_arr[offset : offset + sz]
            offset += sz
            out = self.filters[k].step(chunk, obs_mask=m_chunk, dt_sec=dt_sec)
            xs.append(out["x_fast"][:sz])
            dxs.append(out["dx_dt"][:sz])
            stales.append(out["steps_since_obs"][:sz])
        return xs, dxs, stales


@dataclass
class HyperStateResultV4:
    mu: np.ndarray
    delta: np.ndarray
    signed_dev: np.ndarray
    recency: np.ndarray
    quad_states: List[QuadPhaseState]
    top_primary: List[Tuple[int, float]]
    polarity_balance: float
    internal_tension: float
    coherence: float
    system_risk: float
    peak_delta: float

    def to_feature_vector(self) -> np.ndarray:
        """Strictly non-collinear 28-dim vector: mu(6)+delta(6)+signed_dev(6)+recency(6)+4 scalars."""
        return np.concatenate([
            self.mu,
            self.delta,
            np.tanh(self.signed_dev),
            self.recency,
            np.array([self.internal_tension, self.coherence, self.polarity_balance, self.system_risk], dtype=float),
        ])

    def to_dense_feature_vector(self) -> np.ndarray:
        """Compact 16-dim vector for dense/low-sample regimes: mu(6)+delta(6)+4 scalars."""
        return np.concatenate([
            self.mu,
            self.delta,
            np.array([self.internal_tension, self.coherence, self.polarity_balance, self.system_risk], dtype=float),
        ])

    def to_dict(
        self,
        channel_names: Sequence[str],
        lexicon: Optional[SemanticLexicon] = None,
        active_mask: Optional[Sequence[bool]] = None,
    ) -> Dict[str, Any]:
        lex = lexicon or get_lexicon("engineering")
        mask = list(active_mask) if active_mask is not None else [True] * 6
        p_mask, p_w = self.top_primary[0]
        return {
            "system_risk": round(float(self.system_risk), 4),
            "internal_tension": round(float(self.internal_tension), 4),
            "coherence": round(float(self.coherence), 4),
            "polarity_balance": round(float(self.polarity_balance), 4),
            "peak_delta": round(float(self.peak_delta), 4),
            "primary_regime": {
                "mask": int(p_mask),
                "bits": HEX_BITS_STR[p_mask],
                "name": lex.regime_name(p_mask),
                "symbol": lex.regime_symbol(p_mask),
                "confidence": round(float(p_w), 4),
            },
            "axes": [
                {
                    "index": i + 1,
                    "name": channel_names[i],
                    "mu": round(float(self.mu[i]), 4),
                    "delta": round(float(self.delta[i]), 4),
                    "signed_dev": round(float(self.signed_dev[i]), 4),
                    "recency": round(float(self.recency[i]), 4),
                    "quad_state": lex.quad_label(int(self.quad_states[i])),
                }
                for i in range(6)
                if mask[i]
            ],
        }


class FuzzyHypercubeV4:
    """Order-Invariant 1..6-Axis Fuzzy Hypercube v4.0 with explicit threshold centering & robust calibration."""

    def __init__(
        self,
        channels: Sequence[AxisConfigV4],
        coupling_mode: CouplingMode = CouplingMode.StructuralPriorBlend,
    ):
        assert 1 <= len(channels) <= 6, "Engine supports between 1 and 6 axes."
        padded = list(channels)
        while len(padded) < 6:
            padded.append(AxisConfigV4(name=f"_unused_{len(padded)}", active=False))
        self.channels: List[AxisConfigV4] = padded
        self.coupling_mode = coupling_mode
        # Order-invariant uniform mild prior (instead of arbitrary index-dependent coupling)
        self.coupling_matrix = self._uniform_prior()
        self._zero_inactive_coupling()

    def _uniform_prior(self) -> np.ndarray:
        w = np.full((6, 6), 0.08, dtype=float)
        np.fill_diagonal(w, 1.0)
        return w

    def _zero_inactive_coupling(self) -> None:
        for i in range(6):
            if not self.channels[i].active:
                self.coupling_matrix[i, :] = 0.0
                self.coupling_matrix[:, i] = 0.0
                self.coupling_matrix[i, i] = 1.0

    def active_mask(self) -> np.ndarray:
        return np.array([c.active for c in self.channels], dtype=bool)

    def active_count(self) -> int:
        return int(sum(1 for c in self.channels if c.active))

    def _expand_input(self, vals: Optional[Sequence[float]], default_val: float) -> np.ndarray:
        if vals is None:
            return np.full(6, default_val, dtype=float)
        arr = np.asarray(vals, dtype=float)
        if len(arr) == 6:
            return arr
        out = np.full(6, default_val, dtype=float)
        active_indices = [i for i, c in enumerate(self.channels) if c.active]
        for src_i, dst_i in enumerate(active_indices):
            if src_i < len(arr):
                out[dst_i] = arr[src_i]
        return out

    def calibrate_from_history(
        self,
        history_x: np.ndarray,
        history_dx: Optional[np.ndarray] = None,
        force_recenter: bool = False,
    ) -> None:
        """Robust Median/MAD quantile calibration respecting CalibrationMode."""
        X_in = np.asarray(history_x, dtype=float)
        if len(X_in) < 10:
            return
        dX_in = np.zeros_like(X_in) if history_dx is None else np.asarray(history_dx, dtype=float)

        if X_in.shape[1] != 6:
            X = np.zeros((len(X_in), 6), dtype=float)
            dX = np.zeros((len(X_in), 6), dtype=float)
            active_indices = [i for i, c in enumerate(self.channels) if c.active]
            for src_i, dst_i in enumerate(active_indices):
                if src_i < X_in.shape[1]:
                    X[:, dst_i] = X_in[:, src_i]
                    dX[:, dst_i] = dX_in[:, src_i]
        else:
            X, dX = X_in, dX_in

        for i, ch in enumerate(self.channels):
            if not ch.active:
                continue
            col = X[:, i]
            col = col[np.isfinite(col)]
            dcol = dX[:, i]
            dcol = dcol[np.isfinite(dcol)]
            if len(col) < 10:
                continue

            med = float(np.median(col))
            mad = max(float(np.median(np.abs(col - med))) * 1.4826, float(np.std(col)) * 0.5, 1e-6)
            ch.baseline_ema = med
            ch.baseline_mad = mad

            if ch.calibration_mode == CalibrationMode.AdaptiveBaseline or force_recenter:
                short_win = len(col) < 150
                if ch.polarity == PolarityMode.Symmetric:
                    ch.center = med
                    raw_lo = med - float(np.quantile(col, 0.02))
                    raw_hi = float(np.quantile(col, 0.98)) - med
                    if short_win:
                        raw_lo = min(raw_lo, 4.0 * mad)
                        raw_hi = min(raw_hi, 4.0 * mad)
                    ch.scale_low = float(max(raw_lo, 3.0 * mad))
                    ch.scale_high = float(max(raw_hi, 3.0 * mad))
                elif ch.polarity == PolarityMode.OneSidedHigh:
                    # Place decision center (mu=0.5) at med + 2.0*mad (above nominal baseline!)
                    ch.center = med + 2.0 * mad
                    ch.scale_low = max(2.0 * mad, 1e-6)
                    raw_hi = float(np.quantile(col, 0.99)) - ch.center
                    if short_win:
                        raw_hi = min(raw_hi, 3.5 * mad)
                    ch.scale_high = max(raw_hi, 2.5 * mad, 1e-6)
                else:  # OneSidedLow
                    ch.center = med - 2.0 * mad
                    raw_lo = ch.center - float(np.quantile(col, 0.01))
                    if short_win:
                        raw_lo = min(raw_lo, 3.5 * mad)
                    ch.scale_low = max(raw_lo, 2.5 * mad, 1e-6)
                    ch.scale_high = max(2.0 * mad, 1e-6)
                if len(dcol) >= 5:
                    rate_q = float(np.quantile(np.abs(dcol), 0.98)) * 2.5
                    if short_win:
                        rate_q = min(rate_q, 4.0 * mad)
                    ch.max_rate = max(rate_q, mad * 0.5, 1e-6)

        # Empirical correlation coupling on finite rows
        valid = np.all(np.isfinite(X), axis=1)
        if valid.sum() >= 10:
            prior = self._uniform_prior()
            with np.errstate(divide="ignore", invalid="ignore"):
                corr_mat = np.nan_to_num(np.abs(np.corrcoef(X[valid], rowvar=False)), nan=0.0)
            for i in range(6):
                for j in range(6):
                    if i == j:
                        self.coupling_matrix[i, j] = 1.0
                    elif not (self.channels[i].active and self.channels[j].active):
                        self.coupling_matrix[i, j] = 0.0
                    else:
                        corr = float(np.clip(corr_mat[i, j], 0.0, 1.0))
                        if self.coupling_mode == CouplingMode.StructuralPriorBlend:
                            self.coupling_matrix[i, j] = 0.50 * prior[i, j] + 0.50 * (0.25 * corr)
                        else:
                            self.coupling_matrix[i, j] = 0.25 * corr

    def _locate_on_hypercube(self, s: np.ndarray, top_k: int) -> List[Tuple[int, float]]:
        k = min(max(top_k, 0), 64)
        if k == 0:
            return []
        masks = np.arange(64, dtype=int)
        bits = ((masks[:, None] >> np.arange(6)[None, :]) & 1).astype(float)
        line_sim = bits * s[None, :] + (1.0 - bits) * (1.0 - s[None, :])
        weights = np.prod(line_sim, axis=1)
        order = np.argsort(-weights, kind="stable")[:k]
        return [(int(masks[idx]), float(weights[idx])) for idx in order]

    def _finalize(
        self,
        mu_in: np.ndarray,
        raw_delta_in: np.ndarray,
        signed_dev: np.ndarray,
        recency: np.ndarray,
        top_k: int,
    ) -> HyperStateResultV4:
        active = self.active_mask()
        mu = np.where(active, np.clip(mu_in, 0.0, 1.0), 0.5)
        raw_clean = np.where(active, np.clip(raw_delta_in, 0.0, 1.0), 0.0)

        w = np.maximum(np.nan_to_num(self.coupling_matrix, nan=0.0), 0.0)
        w_sum = np.maximum(w.sum(axis=1), 1e-9)
        coupled = (w @ raw_clean) / w_sum
        delta = np.maximum(raw_clean, np.clip(0.82 * raw_clean + 0.18 * coupled, 0.0, 1.0))
        delta = np.where(active, delta, 0.0)

        yang = mu
        yin = 1.0 - yang
        mov = delta
        stat = 1.0 - mov
        qw = np.column_stack([yin * mov, yin * stat, yang * stat, yang * mov])
        quad_states = [QuadPhaseState(int(np.argmax(qw[i]))) for i in range(6)]

        # Order-invariant weighted aggregation over active axes
        ax_w = np.array([c.axis_weight if c.active else 0.0 for c in self.channels], dtype=float)
        ax_w_sum = max(float(ax_w.sum()), 1e-9)
        w_norm = ax_w / ax_w_sum

        act_delta = delta[active]
        act_mu = mu[active]
        w_act = w_norm[active]

        w_mean_delta = float(np.sum(w_act * act_delta))
        peak_delta = float(np.max(act_delta)) if len(act_delta) > 0 else 0.0
        #RMS-style pressure + peak escalation (order invariant!)
        rms_delta = float(np.sqrt(np.sum(w_act * (act_delta ** 2))))
        system_risk = float(np.clip(0.50 * w_mean_delta + 0.25 * rms_delta + 0.25 * peak_delta, 0.0, 1.0))

        # Internal tension: fraction/intensity of synchronized multi-axis elevation
        elevated_mass = float(np.sum(w_act * np.clip((act_delta - 0.20) / 0.50, 0.0, 1.0)))
        internal_tension = float(np.clip(0.60 * rms_delta + 0.40 * elevated_mass, 0.0, 1.0))

        # Coherence: 1 - normalized dispersion across active deltas when stressed
        coherence = float(np.clip(1.0 - 2.0 * float(np.std(act_delta)), 0.0, 1.0)) if len(act_delta) > 1 else 1.0
        n_act = max(int(active.sum()), 1)
        polarity_balance = float(np.clip(1.0 - abs(float((act_mu - 0.5).sum())) / (0.5 * n_act), 0.0, 1.0))

        return HyperStateResultV4(
            mu=mu,
            delta=delta,
            signed_dev=np.where(active, signed_dev, 0.0),
            recency=np.where(active, recency, 0.0),
            quad_states=quad_states,
            top_primary=self._locate_on_hypercube(mu, top_k),
            polarity_balance=polarity_balance,
            internal_tension=internal_tension,
            coherence=coherence,
            system_risk=system_risk,
            peak_delta=peak_delta,
        )

    def infer(
        self,
        x: Sequence[float],
        dx_dt: Sequence[float],
        steps_since_obs: Optional[Sequence[float]] = None,
        top_k: int = 2,
    ) -> HyperStateResultV4:
        x6 = self._expand_input(x, 0.0)
        dx6 = self._expand_input(dx_dt, 0.0)
        stale6 = self._expand_input(steps_since_obs, 0.0)

        mu = np.full(6, 0.5, dtype=float)
        raw_delta = np.zeros(6, dtype=float)
        signed_dev = np.zeros(6, dtype=float)
        recency = np.ones(6, dtype=float)

        for i, ch in enumerate(self.channels):
            if not ch.active:
                continue
            xi = float(x6[i]) if np.isfinite(x6[i]) else ch.center
            dxi = float(dx6[i]) if np.isfinite(dx6[i]) else 0.0
            sdev = ch.normalized_signed_dev(xi)
            signed_dev[i] = float(np.clip(sdev, -6.0, 6.0))
            mu_i = float(1.0 / (1.0 + np.exp(-np.clip(ch.steepness * sdev, -30.0, 30.0))))
            mu[i] = mu_i
            ext_p = _extreme_pressure_v4(ch.polarity, mu_i)
            r_abs = float(np.clip(abs(dxi) / max(ch.max_rate, 1e-9), 0.0, 1.0))
            recency[i] = float(np.exp(-max(stale6[i], 0.0) / max(ch.recency_tau, 1e-6)))
            # Damp dynamic velocity contribution if observation is stale
            r_eff = r_abs * recency[i]
            raw_delta[i] = float(
                np.clip(1.0 - (1.0 - ch.weight_extreme * ext_p) * (1.0 - ch.weight_rate * r_eff), 0.0, 1.0)
            )

        return self._finalize(mu, raw_delta, signed_dev, recency, top_k=top_k)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "channels": [c.to_dict() for c in self.channels],
            "coupling_mode": self.coupling_mode.value,
            "coupling_matrix": self.coupling_matrix.tolist(),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FuzzyHypercubeV4":
        ch = [AxisConfigV4.from_dict(c) for c in d["channels"]]
        mode = CouplingMode(d.get("coupling_mode", CouplingMode.StructuralPriorBlend.value))
        obj = cls(ch, coupling_mode=mode)
        obj.coupling_matrix = np.asarray(d["coupling_matrix"], dtype=float)
        return obj


class HierarchicalNetworkV4:
    """Hierarchical 1..6 Subsystems -> 1 Macro Hypercube v4.0 (order-invariant, zero-dilution)."""

    def __init__(
        self,
        subsystem_names: Sequence[str],
        subsystems: Sequence[FuzzyHypercubeV4],
        split_sizes: Optional[Sequence[int]] = None,
    ):
        assert 1 <= len(subsystems) <= 6 and len(subsystem_names) == len(subsystems)
        self.n_active_subsystems = len(subsystems)
        self.subsystem_names = list(subsystem_names)
        self.subsystems = list(subsystems)
        self.split_sizes = list(split_sizes) if split_sizes is not None else [s.active_count() for s in self.subsystems]

        macro_axes = [
            AxisConfigV4.from_bounds(
                name, min_val=0.0, max_val=1.0, max_rate=0.5, polarity=PolarityMode.OneSidedHigh, center=0.45
            )
            for name in self.subsystem_names
        ]
        self.macro_engine = FuzzyHypercubeV4(macro_axes, CouplingMode.StructuralPriorBlend)

    def calibrate_all(
        self,
        history_flat: np.ndarray,
        history_dx_flat: Optional[np.ndarray] = None,
        force_recenter: bool = False,
    ) -> None:
        X = np.asarray(history_flat, dtype=float)
        dX = np.zeros_like(X) if history_dx_flat is None else np.asarray(history_dx_flat, dtype=float)
        offset = 0
        for k, sz in enumerate(self.split_sizes):
            self.subsystems[k].calibrate_from_history(
                X[:, offset : offset + sz], dX[:, offset : offset + sz], force_recenter=force_recenter
            )
            offset += sz

    def infer_network(
        self,
        inputs: Sequence[Sequence[float]],
        rates: Sequence[Sequence[float]],
        stales: Optional[Sequence[Sequence[float]]] = None,
        top_k: int = 2,
    ) -> Tuple[List[Tuple[str, HyperStateResultV4]], HyperStateResultV4]:
        sub_results: List[Tuple[str, HyperStateResultV4]] = []
        macro_mu = np.full(6, 0.5, dtype=float)
        macro_delta = np.zeros(6, dtype=float)
        macro_sdev = np.zeros(6, dtype=float)
        macro_rec = np.ones(6, dtype=float)

        for k in range(self.n_active_subsystems):
            sub = self.subsystems[k]
            st_k = None if stales is None else stales[k]
            sub_res = sub.infer(inputs[k], rates[k], steps_since_obs=st_k, top_k=top_k)
            act = sub.active_mask()
            macro_mu[k] = float(np.mean(sub_res.mu[act]))
            macro_delta[k] = float(np.clip(0.75 * sub_res.system_risk + 0.25 * sub_res.internal_tension, 0.0, 1.0))
            macro_sdev[k] = float(np.mean(np.abs(sub_res.signed_dev[act])))
            macro_rec[k] = float(np.mean(sub_res.recency[act]))
            sub_results.append((self.subsystem_names[k], sub_res))

        macro_res = self.macro_engine._finalize(macro_mu, macro_delta, macro_sdev, macro_rec, top_k=top_k)
        act_md = macro_res.delta[: self.n_active_subsystems]
        macro_res.system_risk = float(np.clip(0.35 * float(np.mean(act_md)) + 0.65 * float(np.max(act_md)), 0.0, 1.0))
        return sub_results, macro_res

    def infer_flat(
        self,
        flat_x: Sequence[float],
        flat_dx: Optional[Sequence[float]] = None,
        flat_stale: Optional[Sequence[float]] = None,
        top_k: int = 2,
    ) -> Tuple[List[Tuple[str, HyperStateResultV4]], HyperStateResultV4]:
        x_arr = np.asarray(flat_x, dtype=float)
        dx_arr = np.zeros_like(x_arr) if flat_dx is None else np.asarray(flat_dx, dtype=float)
        st_arr = None if flat_stale is None else np.asarray(flat_stale, dtype=float)
        inputs, rates, stales = [], [], []
        offset = 0
        for sz in self.split_sizes:
            inputs.append(x_arr[offset : offset + sz])
            rates.append(dx_arr[offset : offset + sz])
            if st_arr is not None:
                stales.append(st_arr[offset : offset + sz])
            offset += sz
        return self.infer_network(inputs, rates, stales=stales if st_arr is not None else None, top_k=top_k)

    def extract_features(
        self,
        sub_results: Sequence[Tuple[str, HyperStateResultV4]],
        macro_res: HyperStateResultV4,
        mode: str = "full",
    ) -> np.ndarray:
        """Extracts non-collinear features ('full' = 28 dims/unit with recency, 'dense' = 16 dims/unit)."""
        if mode == "dense":
            chunks = [sr.to_dense_feature_vector() for _, sr in sub_results]
            chunks.append(macro_res.to_dense_feature_vector())
        else:
            chunks = [sr.to_feature_vector() for _, sr in sub_results]
            chunks.append(macro_res.to_feature_vector())
        return np.concatenate(chunks)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "version": "4.0",
            "subsystem_names": self.subsystem_names,
            "split_sizes": self.split_sizes,
            "subsystems": [s.to_dict() for s in self.subsystems],
            "macro_engine": self.macro_engine.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "HierarchicalNetworkV4":
        subs = [FuzzyHypercubeV4.from_dict(s) for s in d["subsystems"]]
        obj = cls(d["subsystem_names"], subs, split_sizes=d.get("split_sizes"))
        obj.macro_engine = FuzzyHypercubeV4.from_dict(d["macro_engine"])
        return obj


class IncidentManagerV4:
    """Alert Debouncer v4.0 with robust Median/MAD threshold calibration & hysteresis."""

    def __init__(
        self,
        high_threshold: float = 0.55,
        low_threshold: float = 0.35,
        open_streak_required: int = 3,
        resolve_streak_required: int = 4,
        lexicon: Optional[SemanticLexicon] = None,
    ):
        self.high_threshold = float(high_threshold)
        self.low_threshold = float(low_threshold)
        self.open_streak_required = int(open_streak_required)
        self.resolve_streak_required = int(resolve_streak_required)
        self.lexicon = lexicon or get_lexicon("engineering")
        self._high_streaks: Dict[str, int] = {}
        self._low_streaks: Dict[str, int] = {}
        self.active_incidents: Dict[str, Dict[str, Any]] = {}
        self.history_incidents: List[Dict[str, Any]] = []
        self.suppressed_spikes: int = 0

    def auto_calibrate_thresholds(self, normal_risks: Sequence[float], min_high_floor: float = 0.48) -> None:
        """Robust MAD + upper-quantile calibration that avoids hair-trigger false alarms on quiet startups."""
        arr = np.asarray(normal_risks, dtype=float)
        arr = arr[np.isfinite(arr)]
        if len(arr) < 10:
            return
        med = float(np.median(arr))
        mad = max(float(np.median(np.abs(arr - med))) * 1.4826, 0.015)
        q98 = float(np.quantile(arr, 0.98))
        self.high_threshold = float(np.clip(max(q98 + 0.08, med + 4.5 * mad), min_high_floor, 0.82))
        self.low_threshold = float(np.clip(min(self.high_threshold - 0.12, med + 2.0 * mad), 0.25, self.high_threshold - 0.08))

    def process_tick(
        self,
        instance: str,
        network: HierarchicalNetworkV4,
        sub_results: List[Tuple[str, HyperStateResultV4]],
        macro_res: HyperStateResultV4,
    ) -> Dict[str, Any]:
        risk = float(macro_res.system_risk)
        event = "NORMAL"
        inc_out = self.active_incidents.get(instance)

        if risk >= self.high_threshold:
            self._low_streaks[instance] = 0
            streak = self._high_streaks.get(instance, 0) + 1
            self._high_streaks[instance] = streak
            if instance in self.active_incidents:
                inc = self.active_incidents[instance]
                inc["latest_risk"] = round(risk, 4)
                inc["peak_risk"] = round(max(inc["peak_risk"], risk), 4)
                event = "ONGOING"
            elif streak >= self.open_streak_required:
                ranked_subs = sorted(
                    [(name, float(sr.system_risk)) for name, sr in sub_results],
                    key=lambda x: x[1],
                    reverse=True,
                )
                inc = {
                    "instance": instance,
                    "status": "OPEN",
                    "peak_risk": round(risk, 4),
                    "latest_risk": round(risk, 4),
                    "root_subsystems": [{"subsystem": n, "risk": round(r, 4)} for n, r in ranked_subs[:2]],
                    "primary_regime": self.lexicon.regime_name(macro_res.top_primary[0][0]),
                }
                self.active_incidents[instance] = inc
                inc_out = inc
                event = "NEW_INCIDENT"
            else:
                event = "DEBOUNCING"
        else:
            prev_st = self._high_streaks.get(instance, 0)
            if 0 < prev_st < self.open_streak_required:
                self.suppressed_spikes += 1
                event = "SUPPRESSED_SPIKE"
            self._high_streaks[instance] = 0

            if instance in self.active_incidents:
                if risk <= self.low_threshold:
                    low_st = self._low_streaks.get(instance, 0) + 1
                    self._low_streaks[instance] = low_st
                    if low_st >= self.resolve_streak_required:
                        inc = self.active_incidents.pop(instance)
                        inc["status"] = "RESOLVED"
                        inc["latest_risk"] = round(risk, 4)
                        self.history_incidents.insert(0, inc)
                        inc_out = inc
                        event = "RESOLVED"
                        self._low_streaks[instance] = 0
                    else:
                        event = "RECOVERING"
                else:
                    self._low_streaks[instance] = 0
                    event = "ONGOING"

        return {
            "event": event,
            "risk": round(risk, 4),
            "high_streak": self._high_streaks.get(instance, 0),
            "suppressed_spikes": self.suppressed_spikes,
            "incident": inc_out,
        }
