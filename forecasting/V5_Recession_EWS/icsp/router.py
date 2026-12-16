"""Deterministic O(1) Tier-1 router, stateful operational safeguards, and cross-domain board for ICSP v0.6/v0.7."""
import time
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Iterable, List, Optional, Set, Tuple

from .encoder_v0_6 import _resolve_action_band
from .encoder_v0_6 import strip_body as strip_body_v06
from .encoder_v0_7 import VERSION as V07
from .encoder_v0_7 import expand_message
from .encoder_v0_7 import strip_body as strip_body_v07
from .validator import ReplayGuard, validate_message


@dataclass(frozen=True)
class RouterConfig:
    min_obs_ratio: float = 0.5
    borderline_margin: float = 0.05
    conflict_danger_frac: float = 0.5
    high_flips_threshold: int = 4
    p_pass_max: float = 0.15
    require_calibrated_for_fast_path: bool = True
    inspect_on_moving: bool = True
    # Stateful safeguard thresholds
    stuck_ticks_threshold: int = 6
    inspect_cooldown_ticks: int = 3
    t2_failure_threshold: int = 3
    t2_cooldown_s: int = 60
    max_rejects_in_window: int = 10


def _near_action_boundary(reg: dict, p_event: Optional[float], tol: float) -> bool:
    if p_event is None:
        return False
    p = float(p_event)
    bounds = set()
    for band in reg.get("actions", []):
        if "p_min" in band:
            bounds.add(float(band["p_min"]))
        if "p_max" in band:
            bounds.add(float(band["p_max"]))
    return any(abs(p - b) <= tol for b in bounds)


def route_message(
    msg: dict,
    reg: dict,
    config: Optional[RouterConfig] = None,
    validate: bool = True,
    strict_hash: bool = True,
    accepted_hashes: Optional[Iterable[str]] = None,
    secret_key: Optional[bytes] = None,
    require_auth: bool = False,
    replay_guard: Optional[ReplayGuard] = None,
    now_ts: Optional[int] = None,
) -> dict:
    """Route an ICSP v0.6/v0.7 message deterministically into one of 5 paths:
    REJECT_INVALID | ESCALATE_MISSING | LLM_DEEP_INSPECT | PASS | AUTO_ACTION.
    """
    cfg = config or RouterConfig()
    if validate:
        errors = validate_message(
            msg,
            reg,
            strict_hash=strict_hash,
            accepted_hashes=accepted_hashes,
            secret_key=secret_key,
            require_auth=require_auth,
            replay_guard=replay_guard,
            now_ts=now_ts,
        )
        if errors:
            return {
                "route": "REJECT_INVALID",
                "action_band": None,
                "pull_body": False,
                "reasons": errors,
                "metrics": {},
            }

    work_msg = expand_message(msg, reg) if (msg.get("icsp") == V07 and msg.get("aliased")) else msg
    dec = work_msg["decision"]
    nets = work_msg["nets"]
    k_total = sum(n["k"] for n in nets)
    n_obs = int(dec["n_obs"])
    n_danger = int(dec["n_danger"])
    obs_ratio = (n_obs / k_total) if k_total else 0.0
    danger_frac = (n_danger / n_obs) if n_obs else 0.0
    moving_count = sum(len(n.get("moving", [])) for n in nets)
    max_flips = max((n.get("flips12", 0) for n in nets), default=0)
    p_event = dec.get("p_event")
    action_band = dec.get("action_band")
    if action_band is None and p_event is not None:
        action_band = _resolve_action_band(reg, p_event)

    metrics = {
        "obs_ratio": round(obs_ratio, 4),
        "danger_frac": round(danger_frac, 4),
        "moving_count": moving_count,
        "max_flips12": max_flips,
        "p_event": p_event,
    }

    if n_obs == 0 or obs_ratio < cfg.min_obs_ratio:
        return {
            "route": "ESCALATE_MISSING",
            "action_band": action_band,
            "pull_body": False,
            "reasons": [f"low_observation_ratio:{obs_ratio:.2f}"],
            "metrics": metrics,
        }

    reasons: List[str] = []
    p_cal = dec.get("p_calibrated")
    if cfg.require_calibrated_for_fast_path and p_cal is not True:
        reasons.append("uncalibrated_or_unknown_model")
    if cfg.inspect_on_moving and moving_count > 0:
        reasons.append(f"moving_axes:{moving_count}")
    if _near_action_boundary(reg, p_event, cfg.borderline_margin):
        reasons.append("borderline_probability")
    if action_band == 0 and danger_frac >= cfg.conflict_danger_frac:
        reasons.append("conflict_low_model_high_danger")
    elif action_band == 2 and n_danger == 0:
        reasons.append("conflict_high_model_zero_danger")
    if max_flips >= cfg.high_flips_threshold:
        reasons.append(f"high_flickering:{max_flips}")

    if reasons:
        return {
            "route": "LLM_DEEP_INSPECT",
            "action_band": action_band,
            "pull_body": True,
            "reasons": reasons,
            "metrics": metrics,
        }

    if n_danger == 0 and action_band in (0, None) and (p_event is None or float(p_event) < cfg.p_pass_max):
        return {
            "route": "PASS",
            "action_band": 0 if action_band is None else action_band,
            "pull_body": False,
            "reasons": ["all_safe_no_moving"],
            "metrics": metrics,
        }

    return {
        "route": "AUTO_ACTION",
        "action_band": action_band,
        "pull_body": False,
        "reasons": ["calibrated_clear_signal"],
        "metrics": metrics,
    }


class CircuitBreaker:
    """Protects Tier-2 LLM pipeline against quota exhaustion (429) or downstream outages."""

    def __init__(self, failure_threshold: int = 3, cooldown_s: int = 60) -> None:
        self.failure_threshold = int(failure_threshold)
        self.cooldown_s = int(cooldown_s)
        self.failures = 0
        self.opened_at: Optional[int] = None

    def record_failure(self, now_ts: Optional[int] = None) -> None:
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.opened_at = int(time.time()) if now_ts is None else int(now_ts)

    def record_success(self) -> None:
        self.failures = 0
        self.opened_at = None

    def is_open(self, now_ts: Optional[int] = None) -> bool:
        if self.opened_at is None:
            return False
        now = int(time.time()) if now_ts is None else int(now_ts)
        if now - self.opened_at >= self.cooldown_s:
            # Half-open retry allowed after cooldown
            self.opened_at = None
            self.failures = 0
            return False
        return True


class StatefulRouter:
    """Operational wrapper over route_message adding replay protection, stuck-sensor detection,
    anti-flapping hysteresis, idempotency deduplication, rate limiting, and Tier-2 circuit breaking.
    """

    def __init__(
        self,
        config: Optional[RouterConfig] = None,
        secret_key: Optional[bytes] = None,
        require_auth: bool = False,
        accepted_hashes: Optional[Iterable[str]] = None,
    ) -> None:
        self.cfg = config or RouterConfig()
        self.secret_key = secret_key
        self.require_auth = require_auth
        self.accepted_hashes = set(accepted_hashes or [])
        self.replay_guard = ReplayGuard()
        self.breaker = CircuitBreaker(self.cfg.t2_failure_threshold, self.cfg.t2_cooldown_s)
        self._last_vals: Dict[Tuple[str, str], Dict[str, Tuple[float, int]]] = {}
        self._cooldowns: Dict[Tuple[str, str], Tuple[int, int]] = {}  # (remaining_ticks, last_band)
        self._seen_idem: Set[str] = set()
        self._reject_ticks: Dict[str, Deque[int]] = {}

    def _update_stuck_axes(self, sender: str, reg_id: str, work_msg: dict) -> List[str]:
        key = (sender, reg_id)
        tracker = self._last_vals.setdefault(key, {})
        stuck: List[str] = []
        seen_now = set()
        for n in work_msg.get("nets", []):
            for aid, row in n.get("body", {}).items():
                if row is None:
                    continue
                val = float(row[0])
                seen_now.add(aid)
                prev = tracker.get(aid)
                if prev is not None and prev[0] == val:
                    cnt = prev[1] + 1
                else:
                    cnt = 1
                tracker[aid] = (val, cnt)
                if cnt >= self.cfg.stuck_ticks_threshold:
                    stuck.append(aid)
        for aid in list(tracker):
            if aid not in seen_now:
                del tracker[aid]
        return stuck

    def route(self, msg: dict, reg: dict, now_ts: Optional[int] = None) -> dict:
        sender = str(msg.get("sender", "agent_a"))
        reg_id = reg["registry"]
        now = int(time.time()) if now_ts is None else int(now_ts)

        # Rate-limit flooded invalid packets per sender
        rej_q = self._reject_ticks.setdefault(sender, deque(maxlen=self.cfg.max_rejects_in_window))
        if len(rej_q) == self.cfg.max_rejects_in_window and (now - rej_q[0]) <= 60:
            return {
                "route": "REJECT_INVALID",
                "action_band": None,
                "pull_body": False,
                "reasons": ["sender_rate_limited"],
                "metrics": {},
            }

        rr = route_message(
            msg,
            reg,
            config=self.cfg,
            validate=True,
            strict_hash=True,
            accepted_hashes=self.accepted_hashes,
            secret_key=self.secret_key,
            require_auth=self.require_auth,
            replay_guard=self.replay_guard,
            now_ts=now,
        )
        if rr["route"] == "REJECT_INVALID":
            rej_q.append(now)
            return rr

        work_msg = expand_message(msg, reg) if (msg.get("icsp") == V07 and msg.get("aliased")) else msg

        # Idempotency check on AUTO_ACTION retries
        idem = msg.get("idem")
        if rr["route"] == "AUTO_ACTION" and idem:
            if idem in self._seen_idem:
                rr["duplicate_action"] = True
                rr["reasons"].append("idempotent_duplicate_suppressed")
            else:
                self._seen_idem.add(idem)

        # Stuck-at-value sensor check (only meaningful when body values are observed)
        stuck_axes = self._update_stuck_axes(sender, reg_id, work_msg)
        if stuck_axes and rr["route"] in ("PASS", "AUTO_ACTION"):
            rr["route"] = "LLM_DEEP_INSPECT"
            rr["pull_body"] = True
            rr["reasons"].append(f"sensor_stuck:{','.join(stuck_axes)}")

        # Anti-flapping hysteresis: avoid oscillating back to PASS immediately after inspection
        key = (sender, reg_id)
        band = 0 if rr.get("action_band") is None else int(rr["action_band"])
        if rr["route"] == "LLM_DEEP_INSPECT":
            self._cooldowns[key] = (self.cfg.inspect_cooldown_ticks, band)
        elif rr["route"] == "PASS" and key in self._cooldowns:
            rem, prev_band = self._cooldowns[key]
            if rem > 0 and band >= prev_band:
                self._cooldowns[key] = (rem - 1, prev_band)
                rr["route"] = "LLM_DEEP_INSPECT"
                rr["pull_body"] = True
                rr["reasons"].append(f"hysteresis_hold:{rem}")
            else:
                del self._cooldowns[key]

        # Tier-2 Circuit Breaker fallback when LLM quota/endpoint is down
        if rr["route"] == "LLM_DEEP_INSPECT" and self.breaker.is_open(now):
            rr["route"] = "DEGRADED_FALLBACK"
            rr["pull_body"] = False
            rr["reasons"].append("tier2_circuit_open")

        return rr


def build_handoff(
    msg: dict,
    route_result: dict,
    from_agent: str = "agent_a",
    to_agent: Optional[str] = None,
) -> dict:
    """Build a 2-phase handoff envelope: carry body details only when pull_body=True."""
    strip_fn = strip_body_v07 if msg.get("icsp") == V07 else strip_body_v06
    payload = msg if route_result.get("pull_body") else strip_fn(msg)
    return {
        "handoff": {
            "from": from_agent,
            "to": to_agent or ("llm_specialist" if route_result.get("pull_body") else route_result["route"].lower()),
            "route": route_result["route"],
            "action_band": route_result.get("action_band"),
            "pull_body": bool(route_result.get("pull_body")),
            "reasons": route_result.get("reasons", []),
        },
        "payload": payload,
    }


def cross_domain_board(items: List[Tuple[dict, dict]]) -> List[dict]:
    """Aggregate and prioritize cross-domain (msg, route_result) pairs."""
    route_priority = {
        "REJECT_INVALID": 5,
        "DEGRADED_FALLBACK": 4,
        "ESCALATE_MISSING": 3,
        "LLM_DEEP_INSPECT": 2,
        "AUTO_ACTION": 1,
        "PASS": 0,
    }
    rows = []
    for msg, rr in items:
        dec = msg.get("decision", {})
        m = rr.get("metrics", {})
        band = rr.get("action_band")
        rows.append(
            {
                "registry": msg.get("registry"),
                "as_of": msg.get("as_of"),
                "route": rr["route"],
                "action_band": -1 if band is None else int(band),
                "p_event": dec.get("p_event"),
                "n_danger": dec.get("n_danger", 0),
                "n_obs": dec.get("n_obs", 0),
                "n_missing": dec.get("n_missing", 0),
                "worst_net": dec.get("worst_net"),
                "reasons": rr.get("reasons", []),
                "_sort_key": (
                    route_priority.get(rr["route"], 0),
                    -1 if band is None else int(band),
                    m.get("danger_frac", 0.0),
                    dec.get("n_missing", 0),
                ),
            }
        )
    rows.sort(key=lambda r: r["_sort_key"], reverse=True)
    for r in rows:
        del r["_sort_key"]
    return rows
