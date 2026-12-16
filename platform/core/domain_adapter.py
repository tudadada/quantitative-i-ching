"""Domain-agnostic adapter layer for Fuzzy Hypercube v3.0 across arbitrary telemetry & regime domains."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np

from .engine_v3 import (
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    HierarchicalHypercubeNetwork,
    HyperStateResult,
    MultiScaleFilter36,
    PolarityMode,
)
from .engine_v4 import (
    AxisConfigV4,
    CalibrationMode,
    FuzzyHypercubeV4,
    HierarchicalNetworkV4,
    MultiScaleFilter36V4,
)
from .lexicon import HEX_BITS_STR, SemanticLexicon

NONCOLLINEAR_IDX_21: List[int] = list(range(0, 18)) + [42, 43, 44]


class DomainLexicon(SemanticLexicon):
    """Configurable human-readable lexicon tailored to any target domain."""

    def __init__(
        self,
        domain_title: str = "Universal",
        quad_labels: Optional[Sequence[str]] = None,
        cluster_prefix: str = "Cluster",
    ):
        self.domain_title = domain_title
        self._quad_labels = list(quad_labels) if quad_labels and len(quad_labels) == 4 else [
            "Low-Active (Rapid Drop)",
            "Low-Static (Low Nominal)",
            "High-Static (High Nominal)",
            "High-Active (Rapid Surge)",
        ]
        self.cluster_prefix = cluster_prefix

    def quad_label(self, state_idx: int) -> str:
        return self._quad_labels[int(state_idx) % 4]

    def regime_name(self, mask6: int) -> str:
        m = mask6 & 0b111_111
        if m == 0:
            return f"{self.domain_title} Nominal (00)"
        if m == 63:
            return f"{self.domain_title} All-Elevated (63)"
        active = [f"C{i+1}" for i in range(6) if (m >> i) & 1]
        return f"{self.domain_title} State {m:02d} ({'+'.join(active)})"

    def regime_symbol(self, mask6: int) -> str:
        return HEX_BITS_STR[mask6 & 0b111_111]


@dataclass
class AxisSpec:
    """Declarative specification for a single monitored metric/channel."""

    name: str
    column: str
    polarity: PolarityMode = PolarityMode.Symmetric
    min_val: Optional[float] = None
    max_val: Optional[float] = None
    max_rate: Optional[float] = None
    steepness: float = 6.0
    weight_extreme: float = 0.88
    weight_rate: float = 0.35
    center: Optional[float] = None
    calibration_mode: Optional[CalibrationMode] = None
    recency_tau: float = 6.0
    unit: str = ""
    description: str = ""


@dataclass
class ClusterSpec:
    """Declarative specification for a subsystem cluster (1..6 axes)."""

    name: str
    axes: List[AxisSpec]

    def __post_init__(self) -> None:
        assert 1 <= len(self.axes) <= 6, f"Cluster '{self.name}' must have 1..6 axes, got {len(self.axes)}."


@dataclass
class DomainProfile:
    """Complete declarative blueprint for applying V3.0 to any domain."""

    domain_id: str
    title: str
    clusters: List[ClusterSpec]
    alpha_fast: float = 0.30
    alpha_slow: float = 0.03
    coupling_mode: CouplingMode = CouplingMode.StructuralPriorBlend
    high_threshold: float = 0.52
    low_threshold: float = 0.30
    open_streak_required: int = 3
    resolve_streak_required: int = 4
    calibration_mode: CalibrationMode = CalibrationMode.FixedPhysical
    feature_mode: str = "dense"
    quad_labels: Optional[List[str]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        assert 1 <= len(self.clusters) <= 6, f"Domain '{self.domain_id}' must have 1..6 clusters."

    @property
    def split_sizes(self) -> List[int]:
        return [len(c.axes) for c in self.clusters]

    @property
    def all_columns(self) -> List[str]:
        return [ax.column for cl in self.clusters for ax in cl.axes]

    @property
    def total_axes(self) -> int:
        return sum(self.split_sizes)

    def create_lexicon(self) -> DomainLexicon:
        return DomainLexicon(domain_title=self.title, quad_labels=self.quad_labels)

    def create_filter(self) -> MultiScaleFilter36:
        return MultiScaleFilter36(
            alpha_fast=self.alpha_fast,
            alpha_slow=self.alpha_slow,
            n_subsystems=len(self.clusters),
        )


def _derive_bounds(spec: AxisSpec, col_x: np.ndarray, col_dx: np.ndarray) -> AxisBounds:
    """Builds AxisBounds using explicit limits if provided, or causal historical statistics."""
    finite_x = col_x[np.isfinite(col_x)]
    finite_dx = col_dx[np.isfinite(col_dx)]
    m = float(np.mean(finite_x)) if len(finite_x) > 0 else 0.0
    s = max(float(np.std(finite_x)), 1e-6) if len(finite_x) > 0 else 1.0

    if spec.min_val is not None and spec.max_val is not None:
        lo, hi = float(spec.min_val), float(spec.max_val)
    elif spec.polarity == PolarityMode.Symmetric:
        lo, hi = m - 3.0 * s, m + 3.0 * s
    elif spec.polarity == PolarityMode.OneSidedHigh:
        lo, hi = m - 0.8 * s, m + 3.0 * s
    else:
        lo, hi = m - 3.0 * s, m + 0.8 * s

    if spec.max_rate is not None:
        mr = max(float(spec.max_rate), 1e-6)
    elif len(finite_dx) >= 5:
        mr = max(float(np.quantile(np.abs(finite_dx), 0.98) * 2.0), 1e-6)
    else:
        mr = max(0.25 * (hi - lo), 1e-6)

    return AxisBounds(
        name=spec.name,
        min_val=lo,
        max_val=hi,
        max_rate=mr,
        steepness=spec.steepness,
        weight_extreme=spec.weight_extreme,
        weight_rate=spec.weight_rate,
        polarity=spec.polarity,
        active=True,
    )


def build_network_from_profile(
    profile: DomainProfile,
    history_x: Optional[np.ndarray] = None,
    history_dx: Optional[np.ndarray] = None,
    auto_tune: bool = True,
    tune_epochs: int = 5,
) -> HierarchicalHypercubeNetwork:
    """Constructs a HierarchicalHypercubeNetwork from a DomainProfile and optional history."""
    n_total = profile.total_axes
    if history_x is not None:
        X = np.asarray(history_x, dtype=float)
        assert X.ndim == 2 and X.shape[1] == n_total, f"Expected shape (*, {n_total}), got {X.shape}"
        if history_dx is not None:
            dX = np.asarray(history_dx, dtype=float)
        else:
            dX = np.zeros_like(X)
            if len(X) > 1:
                dX[1:] = X[1:] - X[:-1]
    else:
        X = np.empty((0, n_total), dtype=float)
        dX = np.empty((0, n_total), dtype=float)

    subsystems: List[FuzzyHypercubeEngine] = []
    sub_names: List[str] = []
    offset = 0
    for cluster in profile.clusters:
        sz = len(cluster.axes)
        Xc = X[:, offset : offset + sz] if len(X) > 0 else np.empty((0, sz), dtype=float)
        dXc = dX[:, offset : offset + sz] if len(dX) > 0 else np.empty((0, sz), dtype=float)

        ax_bounds = []
        for i, ax_spec in enumerate(cluster.axes):
            col_x = Xc[:, i] if len(Xc) > 0 else np.array([], dtype=float)
            col_dx = dXc[:, i] if len(dXc) > 0 else np.array([], dtype=float)
            ax_bounds.append(_derive_bounds(ax_spec, col_x, col_dx))

        eng = FuzzyHypercubeEngine(ax_bounds, coupling_mode=profile.coupling_mode)
        if auto_tune and len(Xc) >= 20:
            eng.auto_tune_from_history(Xc, dXc, epochs=tune_epochs)
        subsystems.append(eng)
        sub_names.append(cluster.name)
        offset += sz

    return HierarchicalHypercubeNetwork(sub_names, subsystems, split_sizes=profile.split_sizes)


def extract_noncollinear_features(
    sub_results: Sequence[Tuple[str, HyperStateResult]],
    macro_res: HyperStateResult,
) -> np.ndarray:
    """Extracts compact 21-dim non-collinear fuzzy features per subsystem + macro layer."""
    chunks = [sub_res.to_feature_vector()[NONCOLLINEAR_IDX_21] for _, sub_res in sub_results]
    chunks.append(macro_res.to_feature_vector()[NONCOLLINEAR_IDX_21])
    return np.concatenate(chunks)


def build_v4_network_from_profile(
    profile: DomainProfile,
    history_x: Optional[np.ndarray] = None,
    history_dx: Optional[np.ndarray] = None,
    force_recenter: bool = False,
) -> HierarchicalNetworkV4:
    """Constructs a HierarchicalNetworkV4 respecting CalibrationMode and explicit centers."""
    n_total = profile.total_axes
    if history_x is not None:
        X = np.asarray(history_x, dtype=float)
        assert X.ndim == 2 and X.shape[1] == n_total, f"Expected shape (*, {n_total}), got {X.shape}"
        if history_dx is not None:
            dX = np.asarray(history_dx, dtype=float)
        else:
            dX = np.zeros_like(X)
            if len(X) > 1:
                dX[1:] = X[1:] - X[:-1]
    else:
        X = np.empty((0, n_total), dtype=float)
        dX = np.empty((0, n_total), dtype=float)

    subsystems: List[FuzzyHypercubeV4] = []
    sub_names: List[str] = []
    offset = 0
    for cluster in profile.clusters:
        sz = len(cluster.axes)
        Xc = X[:, offset : offset + sz] if len(X) > 0 else np.empty((0, sz), dtype=float)
        dXc = dX[:, offset : offset + sz] if len(dX) > 0 else np.empty((0, sz), dtype=float)

        ax_cfgs: List[AxisConfigV4] = []
        for i, ax_spec in enumerate(cluster.axes):
            cal_mode = ax_spec.calibration_mode or profile.calibration_mode
            if ax_spec.min_val is not None and ax_spec.max_val is not None:
                cfg = AxisConfigV4.from_bounds(
                    name=ax_spec.name,
                    min_val=ax_spec.min_val,
                    max_val=ax_spec.max_val,
                    max_rate=ax_spec.max_rate or 0.25 * (ax_spec.max_val - ax_spec.min_val),
                    polarity=ax_spec.polarity,
                    center=ax_spec.center,
                    steepness=min(ax_spec.steepness, 4.0),
                    calibration_mode=cal_mode,
                )
            else:
                col_x = Xc[:, i] if len(Xc) > 0 else np.array([], dtype=float)
                col_dx = dXc[:, i] if len(dXc) > 0 else np.array([], dtype=float)
                b = _derive_bounds(ax_spec, col_x, col_dx)
                cfg = AxisConfigV4.from_bounds(
                    name=ax_spec.name,
                    min_val=b.min_val,
                    max_val=b.max_val,
                    max_rate=b.max_rate,
                    polarity=ax_spec.polarity,
                    center=ax_spec.center,
                    steepness=3.0,
                    calibration_mode=CalibrationMode.AdaptiveBaseline if ax_spec.min_val is None else cal_mode,
                )
            cfg.recency_tau = ax_spec.recency_tau
            ax_cfgs.append(cfg)

        eng = FuzzyHypercubeV4(ax_cfgs, coupling_mode=profile.coupling_mode)
        if len(Xc) >= 10:
            eng.calibrate_from_history(Xc, dXc, force_recenter=force_recenter)
        subsystems.append(eng)
        sub_names.append(cluster.name)
        offset += sz

    return HierarchicalNetworkV4(sub_names, subsystems, split_sizes=profile.split_sizes)
