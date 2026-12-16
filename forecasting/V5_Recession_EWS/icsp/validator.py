"""Contract validator, anti-replay guard, and HMAC verification for ICSP v0.6 and v0.7."""
import time
from typing import Dict, Iterable, List, Optional, Tuple

import numpy as np

from .canonical import verify_hmac
from .encoder_v0_6 import VERSION as V06
from .encoder_v0_6 import _trigram_value, margin
from .encoder_v0_6 import registry_digest as digest_v06
from .encoder_v0_7 import VERSION as V07
from .encoder_v0_7 import build_aliases, expand_message
from .encoder_v0_7 import registry_digest as digest_v07

VALID_DIRECTIONS = {"high", "low", "abs"}
VALID_CODE_CHARS = {"0", "1", "?"}
SUPPORTED_VERSIONS = {V06, V07}


def _has_unsafe_text(val: object, max_len: int = 128) -> bool:
    if not isinstance(val, str) or len(val) > max_len:
        return True
    if "```" in val:
        return True
    return any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in val)


class ReplayGuard:
    """Tracks monotonic sequence numbers per (sender, registry) and validates message TTL."""

    def __init__(self, max_clock_skew_s: int = 30, default_ttl_s: int = 300) -> None:
        self.max_clock_skew_s = int(max_clock_skew_s)
        self.default_ttl_s = int(default_ttl_s)
        self.last_seq: Dict[Tuple[str, str], int] = {}

    def check(
        self,
        sender: str,
        registry: str,
        seq: object,
        ts: object,
        ttl_s: Optional[object] = None,
        now_ts: Optional[int] = None,
    ) -> Optional[str]:
        if not isinstance(seq, int) or isinstance(seq, bool) or seq <= 0:
            return f"Invalid monotonic seq={seq!r}"
        if not isinstance(ts, (int, float)) or isinstance(ts, bool) or not np.isfinite(float(ts)):
            return f"Invalid timestamp ts={ts!r}"
        now = int(time.time()) if now_ts is None else int(now_ts)
        ttl = self.default_ttl_s if ttl_s is None else int(ttl_s)
        if ttl <= 0:
            return f"Invalid ttl={ttl!r}"
        ts_val = int(ts)
        if now - ts_val > ttl:
            return f"Expired message: age {now - ts_val}s > ttl {ttl}s"
        if ts_val - now > self.max_clock_skew_s:
            return f"Future timestamp exceeds clock skew: {ts_val - now}s > {self.max_clock_skew_s}s"
        prev = self.last_seq.get((sender, registry), 0)
        if seq <= prev:
            return f"Replay or out-of-order seq={seq} <= last_seq={prev} for {sender!r}"
        return None

    def commit(self, sender: str, registry: str, seq: int) -> None:
        """Advance last_seq ONLY after full contract & signature validation succeeds."""
        prev = self.last_seq.get((sender, registry), 0)
        if seq > prev:
            self.last_seq[(sender, registry)] = seq


def validate_registry(reg: dict) -> List[str]:
    """Validate structural integrity and mathematical parameters of an ICSP registry."""
    errors: List[str] = []
    if not isinstance(reg, dict) or not reg.get("registry"):
        return ["Missing 'registry' identifier"]
    nets = reg.get("nets")
    if not isinstance(nets, list) or not nets:
        return ["Registry must contain at least one subsystem net in 'nets'"]

    seen_nets = set()
    seen_axes = set()
    for n in nets:
        nid = n.get("id")
        if not nid or nid in seen_nets:
            errors.append(f"Empty or duplicate net id: {nid!r}")
        seen_nets.add(nid)
        axes = n.get("axes", [])
        if not (1 <= len(axes) <= 6):
            errors.append(f"Net {nid!r} has {len(axes)} axes (must be 1..6)")
        for ax in axes:
            aid = ax.get("id")
            if not aid or aid in seen_axes:
                errors.append(f"Empty or duplicate axis id: {aid!r}")
            seen_axes.add(aid)
            if ax.get("direction") not in VALID_DIRECTIONS:
                errors.append(f"Axis {aid!r}: invalid direction ({ax.get('direction')!r})")
            for pos_field in ("scale_low", "scale_high", "steepness"):
                val = ax.get(pos_field)
                if val is None or not np.isfinite(float(val)) or float(val) <= 0:
                    errors.append(f"Axis {aid!r}: {pos_field} must be > 0")
            c = ax.get("center")
            if c is None or not np.isfinite(float(c)):
                errors.append(f"Axis {aid!r}: invalid center value")

    actions = reg.get("actions", [])
    if actions:
        if not isinstance(actions, list):
            errors.append("'actions' must be a list")
        else:
            prev_hi = float("-inf")
            for idx, band in enumerate(actions):
                if "level" not in band:
                    errors.append(f"actions[{idx}] missing 'level'")
                lo = band.get("p_min", float("-inf"))
                hi = band.get("p_max", float("inf"))
                if lo >= hi:
                    errors.append(f"actions[{idx}] has empty interval [{lo}, {hi})")
                if lo < prev_hi:
                    errors.append(f"actions[{idx}] overlaps or is non-monotonic ({lo} < {prev_hi})")
                prev_hi = hi
    return errors


def validate_message(
    msg: dict,
    reg: dict,
    strict_hash: bool = True,
    accepted_hashes: Optional[Iterable[str]] = None,
    secret_key: Optional[bytes] = None,
    require_auth: bool = False,
    replay_guard: Optional[ReplayGuard] = None,
    now_ts: Optional[int] = None,
) -> List[str]:
    """Verify an ICSP v0.6/v0.7 message matches its registry and satisfies invariants & security checks."""
    errors = validate_registry(reg)
    if errors:
        return [f"Registry error: {e}" for e in errors]

    ver = msg.get("icsp")
    if ver not in SUPPORTED_VERSIONS:
        errors.append(f"Unsupported ICSP version: {ver!r}")
        return errors

    if msg.get("registry") != reg["registry"]:
        errors.append(f"Registry mismatch: {msg.get('registry')!r} != {reg['registry']!r}")

    # Prompt-injection & control-character guard on string metadata exposed to Tier-2 LLM
    for fld in ("as_of", "sender"):
        if fld in msg and _has_unsafe_text(msg[fld]):
            errors.append(f"Unsafe or malformed metadata field {fld!r}")
    p_src = msg.get("decision", {}).get("p_source")
    if p_src is not None and _has_unsafe_text(p_src):
        errors.append("Unsafe or malformed decision.p_source")

    expected_hash = digest_v07(reg) if ver == V07 else digest_v06(reg)
    valid_hashes = {expected_hash}
    if accepted_hashes:
        valid_hashes.update(accepted_hashes)
    msg_hash = msg.get("reg_hash")
    if strict_hash and msg_hash not in valid_hashes:
        errors.append(f"reg_hash mismatch: {msg_hash!r} != {expected_hash!r}")
    elif not strict_hash and msg_hash is not None and msg_hash not in valid_hashes:
        errors.append(f"reg_hash mismatch: {msg_hash!r} != {expected_hash!r}")

    # Authentication check (must run before committing ReplayGuard state)
    if secret_key is not None or require_auth:
        sig = msg.get("sig")
        if secret_key is None:
            errors.append("Authentication required but no secret_key configured")
        elif not sig:
            errors.append("Missing HMAC signature 'sig'")
        else:
            unsigned = {k: v for k, v in msg.items() if k != "sig"}
            if not verify_hmac(unsigned, sig, secret_key):
                errors.append("HMAC signature verification failed")

    # Anti-replay / TTL check
    if replay_guard is not None:
        sender = msg.get("sender", "agent_a")
        r_err = replay_guard.check(
            sender=sender,
            registry=reg["registry"],
            seq=msg.get("seq"),
            ts=msg.get("ts"),
            ttl_s=msg.get("ttl"),
            now_ts=now_ts,
        )
        if r_err:
            errors.append(r_err)

    # Validate net-scoped alias keys in v0.7 compact messages before expanding
    msg_check = msg
    if ver == V07 and msg.get("aliased"):
        alias_mode = msg.get("alias_mode", "numeric")
        try:
            _, _, net_aliases = build_aliases(reg, mode=alias_mode)
        except ValueError as exc:
            errors.append(str(exc))
            return errors
        for n in msg.get("nets", []):
            nid = n.get("id")
            if nid in net_aliases and "body" in n:
                allowed = set(net_aliases[nid])
                bad_keys = [k for k in n["body"] if k not in allowed]
                if bad_keys:
                    errors.append(f"Net {nid}: invalid alias keys in body {bad_keys!r}")
        msg_check = expand_message(msg, reg)

    msg_nets = msg_check.get("nets")
    if not isinstance(msg_nets, list) or len(msg_nets) != len(reg["nets"]):
        errors.append("Net count in message does not match registry")
        return errors

    nd_calc: Dict[str, int] = {}
    obs_calc: Dict[str, int] = {}
    k_total = 0

    for net_msg, net_reg in zip(msg_nets, reg["nets"]):
        nid = net_reg["id"]
        if net_msg.get("id") != nid:
            errors.append(f"Net order or id mismatch: {net_msg.get('id')!r} != {nid!r}")
            continue
        axes_reg = net_reg["axes"]
        ax_by_id = {a["id"]: a for a in axes_reg}
        k = len(axes_reg)
        k_total += k
        if net_msg.get("k") != k:
            errors.append(f"Net {nid}: k={net_msg.get('k')} != {k}")
        expected_axes = [a["id"] for a in axes_reg]
        if net_msg.get("axes") != expected_axes:
            errors.append(f"Net {nid}: axes list does not match registry")

        code = net_msg.get("code", "")
        if not isinstance(code, str) or len(code) != k or any(ch not in VALID_CODE_CHARS for ch in code):
            errors.append(f"Net {nid}: invalid code={code!r} for k={k}")
            continue

        bits = [None if ch == "?" else int(ch) for ch in code]
        exp_danger = [i + 1 for i, b in enumerate(bits) if b == 1]
        exp_missing = [i + 1 for i, b in enumerate(bits) if b is None]
        if net_msg.get("danger", []) != exp_danger:
            errors.append(f"Net {nid}: danger={net_msg.get('danger', [])} != {exp_danger}")
        if net_msg.get("missing", []) != exp_missing:
            errors.append(f"Net {nid}: missing={net_msg.get('missing', [])} != {exp_missing}")

        exp_trigrams = [_trigram_value(bits[:3]), _trigram_value(bits[3:6])] if k > 3 else [_trigram_value(bits[:3])]
        if net_msg.get("trigrams") != exp_trigrams:
            errors.append(f"Net {nid}: trigrams={net_msg.get('trigrams')} != {exp_trigrams}")

        nd_calc[nid] = len(exp_danger)
        obs_calc[nid] = k - len(exp_missing)

        exp_missing_mode = bool(msg_check.get("explicit_missing"))
        body = net_msg.get("body", {})
        if body or (exp_missing_mode and "body" in net_msg):
            missing_ids = {axes_reg[i - 1]["id"] for i in exp_missing}
            if exp_missing_mode:
                for mid in sorted(missing_ids):
                    if mid not in body:
                        errors.append(f"Net {nid}: explicit_missing axis {mid!r} omitted from body")
            for aid, row in body.items():
                if aid not in ax_by_id:
                    errors.append(f"Net {nid}: unknown axis in body {aid!r}")
                    continue
                if aid in missing_ids:
                    if exp_missing_mode:
                        if row is not None:
                            errors.append(f"Net {nid}: explicit_missing axis {aid!r} must be null in body")
                    else:
                        errors.append(f"Net {nid}: missing axis {aid!r} must not appear in body")
                    continue
                if not isinstance(row, list) or len(row) != 4:
                    errors.append(f"Net {nid}.{aid}: body entry must be 4 numbers [value, margin, mu, state]")
                    continue
                val, _, _, st = row
                if st not in (0, 1):
                    errors.append(f"Net {nid}.{aid}: state={st!r} not in {{0, 1}}")
                elif (st == 1) != (margin(ax_by_id[aid], float(val)) > 0):
                    errors.append(f"Net {nid}.{aid}: displayed value {val} contradicts state={st}")

    dec = msg_check.get("decision", {})
    exp_nd = sum(nd_calc.values())
    exp_obs = sum(obs_calc.values())
    exp_miss = k_total - exp_obs
    if dec.get("n_danger") != exp_nd:
        errors.append(f"decision.n_danger={dec.get('n_danger')} != {exp_nd}")
    if dec.get("n_obs") != exp_obs:
        errors.append(f"decision.n_obs={dec.get('n_obs')} != {exp_obs}")
    if dec.get("n_missing", 0) != exp_miss:
        errors.append(f"decision.n_missing={dec.get('n_missing', 0)} != {exp_miss}")
    if dec.get("nets_danger") != nd_calc:
        errors.append("decision.nets_danger does not match net codes")
    if "danger_leader" in dec:
        max_nd = max(nd_calc.values()) if nd_calc else 0
        top_nets = [nid for nid, cnt in nd_calc.items() if cnt == max_nd]
        exp_leader = top_nets[0] if len(top_nets) == 1 else "tie"
        if dec.get("danger_leader") != exp_leader:
            errors.append(f"decision.danger_leader={dec.get('danger_leader')!r} != {exp_leader!r}")

    obs_danger_nets = [nid for nid in obs_calc if obs_calc[nid] > 0 and nd_calc[nid] > 0]
    exp_worst = max(obs_danger_nets, key=lambda nid: (nd_calc[nid] / obs_calc[nid], nd_calc[nid])) if obs_danger_nets else None
    if dec.get("worst_net") != exp_worst:
        errors.append(f"decision.worst_net={dec.get('worst_net')!r} != {exp_worst!r}")

    if not errors and replay_guard is not None and isinstance(msg.get("seq"), int):
        replay_guard.commit(msg.get("sender", "agent_a"), reg["registry"], msg["seq"])

    return errors


def assert_valid(
    msg: dict,
    reg: dict,
    strict_hash: bool = True,
    accepted_hashes: Optional[Iterable[str]] = None,
    secret_key: Optional[bytes] = None,
    require_auth: bool = False,
    replay_guard: Optional[ReplayGuard] = None,
    now_ts: Optional[int] = None,
) -> None:
    """Raise ValueError if the message violates the ICSP contract."""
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
        raise ValueError("ICSP contract violation: " + "; ".join(errors))
