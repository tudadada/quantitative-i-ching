"""Alert Debouncer (Hysteresis + M-of-N + Cooldown) & Feedback Loop for AIOps Copilot."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple
import uuid
import numpy as np

from .engine_v3 import HierarchicalHypercubeNetwork, HyperStateResult
from .lexicon import SemanticLexicon, get_lexicon


@dataclass
class IncidentRecord:
    incident_id: str
    instance: str
    opened_at: str
    status: str  # "OPEN", "RESOLVED"
    peak_risk: float
    latest_risk: float
    root_subsystems: List[Dict[str, Any]]
    active_axes: List[Dict[str, Any]]
    primary_regime: str
    forecast_regime: str
    summary_text: str
    feedback: Optional[str] = None  # "true_incident" | "false_alarm" | None
    resolved_at: Optional[str] = None
    feature_snapshot: List[float] = field(default_factory=list)

    def to_public_dict(self) -> Dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "instance": self.instance,
            "opened_at": self.opened_at,
            "resolved_at": self.resolved_at,
            "status": self.status,
            "peak_risk": round(self.peak_risk, 4),
            "latest_risk": round(self.latest_risk, 4),
            "root_subsystems": self.root_subsystems,
            "active_axes": self.active_axes,
            "primary_regime": self.primary_regime,
            "forecast_regime": self.forecast_regime,
            "summary_text": self.summary_text,
            "feedback": self.feedback,
        }


class IncidentManager:
    """Filters transient single-tick spikes and manages structured incidents + feedback."""

    def __init__(
        self,
        high_threshold: float = 0.52,
        low_threshold: float = 0.30,
        open_streak_required: int = 3,
        resolve_streak_required: int = 4,
        lexicon_mode: str = "engineering",
    ):
        self.high_threshold = high_threshold
        self.low_threshold = low_threshold
        self.open_streak_required = open_streak_required
        self.resolve_streak_required = resolve_streak_required
        self.lexicon: SemanticLexicon = get_lexicon(lexicon_mode)

        self._high_streaks: Dict[str, int] = {}
        self._low_streaks: Dict[str, int] = {}
        self.active_incidents: Dict[str, IncidentRecord] = {}
        self.history_incidents: List[IncidentRecord] = []
        self.suppressed_spikes: int = 0
        self.labeled_samples: List[Tuple[np.ndarray, int]] = []

    def set_lexicon(self, mode: str) -> None:
        self.lexicon = get_lexicon(mode)

    def auto_calibrate_thresholds(self, normal_risks: Sequence[float]) -> None:
        """Calibrates hysteresis thresholds automatically from normal baseline risk distribution."""
        arr = np.asarray(normal_risks, dtype=float)
        arr = arr[np.isfinite(arr)]
        if len(arr) < 10:
            return
        p95 = float(np.quantile(arr, 0.95))
        p50 = float(np.quantile(arr, 0.50))
        std = float(np.std(arr))
        self.high_threshold = float(np.clip(max(p95 + 0.04, p50 + 3.0 * std), 0.34, 0.78))
        self.low_threshold = float(np.clip(min(self.high_threshold - 0.08, p50 + 1.0 * std), 0.20, self.high_threshold - 0.05))

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def _extract_root_causes(
        self,
        network: HierarchicalHypercubeNetwork,
        sub_results: List[Tuple[str, HyperStateResult]],
        macro_res: HyperStateResult,
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], str]:
        ranked_subs = sorted(
            [
                (idx, name, sub_res, float(sub_res.system_risk))
                for idx, (name, sub_res) in enumerate(sub_results)
            ],
            key=lambda x: x[3],
            reverse=True,
        )
        root_subs = []
        active_axes = []
        for idx, name, sub_res, sr in ranked_subs[:2]:
            if sr < 0.35 and len(root_subs) >= 1:
                continue
            top_axes = sorted(
                [
                    (i, network.subsystems[idx].channels[i].name, float(sub_res.mu[i]), float(sub_res.delta[i]), sub_res.quad_states[i])
                    for i in range(6)
                    if network.subsystems[idx].channels[i].active
                ],
                key=lambda a: a[3],
                reverse=True,
            )[:2]
            root_subs.append({"subsystem": name, "risk": round(sr, 4), "tension": round(float(sub_res.internal_tension), 4)})
            for ax_idx, ax_name, mu_v, d_v, q_state in top_axes:
                if d_v >= 0.30 or sr >= 0.50:
                    active_axes.append({
                        "subsystem": name,
                        "axis": ax_name,
                        "mu": round(mu_v, 3),
                        "delta": round(d_v, 3),
                        "quad_state": self.lexicon.quad_label(int(q_state)),
                    })

        p_mask = macro_res.top_primary[0][0] if macro_res.top_primary else 0
        f_mask = macro_res.top_transition[0][0] if macro_res.top_transition else 0
        p_name = self.lexicon.regime_name(p_mask)
        f_name = self.lexicon.regime_name(f_mask)

        top_sub_str = ", ".join(f"{s['subsystem']} ({s['risk']*100:.0f}%)" for s in root_subs)
        top_ax_str = "; ".join(f"{a['axis']} [{a['quad_state']}, δ={a['delta']:.2f}]" for a in active_axes[:3])
        summary = (
            f"Rủi ro hệ thống {macro_res.system_risk*100:.1f}% (Căng thẳng nội tại {macro_res.internal_tension*100:.1f}%). "
            f"Cụm bất thường chính: {top_sub_str}. "
            f"Chỉ số kích hoạt mạnh: {top_ax_str or 'Đang phân tán đều'}. "
            f"Trạng thái hiện tại: {p_name} -> Dự báo chuyển pha: {f_name}."
        )
        return root_subs, active_axes, summary

    def process_tick(
        self,
        instance: str,
        network: HierarchicalHypercubeNetwork,
        sub_results: List[Tuple[str, HyperStateResult]],
        macro_res: HyperStateResult,
    ) -> Dict[str, Any]:
        """Processes one monitoring tick and returns event state ('NEW_INCIDENT', 'ONGOING', 'RESOLVED', 'NORMAL', 'SUPPRESSED_SPIKE')."""
        risk = network.macro_engine.predict_risk(macro_res)
        event = "NORMAL"
        incident_out: Optional[IncidentRecord] = self.active_incidents.get(instance)

        if risk >= self.high_threshold:
            self._low_streaks[instance] = 0
            streak = self._high_streaks.get(instance, 0) + 1
            self._high_streaks[instance] = streak

            if instance in self.active_incidents:
                inc = self.active_incidents[instance]
                inc.latest_risk = risk
                inc.peak_risk = max(inc.peak_risk, risk)
                root_subs, active_axes, summary = self._extract_root_causes(network, sub_results, macro_res)
                inc.root_subsystems = root_subs
                inc.active_axes = active_axes
                inc.summary_text = summary
                event = "ONGOING"
            elif streak >= self.open_streak_required:
                root_subs, active_axes, summary = self._extract_root_causes(network, sub_results, macro_res)
                p_mask = macro_res.top_primary[0][0] if macro_res.top_primary else 0
                f_mask = macro_res.top_transition[0][0] if macro_res.top_transition else 0
                inc = IncidentRecord(
                    incident_id=f"INC-{uuid.uuid4().hex[:8].upper()}",
                    instance=instance,
                    opened_at=self._now_iso(),
                    status="OPEN",
                    peak_risk=risk,
                    latest_risk=risk,
                    root_subsystems=root_subs,
                    active_axes=active_axes,
                    primary_regime=self.lexicon.regime_name(p_mask),
                    forecast_regime=self.lexicon.regime_name(f_mask),
                    summary_text=summary,
                    feature_snapshot=macro_res.to_feature_vector().tolist(),
                )
                self.active_incidents[instance] = inc
                incident_out = inc
                event = "NEW_INCIDENT"
            else:
                event = "DEBOUNCING"
        else:
            prev_streak = self._high_streaks.get(instance, 0)
            if 0 < prev_streak < self.open_streak_required:
                self.suppressed_spikes += 1
                event = "SUPPRESSED_SPIKE"
            self._high_streaks[instance] = 0

            if instance in self.active_incidents:
                if risk <= self.low_threshold:
                    low_st = self._low_streaks.get(instance, 0) + 1
                    self._low_streaks[instance] = low_st
                    if low_st >= self.resolve_streak_required:
                        inc = self.active_incidents.pop(instance)
                        inc.status = "RESOLVED"
                        inc.latest_risk = risk
                        inc.resolved_at = self._now_iso()
                        self.history_incidents.insert(0, inc)
                        incident_out = inc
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
            "incident": incident_out.to_public_dict() if incident_out else None,
        }

    def record_feedback(
        self,
        incident_id: str,
        is_true_incident: bool,
        network: Optional[HierarchicalHypercubeNetwork] = None,
    ) -> Dict[str, Any]:
        target: Optional[IncidentRecord] = None
        for inc in list(self.active_incidents.values()) + self.history_incidents:
            if inc.incident_id == incident_id:
                target = inc
                break
        if target is None:
            return {"ok": False, "error": f"Incident {incident_id} not found"}

        label = 1 if is_true_incident else 0
        target.feedback = "true_incident" if is_true_incident else "false_alarm"
        if target.feature_snapshot:
            self.labeled_samples.append((np.asarray(target.feature_snapshot, dtype=float), label))

        retrained = False
        if network is not None and len(self.labeled_samples) >= 4:
            feats = np.stack([x for x, _ in self.labeled_samples])
            labs = np.array([y for _, y in self.labeled_samples], dtype=int)
            if len(np.unique(labs)) == 2:
                network.macro_engine.supervised_head.fit_sgd(feats, labs, epochs=40, learning_rate=0.05)
                retrained = True

        return {
            "ok": True,
            "incident_id": incident_id,
            "feedback": target.feedback,
            "labeled_count": len(self.labeled_samples),
            "supervised_head_retrained": retrained,
        }
