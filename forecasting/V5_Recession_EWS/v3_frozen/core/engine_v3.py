"""Hierarchical 6-Bit Fuzzy Hypercube & Quad-State Dynamical Engine v3.0.

Includes:
- PolarityMode (Symmetric, OneSidedHigh, OneSidedLow)
- MultiScaleFilter6 & MultiScaleFilter36 (EMA smoothing, dx/dt, drift, rolling std)
- FuzzyHypercubeEngine (6-axis Kosko hypercube, core projection, phase forecast, auto-tuning)
- HierarchicalHypercubeNetwork (36-channel: 6 subsystems x 6 axes -> 1 macro hypercube)
- SupervisedLinearHead (45 fuzzy features + pure SGD readout + JSON persistence)
"""

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np

from .lexicon import HEX_BITS_STR, SemanticLexicon, get_lexicon


class QuadPhaseState(IntEnum):
    NegActive = 0
    NegStatic = 1
    PosStatic = 2
    PosActive = 3


class PolarityMode(str, Enum):
    Symmetric = "symmetric"
    OneSidedHigh = "high"
    OneSidedLow = "low"

    def extreme_pressure(self, mu: float) -> float:
        m = float(np.clip(mu, 0.0, 1.0))
        if self == PolarityMode.Symmetric:
            return float((2.0 * abs(m - 0.5)) ** 2.5)
        if self == PolarityMode.OneSidedHigh:
            return float(m ** 2.5)
        return float((1.0 - m) ** 2.5)

    def extreme_pressure_and_deriv(self, mu: float) -> Tuple[float, float]:
        m = float(np.clip(mu, 0.0, 1.0))
        if self == PolarityMode.Symmetric:
            abs_c = 2.0 * abs(m - 0.5)
            sign_c = 1.0 if m >= 0.5 else -1.0
            return float(abs_c ** 2.5), float(2.5 * (abs_c ** 1.5) * 2.0 * sign_c)
        if self == PolarityMode.OneSidedHigh:
            return float(m ** 2.5), float(2.5 * (m ** 1.5))
        return float((1.0 - m) ** 2.5), float(-2.5 * ((1.0 - m) ** 1.5))


class CouplingMode(str, Enum):
    StructuralPriorBlend = "structural_prior_blend"
    PureEmpirical = "pure_empirical"


@dataclass
class AxisBounds:
    name: str
    min_val: float
    max_val: float
    max_rate: float = 1.0
    steepness: float = 6.0
    weight_extreme: float = 0.88
    weight_rate: float = 0.35
    polarity: PolarityMode = PolarityMode.Symmetric
    active: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "min_val": float(self.min_val),
            "max_val": float(self.max_val),
            "max_rate": float(self.max_rate),
            "steepness": float(self.steepness),
            "weight_extreme": float(self.weight_extreme),
            "weight_rate": float(self.weight_rate),
            "polarity": self.polarity.value,
            "active": bool(self.active),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "AxisBounds":
        return cls(
            name=d["name"],
            min_val=float(d["min_val"]),
            max_val=float(d["max_val"]),
            max_rate=float(d["max_rate"]),
            steepness=float(d.get("steepness", 6.0)),
            weight_extreme=float(d.get("weight_extreme", 0.88)),
            weight_rate=float(d.get("weight_rate", 0.35)),
            polarity=PolarityMode(d.get("polarity", "symmetric")),
            active=bool(d.get("active", True)),
        )


class MultiScaleFilter6:
    """Tracks fast EMA, smoothed derivative dx/dt, slow drift, and rolling volatility."""

    def __init__(self, alpha_fast: float = 0.25, alpha_slow: float = 0.02):
        self.alpha_fast = float(np.clip(alpha_fast, 0.01, 1.0))
        self.alpha_slow = float(np.clip(alpha_slow, 0.001, 0.5))
        self.initialized = False
        self.ema_fast = np.zeros(6, dtype=float)
        self.ema_slow = np.zeros(6, dtype=float)
        self.ema_var = np.zeros(6, dtype=float)

    def step(self, raw_x: Sequence[float], dt_sec: float = 1.0) -> Dict[str, np.ndarray]:
        dt = float(dt_sec) if np.isfinite(dt_sec) and dt_sec > 1e-9 else 1.0
        raw_arr = np.asarray(raw_x, dtype=float)
        arr = np.zeros(6, dtype=float)
        n = min(len(raw_arr), 6)
        arr[:n] = raw_arr[:n]

        if not self.initialized:
            finite = np.isfinite(arr)
            self.ema_fast[finite] = arr[finite]
            self.ema_slow[finite] = arr[finite]
            if np.all(finite):
                self.initialized = True
            return {
                "x_fast": self.ema_fast.copy(),
                "dx_dt": np.zeros(6, dtype=float),
                "drift": np.zeros(6, dtype=float),
                "rolling_std": np.zeros(6, dtype=float),
            }

        dx_dt = np.zeros(6, dtype=float)
        for i in range(n):
            if np.isfinite(arr[i]):
                prev_f = self.ema_fast[i]
                next_f = self.alpha_fast * arr[i] + (1.0 - self.alpha_fast) * prev_f
                self.ema_fast[i] = next_f
                self.ema_slow[i] = self.alpha_slow * arr[i] + (1.0 - self.alpha_slow) * self.ema_slow[i]
                diff = arr[i] - next_f
                self.ema_var[i] = self.alpha_fast * (diff * diff) + (1.0 - self.alpha_fast) * self.ema_var[i]
                dx_dt[i] = (next_f - prev_f) / dt

        return {
            "x_fast": self.ema_fast.copy(),
            "dx_dt": dx_dt,
            "drift": self.ema_fast - self.ema_slow,
            "rolling_std": np.sqrt(np.maximum(self.ema_var, 0.0)),
        }


class MultiScaleFilter36:
    """Synchronized streaming filter for 1..6 subsystems (up to 36 channels)."""

    def __init__(self, alpha_fast: float = 0.25, alpha_slow: float = 0.02, n_subsystems: int = 6):
        self.n_subsystems = min(max(n_subsystems, 1), 6)
        self.filters = [MultiScaleFilter6(alpha_fast, alpha_slow) for _ in range(6)]

    def step(self, raw_inputs: Sequence[Sequence[float]], dt_sec: float = 1.0) -> Tuple[np.ndarray, np.ndarray]:
        x_fast = np.zeros((6, 6), dtype=float)
        dx_dt = np.zeros((6, 6), dtype=float)
        n_sub = min(len(raw_inputs), 6)
        for k in range(n_sub):
            out = self.filters[k].step(raw_inputs[k], dt_sec)
            x_fast[k] = out["x_fast"]
            dx_dt[k] = out["dx_dt"]
        return x_fast, dx_dt

    def step_flat(self, flat_x: Sequence[float], split_sizes: Sequence[int], dt_sec: float = 1.0) -> Tuple[List[np.ndarray], List[np.ndarray]]:
        arr = np.asarray(flat_x, dtype=float)
        xs, dxs = [], []
        offset = 0
        for k, sz in enumerate(split_sizes[:6]):
            chunk = arr[offset : offset + sz]
            offset += sz
            out = self.filters[k].step(chunk, dt_sec)
            xs.append(out["x_fast"][:sz])
            dxs.append(out["dx_dt"][:sz])
        return xs, dxs


@dataclass
class HyperStateResult:
    mu: np.ndarray
    delta: np.ndarray
    quad_states: List[QuadPhaseState]
    quad_weights: np.ndarray
    mu_core: np.ndarray
    mu_transition: np.ndarray
    top_primary: List[Tuple[int, float]]
    top_core: List[Tuple[int, float]]
    top_transition: List[Tuple[int, float]]
    polarity_balance: float
    internal_tension: float
    structural_harmony: float
    system_risk: float

    def to_feature_vector(self) -> np.ndarray:
        return np.concatenate([
            self.mu,
            self.delta,
            self.mu_core,
            self.quad_weights.reshape(-1),
            np.array([self.internal_tension, self.polarity_balance, self.system_risk], dtype=float),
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
        c_mask, c_w = self.top_core[0]
        t_mask, t_w = self.top_transition[0]
        return {
            "system_risk": round(float(self.system_risk), 4),
            "internal_tension": round(float(self.internal_tension), 4),
            "polarity_balance": round(float(self.polarity_balance), 4),
            "structural_harmony": round(float(self.structural_harmony), 4),
            "primary_regime": {
                "mask": int(p_mask),
                "bits": HEX_BITS_STR[p_mask],
                "name": lex.regime_name(p_mask),
                "symbol": lex.regime_symbol(p_mask),
                "confidence": round(float(p_w), 4),
            },
            "core_regime": {
                "mask": int(c_mask),
                "name": lex.regime_name(c_mask),
                "symbol": lex.regime_symbol(c_mask),
                "confidence": round(float(c_w), 4),
            },
            "forecast_regime": {
                "mask": int(t_mask),
                "name": lex.regime_name(t_mask),
                "symbol": lex.regime_symbol(t_mask),
                "confidence": round(float(t_w), 4),
            },
            "axes": [
                {
                    "index": i + 1,
                    "name": channel_names[i],
                    "mu": round(float(self.mu[i]), 4),
                    "delta": round(float(self.delta[i]), 4),
                    "quad_state": lex.quad_label(int(self.quad_states[i])),
                }
                for i in range(6)
                if mask[i]
            ],
        }


class SupervisedLinearHead:
    """Hybrid supervised logistic SGD head over 45 fuzzy features."""

    def __init__(self):
        self.weights = np.zeros(45, dtype=float)
        self.bias = 0.0
        self.feat_mean = np.zeros(45, dtype=float)
        self.feat_std = np.ones(45, dtype=float)
        self.trained = False

    def fit_sgd(
        self,
        features: np.ndarray,
        labels: np.ndarray,
        epochs: int = 40,
        learning_rate: float = 0.05,
        l2_reg: float = 1e-3,
    ) -> None:
        n = len(features)
        if n < 4 or len(labels) != n:
            return
        X = np.nan_to_num(np.asarray(features, dtype=float), nan=0.0)
        y = (np.asarray(labels, dtype=float) > 0).astype(float)

        self.feat_mean = X.mean(axis=0)
        self.feat_std = np.maximum(X.std(axis=0), 1e-6)
        Xn = (X - self.feat_mean) / self.feat_std

        self.weights = np.zeros(45, dtype=float)
        self.bias = 0.0
        rng = np.random.default_rng(42)
        batch_size = min(128, n)

        for _ in range(epochs):
            perm = rng.permutation(n)
            for start in range(0, n, batch_size):
                idx = perm[start : start + batch_size]
                xb, yb = Xn[idx], y[idx]
                z = np.clip(xb @ self.weights + self.bias, -30.0, 30.0)
                p = 1.0 / (1.0 + np.exp(-z))
                err = p - yb
                self.weights -= learning_rate * ((xb.T @ err) / len(xb) + l2_reg * self.weights)
                self.bias -= learning_rate * float(err.mean())
        self.trained = True

    def predict_proba(self, result: HyperStateResult) -> float:
        if not self.trained:
            return float(result.system_risk)
        f = np.nan_to_num(result.to_feature_vector(), nan=0.0)
        xn = (f - self.feat_mean) / self.feat_std
        z = float(np.clip(xn @ self.weights + self.bias, -30.0, 30.0))
        return float(1.0 / (1.0 + np.exp(-z)))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "trained": self.trained,
            "bias": float(self.bias),
            "weights": self.weights.tolist(),
            "feat_mean": self.feat_mean.tolist(),
            "feat_std": self.feat_std.tolist(),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "SupervisedLinearHead":
        obj = cls()
        obj.trained = bool(d.get("trained", False))
        obj.bias = float(d.get("bias", 0.0))
        obj.weights = np.asarray(d.get("weights", [0.0] * 45), dtype=float)
        obj.feat_mean = np.asarray(d.get("feat_mean", [0.0] * 45), dtype=float)
        obj.feat_std = np.asarray(d.get("feat_std", [1.0] * 45), dtype=float)
        return obj


class FuzzyHypercubeEngine:
    """Flexible 1..6-Axis Fuzzy Hypercube Inference Engine v3.0 (zero dilution for unused slots)."""

    def __init__(
        self,
        channels: Sequence[AxisBounds],
        coupling_mode: CouplingMode = CouplingMode.StructuralPriorBlend,
    ):
        assert 1 <= len(channels) <= 6, "Engine supports between 1 and 6 axes."
        padded = list(channels)
        while len(padded) < 6:
            padded.append(AxisBounds(name=f"_unused_{len(padded)}", min_val=0.0, max_val=1.0, active=False))
        self.channels: List[AxisBounds] = padded
        self.coupling_mode = coupling_mode
        self.coupling_matrix = (
            self.default_structural_coupling()
            if coupling_mode == CouplingMode.StructuralPriorBlend
            else np.eye(6, dtype=float)
        )
        # Zero out coupling for inactive slots
        for i in range(6):
            if not self.channels[i].active:
                self.coupling_matrix[i, :] = 0.0
                self.coupling_matrix[:, i] = 0.0
                self.coupling_matrix[i, i] = 1.0
        self.supervised_head = SupervisedLinearHead()

    def active_mask(self) -> np.ndarray:
        return np.array([c.active for c in self.channels], dtype=bool)

    def active_count(self) -> int:
        return int(sum(1 for c in self.channels if c.active))

    def _expand_input(self, vals: Sequence[float], default_val: float) -> np.ndarray:
        arr = np.asarray(vals, dtype=float)
        if len(arr) == 6:
            return arr
        out = np.full(6, default_val, dtype=float)
        active_indices = [i for i, c in enumerate(self.channels) if c.active]
        for src_i, dst_i in enumerate(active_indices):
            if src_i < len(arr):
                out[dst_i] = arr[src_i]
        return out

    @staticmethod
    def default_structural_coupling() -> np.ndarray:
        w = np.eye(6, dtype=float)
        for i in range(3):
            w[i, i + 3] = w[i + 3, i] = 0.12
        for a, b in [(0, 1), (1, 2), (3, 4), (4, 5)]:
            w[a, b] = w[b, a] = 0.08
        return w

    def auto_tune_from_history(
        self,
        history_x: np.ndarray,
        history_dx: Optional[np.ndarray] = None,
        learning_rate: float = 0.15,
        epochs: int = 40,
    ) -> None:
        X_in = np.asarray(history_x, dtype=float)
        if len(X_in) < 2:
            return
        dX_in = np.zeros_like(X_in) if history_dx is None else np.asarray(history_dx, dtype=float)

        # Expand N-column input (N == active_count) to 6 columns cleanly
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

        valid = np.all(np.isfinite(X), axis=1) & np.all(np.isfinite(dX), axis=1)
        X, dX = X[valid], dX[valid]
        m = len(X)
        if m < 2:
            return

        mean_x = X.mean(axis=0)
        std_x = np.maximum(X.std(axis=0), 1e-6)
        max_abs_dx = np.max(np.abs(dX), axis=0)

        if m >= 20:
            for i, ch in enumerate(self.channels):
                if not ch.active:
                    continue
                if ch.polarity == PolarityMode.Symmetric:
                    cur_span = max(ch.max_val - ch.min_val, 1e-6)
                    half_span = max(3.5 * std_x[i], cur_span * 0.45)
                    ch.min_val = 0.70 * ch.min_val + 0.30 * (mean_x[i] - half_span)
                    ch.max_val = 0.70 * ch.max_val + 0.30 * (mean_x[i] + half_span)
                emp_rate = max(max_abs_dx[i] * 2.8, ch.max_rate * 0.5)
                ch.max_rate = 0.70 * ch.max_rate + 0.30 * emp_rate

        prior = self.default_structural_coupling()
        with np.errstate(divide="ignore", invalid="ignore"):
            corr_mat = np.nan_to_num(np.abs(np.corrcoef(X, rowvar=False)), nan=0.0)
        for i in range(6):
            for j in range(6):
                if i == j:
                    self.coupling_matrix[i, j] = 1.0
                elif not (self.channels[i].active and self.channels[j].active):
                    self.coupling_matrix[i, j] = 0.0
                else:
                    corr = float(np.clip(corr_mat[i, j], 0.0, 1.0))
                    if self.coupling_mode == CouplingMode.StructuralPriorBlend:
                        self.coupling_matrix[i, j] = 0.50 * prior[i, j] + 0.50 * (0.20 * corr)
                    else:
                        self.coupling_matrix[i, j] = 0.25 * corr

        target_calm = 0.12
        s_init = np.array([c.steepness for c in self.channels], dtype=float)
        w_init = np.array([c.weight_extreme for c in self.channels], dtype=float)

        for _ in range(epochs):
            grad_s = np.zeros(6, dtype=float)
            grad_w = np.zeros(6, dtype=float)
            for i, ch in enumerate(self.channels):
                if not ch.active:
                    continue
                span = max(ch.max_val - ch.min_val, 1e-9)
                z_diff = (X[:, i] - ch.min_val) / span - 0.5
                s = ch.steepness
                mu_i = 1.0 / (1.0 + np.exp(-s * z_diff))
                dmu_ds = mu_i * (1.0 - mu_i) * z_diff
                ext_p = np.zeros(m, dtype=float)
                dext_dmu = np.zeros(m, dtype=float)
                for k in range(m):
                    ext_p[k], dext_dmu[k] = ch.polarity.extreme_pressure_and_deriv(mu_i[k])
                r_norm = np.clip(np.abs(dX[:, i]) / max(ch.max_rate, 1e-9), 0.0, 1.0)
                delta_i = 1.0 - (1.0 - ch.weight_extreme * ext_p) * (1.0 - ch.weight_rate * r_norm)
                err_d = delta_i - target_calm
                err_b = (mu_i - 0.5) if ch.polarity == PolarityMode.Symmetric else 0.0
                dloss_dmu = 2.0 * err_d * ch.weight_extreme * (1.0 - ch.weight_rate * r_norm) * dext_dmu + 0.5 * err_b
                grad_s[i] = float((dloss_dmu * dmu_ds).mean()) + 0.04 * (s - s_init[i])
                grad_w[i] = float((2.0 * err_d * ext_p * (1.0 - ch.weight_rate * r_norm)).mean()) + 0.04 * (ch.weight_extreme - w_init[i])

            for i, ch in enumerate(self.channels):
                if not ch.active:
                    continue
                ch.steepness = float(np.clip(ch.steepness - learning_rate * grad_s[i], 3.0, 12.0))
                ch.weight_extreme = float(np.clip(ch.weight_extreme - 0.2 * learning_rate * grad_w[i], 0.35, 0.90))

    def _couple_and_classify(
        self, mu: np.ndarray, raw_delta: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, List[QuadPhaseState]]:
        active = self.active_mask()
        mu_clean = np.where(active, mu, 0.5)
        raw_clean = np.where(active, raw_delta, 0.0)

        w = np.maximum(np.nan_to_num(self.coupling_matrix, nan=0.0), 0.0)
        w_sum = np.maximum(w.sum(axis=1), 1e-9)
        coupled = (w @ raw_clean) / w_sum
        delta = np.maximum(raw_clean, np.clip(0.80 * raw_clean + 0.20 * coupled, 0.0, 1.0))
        delta = np.where(active, delta, 0.0)

        yang = np.clip(mu_clean, 0.0, 1.0)
        yin = 1.0 - yang
        mov = delta
        stat = 1.0 - mov
        quad_weights = np.column_stack([yin * mov, yin * stat, yang * stat, yang * mov])
        quad_states = [QuadPhaseState(int(np.argmax(quad_weights[i]))) for i in range(6)]
        return mu_clean, delta, quad_weights, quad_states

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

    def _evaluate_metrics(
        self, mu: np.ndarray, delta: np.ndarray, mu_core: np.ndarray
    ) -> Tuple[float, float, float, float]:
        active = self.active_mask()
        n_act = max(int(active.sum()), 1)
        act_mu = mu[active]
        act_delta = delta[active]

        polarity_balance = float(np.clip(1.0 - abs(float((act_mu - 0.5).sum())) / (0.5 * n_act), 0.0, 1.0))

        inner_act = active[1:5]
        inner_delta = float(delta[1:5][inner_act].mean()) if np.any(inner_act) else float(act_delta.mean())
        src_map = [1, 2, 3, 2, 3, 4]
        core_vals = [
            self.channels[src_map[idx]].polarity.extreme_pressure(mu_core[idx])
            for idx in range(6)
            if active[src_map[idx]]
        ]
        if not core_vals:
            core_vals = [ch.polarity.extreme_pressure(mu[i]) for i, ch in enumerate(self.channels) if ch.active]
        core_ext = float(np.mean(core_vals)) if core_vals else 0.0
        internal_tension = float(np.clip(0.55 * inner_delta + 0.45 * core_ext, 0.0, 1.0))

        pair_harmonies = [
            1.0 - abs((mu[a] + mu[b]) - 1.0)
            for a, b in ((0, 3), (1, 4), (2, 5))
            if active[a] and active[b]
        ]
        structural_harmony = float(np.clip(np.mean(pair_harmonies), 0.0, 1.0)) if pair_harmonies else 1.0
        system_risk = float(np.clip(0.60 * float(act_delta.mean()) + 0.40 * float(act_delta.max()), 0.0, 1.0))
        return polarity_balance, internal_tension, structural_harmony, system_risk

    def _finalize_result(
        self, mu_in: np.ndarray, raw_delta_in: np.ndarray, rate_signed: np.ndarray, top_k: int
    ) -> HyperStateResult:
        mu, delta, quad_weights, quad_states = self._couple_and_classify(mu_in, raw_delta_in)
        mu_core = mu[[1, 2, 3, 2, 3, 4]]
        mu_transition = np.full(6, 0.5, dtype=float)
        for i, ch in enumerate(self.channels):
            if not ch.active:
                continue
            ext_p = ch.polarity.extreme_pressure(mu[i])
            mom = float(np.clip(mu[i] + 0.5 * delta[i] * rate_signed[i], 0.0, 1.0))
            rev = mu[i] * (1.0 - delta[i]) + (1.0 - mu[i]) * delta[i]
            mu_transition[i] = float(np.clip((1.0 - ext_p) * mom + ext_p * rev, 0.0, 1.0))

        bal, ten, har, risk = self._evaluate_metrics(mu, delta, mu_core)
        return HyperStateResult(
            mu=mu,
            delta=delta,
            quad_states=quad_states,
            quad_weights=quad_weights,
            mu_core=mu_core,
            mu_transition=mu_transition,
            top_primary=self._locate_on_hypercube(mu, top_k),
            top_core=self._locate_on_hypercube(mu_core, top_k),
            top_transition=self._locate_on_hypercube(mu_transition, top_k),
            polarity_balance=bal,
            internal_tension=ten,
            structural_harmony=har,
            system_risk=risk,
        )

    def infer_from_fuzzy(
        self,
        mu_in: Sequence[float],
        raw_delta_in: Sequence[float],
        rate_signed_in: Sequence[float],
        top_k: int = 3,
    ) -> HyperStateResult:
        mu = np.clip(np.nan_to_num(self._expand_input(mu_in, 0.5), nan=0.5), 0.0, 1.0)
        raw_delta = np.clip(np.nan_to_num(self._expand_input(raw_delta_in, 0.0), nan=0.0), 0.0, 1.0)
        rate_signed = np.clip(np.nan_to_num(self._expand_input(rate_signed_in, 0.0), nan=0.0), -1.0, 1.0)
        return self._finalize_result(mu, raw_delta, rate_signed, top_k)

    def infer(self, x: Sequence[float], dx_dt: Sequence[float], top_k: int = 3) -> HyperStateResult:
        x6 = self._expand_input(x, 0.0)
        dx6 = self._expand_input(dx_dt, 0.0)
        mu = np.full(6, 0.5, dtype=float)
        raw_delta = np.zeros(6, dtype=float)
        rate_signed = np.zeros(6, dtype=float)

        for i, ch in enumerate(self.channels):
            if not ch.active:
                continue
            mid = 0.5 * (ch.min_val + ch.max_val)
            xi = float(x6[i]) if np.isfinite(x6[i]) else mid
            dxi = float(dx6[i]) if np.isfinite(dx6[i]) else 0.0
            span = max(ch.max_val - ch.min_val, 1e-9)
            centered = ((xi - ch.min_val) / span - 0.5) * ch.steepness
            mu_i = float(np.clip(1.0 / (1.0 + np.exp(-np.clip(centered, -40.0, 40.0))), 0.0, 1.0))
            mu[i] = mu_i
            ext_p = ch.polarity.extreme_pressure(mu_i)
            r_s = float(np.clip(dxi / max(ch.max_rate, 1e-9), -1.0, 1.0))
            rate_signed[i] = r_s
            raw_delta[i] = float(np.clip(1.0 - (1.0 - ch.weight_extreme * ext_p) * (1.0 - ch.weight_rate * abs(r_s)), 0.0, 1.0))

        return self._finalize_result(mu, raw_delta, rate_signed, top_k)

    def predict_risk(self, res: HyperStateResult) -> float:
        return self.supervised_head.predict_proba(res) if self.supervised_head.trained else float(res.system_risk)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "channels": [c.to_dict() for c in self.channels],
            "coupling_mode": self.coupling_mode.value,
            "coupling_matrix": self.coupling_matrix.tolist(),
            "supervised_head": self.supervised_head.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "FuzzyHypercubeEngine":
        ch = [AxisBounds.from_dict(c) for c in d["channels"]]
        mode = CouplingMode(d.get("coupling_mode", CouplingMode.StructuralPriorBlend.value))
        obj = cls(ch, coupling_mode=mode)
        obj.coupling_matrix = np.asarray(d["coupling_matrix"], dtype=float)
        if "supervised_head" in d:
            obj.supervised_head = SupervisedLinearHead.from_dict(d["supervised_head"])
        return obj


class HierarchicalHypercubeNetwork:
    """Flexible Hierarchical Network: 1..6 Subsystems (1..6 axes each, up to 36 channels) -> 1 Macro Hypercube."""

    def __init__(
        self,
        subsystem_names: Sequence[str],
        subsystems: Sequence[FuzzyHypercubeEngine],
        split_sizes: Optional[Sequence[int]] = None,
    ):
        assert 1 <= len(subsystems) <= 6 and len(subsystem_names) == len(subsystems)
        self.n_active_subsystems = len(subsystems)
        self.subsystem_names = list(subsystem_names)
        self.subsystems = list(subsystems)
        self.split_sizes = list(split_sizes) if split_sizes is not None else [s.active_count() for s in self.subsystems]

        macro_axes = [AxisBounds(name, 0.0, 1.0, 1.0, active=True) for name in self.subsystem_names]
        while len(macro_axes) < 6:
            macro_axes.append(AxisBounds(f"_unused_sub_{len(macro_axes)}", 0.0, 1.0, 1.0, active=False))
        self.macro_engine = FuzzyHypercubeEngine(macro_axes, CouplingMode.StructuralPriorBlend)

    def auto_tune_all(self, history_list: Sequence[np.ndarray], history_dx_list: Optional[Sequence[np.ndarray]] = None) -> None:
        arr = np.asarray(history_list, dtype=float)
        if arr.ndim == 3 and arr.shape[1] == self.n_active_subsystems:
            d_arr = np.zeros_like(arr) if history_dx_list is None else np.asarray(history_dx_list, dtype=float)
            for k in range(self.n_active_subsystems):
                self.subsystems[k].auto_tune_from_history(arr[:, k, :], d_arr[:, k, :])
        else:
            for k in range(self.n_active_subsystems):
                dx_k = None if history_dx_list is None else history_dx_list[k]
                self.subsystems[k].auto_tune_from_history(history_list[k], dx_k)

    def infer_network(
        self,
        inputs: Sequence[Sequence[float]],
        rates: Sequence[Sequence[float]],
        top_k: int = 3,
    ) -> Tuple[List[Tuple[str, HyperStateResult]], HyperStateResult]:
        sub_results: List[Tuple[str, HyperStateResult]] = []
        macro_mu = np.full(6, 0.5, dtype=float)
        macro_delta = np.zeros(6, dtype=float)
        macro_rate = np.zeros(6, dtype=float)

        for k in range(self.n_active_subsystems):
            sub = self.subsystems[k]
            sub_res = sub.infer(inputs[k], rates[k], top_k=top_k)
            act = sub.active_mask()
            act_mu = sub_res.mu[act]
            mean_mu = float(act_mu.mean())
            inner_act = act[1:5]
            mean_core = float(sub_res.mu[1:5][inner_act].mean()) if np.any(inner_act) else mean_mu
            macro_mu[k] = float(np.clip(0.70 * mean_mu + 0.30 * mean_core, 0.0, 1.0))

            mean_dev = float((2.0 * np.abs(act_mu - 0.5)).mean())
            net_pol = float(abs((act_mu - 0.5).mean()) * 2.0)
            conflict = float(np.clip(mean_dev - net_pol, 0.0, 1.0))
            blended_k = 0.65 * sub_res.system_risk + 0.20 * sub_res.internal_tension + 0.15 * conflict
            macro_delta[k] = float(np.clip(max(sub_res.system_risk, blended_k), 0.0, 1.0))

            rates_k = sub._expand_input(rates[k], 0.0)[act]
            max_rates_k = np.array([max(c.max_rate, 1e-9) for c in sub.channels if c.active], dtype=float)
            macro_rate[k] = float(np.clip(np.mean(np.clip(np.nan_to_num(rates_k, nan=0.0) / max_rates_k, -1.0, 1.0)), -1.0, 1.0))
            sub_results.append((self.subsystem_names[k], sub_res))

        macro_res = self.macro_engine.infer_from_fuzzy(macro_mu, macro_delta, macro_rate, top_k=top_k)
        act_macro_delta = macro_res.delta[: self.n_active_subsystems]
        macro_res.system_risk = float(
            np.clip(0.25 * float(act_macro_delta.mean()) + 0.75 * float(act_macro_delta.max()), 0.0, 1.0)
        )
        return sub_results, macro_res

    def infer_flat(
        self,
        flat_x: Sequence[float],
        flat_dx: Optional[Sequence[float]] = None,
        top_k: int = 3,
    ) -> Tuple[List[Tuple[str, HyperStateResult]], HyperStateResult]:
        """Accepts a flat vector of 1..36 metrics matching `self.split_sizes`."""
        x_arr = np.asarray(flat_x, dtype=float)
        dx_arr = np.zeros_like(x_arr) if flat_dx is None else np.asarray(flat_dx, dtype=float)
        inputs, rates = [], []
        offset = 0
        for sz in self.split_sizes:
            inputs.append(x_arr[offset : offset + sz])
            rates.append(dx_arr[offset : offset + sz])
            offset += sz
        return self.infer_network(inputs, rates, top_k=top_k)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "subsystem_names": self.subsystem_names,
            "split_sizes": self.split_sizes,
            "subsystems": [s.to_dict() for s in self.subsystems],
            "macro_engine": self.macro_engine.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: Dict[str, Any]) -> "HierarchicalHypercubeNetwork":
        subs = [FuzzyHypercubeEngine.from_dict(s) for s in d["subsystems"]]
        obj = cls(d["subsystem_names"], subs, split_sizes=d.get("split_sizes"))
        obj.macro_engine = FuzzyHypercubeEngine.from_dict(d["macro_engine"])
        return obj


def build_flexible_network(
    axes: Sequence[AxisBounds],
    group_names: Optional[Sequence[str]] = None,
    coupling_mode: CouplingMode = CouplingMode.StructuralPriorBlend,
) -> HierarchicalHypercubeNetwork:
    """Packs any 1..36 AxisBounds evenly into 1..6 subsystems without zero-dilution."""
    n = len(axes)
    assert 1 <= n <= 36, f"Expected 1..36 metrics, got {n}."
    k_subs = (n + 5) // 6
    base_sz, rem = divmod(n, k_subs)
    split_sizes = [base_sz + (1 if i < rem else 0) for i in range(k_subs)]

    subsystems: List[FuzzyHypercubeEngine] = []
    names: List[str] = []
    offset = 0
    for idx, sz in enumerate(split_sizes):
        chunk = list(axes[offset : offset + sz])
        offset += sz
        subsystems.append(FuzzyHypercubeEngine(chunk, coupling_mode=coupling_mode))
        names.append(group_names[idx] if group_names and idx < len(group_names) else f"Subsystem {idx + 1}")

    return HierarchicalHypercubeNetwork(names, subsystems, split_sizes=split_sizes)
