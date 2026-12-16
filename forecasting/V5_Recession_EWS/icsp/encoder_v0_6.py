"""ICSP v0.6 — reference encoder: 3-state ('0'/'1'/'?') bit codes, n_obs normalization, sparse body stripping, levels, and action bands."""
import hashlib
import json
import os
import sys
from typing import Dict, List, Optional

import numpy as np

from .encoder_v0_5 import consistent_round, margin, membership  # noqa: F401

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v3_frozen"))
from core.lexicon import get_lexicon  # noqa: E402

VERSION = "0.6"
_LEX = get_lexicon("engineering")
TRIGRAM_NAMES = ["Kun", "Zhen", "Kan", "Dui", "Gen", "Li", "Xun", "Qian"]
LABEL_NOTE = "reference label only; do not use for decision-making"


def load_registry(name: str) -> dict:
    """Load a domain registry by name (defaults to @3 English schema when no @version is given)."""
    reg_dir = os.path.join(HERE, "registry")
    candidates = [f"{name}.json"] if "@" in name else [f"{name}@3.json", f"{name}@2.json", f"{name}@1.json"]
    for fn in candidates:
        path = os.path.join(reg_dir, fn)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError(f"Registry not found for {name!r} in {reg_dir}")


def registry_digest(reg: dict) -> str:
    """Compute a 12-hex truncated SHA-256 digest of the domain-contract fields in a registry."""
    payload = {
        "registry": reg["registry"],
        "nets": reg["nets"],
        "actions": reg.get("actions", []),
        "levels": reg.get("levels", []),
    }
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:12]


def _trigram_value(bits: List[Optional[int]]) -> Optional[int]:
    """Return trigram code 0..7 only when all 3 layers are present and non-missing."""
    if len(bits) != 3 or any(b is None for b in bits):
        return None
    return int(sum(b << i for i, b in enumerate(bits)))


def _count_flips(seq: List[str]) -> int:
    """Count transitions strictly between known states ('0' <-> '1'); ignore missing ('?') transitions."""
    known = ("0", "1")
    return int(
        sum(
            1
            for j in range(1, len(seq))
            for a, b in zip(seq[j - 1], seq[j])
            if a in known and b in known and a != b
        )
    )


def _resolve_action_band(reg: dict, p_event: Optional[float]) -> Optional[int]:
    """Map p_event to a discrete action band defined in the registry (if present)."""
    actions = reg.get("actions")
    if not actions or p_event is None or not np.isfinite(float(p_event)):
        return None
    p = float(p_event)
    for band in actions:
        lo = band.get("p_min", float("-inf"))
        hi = band.get("p_max", float("inf"))
        if lo <= p < hi:
            return int(band["level"])
    return int(actions[-1]["level"])


def encode_net(net: dict, values: Dict[str, Optional[float]], prev_codes: Optional[List[str]] = None) -> dict:
    """Encode a single subsystem net (1 <= k <= 6 layers) according to ICSP v0.6."""
    axes = net["axes"]
    k = len(axes)
    assert 1 <= k <= 6, "each net must contain between 1 and 6 axes"

    bits: List[Optional[int]] = []
    code_chars: List[str] = []
    body: Dict[str, List[float]] = {}
    danger: List[int] = []
    moving: List[int] = []
    missing: List[int] = []

    for i, ax in enumerate(axes, 1):
        raw = values.get(ax["id"])
        if raw is None or not np.isfinite(float(raw)):
            bits.append(None)
            code_chars.append("?")
            missing.append(i)
            continue

        v = round(float(raw), 10)
        mg = margin(ax, v)
        st = int(mg > 0)
        mu = membership(ax, v)
        vv = consistent_round(ax, v, st)
        mgv = margin(ax, vv)
        body[ax["id"]] = [vv, round(mgv, 4) if abs(mgv) < 0.01 else round(mgv, 2), round(mu, 2), st]
        bits.append(st)
        code_chars.append(str(st))
        if st:
            danger.append(i)
        if 0.3 < mu < 0.7:
            moving.append(i)

    code = "".join(code_chars)
    trigrams = [_trigram_value(bits[:3]), _trigram_value(bits[3:6])] if k > 3 else [_trigram_value(bits[:3])]

    out: dict = {"id": net["id"], "k": k, "code": code, "trigrams": trigrams}
    if 3 < k < 6:
        out["upper_bits"] = k - 3
    out["axes"] = [a["id"] for a in axes]
    if danger:
        out["danger"] = danger
    if moving:
        out["moving"] = moving
    if missing:
        out["missing"] = missing
    if prev_codes:
        out["flips12"] = _count_flips(list(prev_codes)[-12:] + [code])
    if body:
        out["body"] = body
    return out


def encode(
    reg: dict,
    values: Dict[str, Optional[float]],
    model: Optional[dict] = None,
    as_of: str = "T-1",
    prev_codes: Optional[Dict[str, List[str]]] = None,
    levels: Optional[Dict[str, Optional[float]]] = None,
    with_label: bool = True,
) -> dict:
    """Encode an ICSP v0.6 message from a registry, measurements, and optional sender model."""
    nets = [encode_net(n, values, (prev_codes or {}).get(n["id"])) for n in reg["nets"]]
    nd = {n["id"]: len(n.get("danger", [])) for n in nets}
    n_obs_map = {n["id"]: n["k"] - len(n.get("missing", [])) for n in nets}
    n_danger = int(sum(nd.values()))
    n_obs = int(sum(n_obs_map.values()))
    n_missing = int(sum(len(n.get("missing", [])) for n in nets))

    obs_danger_nets = [nid for nid in n_obs_map if n_obs_map[nid] > 0 and nd[nid] > 0]
    worst_net = (
        max(obs_danger_nets, key=lambda nid: (nd[nid] / n_obs_map[nid], nd[nid]))
        if obs_danger_nets
        else None
    )

    decision: dict = {}
    if model:
        p_event = model.get("p_event", model.get("p_event_12m"))
        if p_event is not None:
            decision["p_event"] = p_event
        decision["p_source"] = f"model:{model['name']}"
        if "calibrated" in model:
            decision["p_calibrated"] = bool(model["calibrated"])
        if "base_rate_train" in model:
            decision["base_rate_train"] = model["base_rate_train"]
        band = _resolve_action_band(reg, p_event)
        if band is not None:
            decision["action_band"] = band

    decision["n_danger"] = n_danger
    decision["n_obs"] = n_obs
    if n_missing:
        decision["n_missing"] = n_missing
    decision["nets_danger"] = nd
    if n_missing:
        decision["nets_obs"] = n_obs_map
    decision["worst_net"] = worst_net

    msg: dict = {
        "icsp": VERSION,
        "registry": reg["registry"],
        "reg_hash": registry_digest(reg),
        "as_of": as_of,
        "decision": decision,
        "nets": nets,
    }

    lvl_out = {}
    src_levels = levels if levels is not None else values
    for lv in reg.get("levels", []):
        raw = src_levels.get(lv["id"])
        if raw is not None and np.isfinite(float(raw)):
            lvl_out[lv["id"]] = round(float(raw), 2)
    if lvl_out:
        msg["levels"] = lvl_out

    if with_label:
        lab = {}
        for n in nets:
            if "?" in n["code"]:
                continue
            if n["k"] == 6:
                hx = sum(int(b) << i for i, b in enumerate(n["code"]))
                lab[n["id"]] = {"hexagram": hx, "name": _LEX.regime_name(hx)}
            elif n["k"] == 3:
                lab[n["id"]] = {"trigram": TRIGRAM_NAMES[n["trigrams"][0]]}
        if lab:
            lab["note"] = LABEL_NOTE
            msg["label"] = lab

    return msg


def strip_body(msg: dict) -> dict:
    """Return a copy of the message keeping only headers and net codes (omitting body)."""
    return {
        **{k: v for k, v in msg.items() if k != "nets"},
        "nets": [{k: v for k, v in n.items() if k != "body"} for n in msg["nets"]],
    }


def registry_card(reg: dict) -> str:
    """Render an English specification card for a registry (body convention, axes, levels, actions)."""
    sym = {"high": ">", "low": "<", "abs": "|x| >"}
    lines = [
        f"Registry {reg['registry']} — {reg['subject']}:",
        "  Body format per observed axis: [value, margin, mu, state] (missing axes are omitted from body and marked '?' in code).",
    ]
    for n in reg["nets"]:
        lines.append(f"  Net {n['id']} ({n.get('label', '')}), {len(n['axes'])} layers, ordered by priority:")
        for i, a in enumerate(n["axes"], 1):
            unit_str = f" ({a['unit']})" if a.get("unit") else ""
            lines.append(f"    layer {i} · {a['id']} = {a['label']}{unit_str}; state=1 when {sym[a['direction']]} {a['center']:g}")
    if reg.get("levels"):
        lvl_desc = ", ".join(f"{lv['id']} ({lv['label']}, {lv['unit']})" for lv in reg["levels"])
        lines.append(f"  Reference levels: {lvl_desc}")
    if reg.get("actions"):
        lines.append("  D1 action bands by p_event:")
        for band in reg["actions"]:
            if "p_min" in band and "p_max" in band:
                rng = f"{band['p_min']:g} <= p_event < {band['p_max']:g}"
            elif "p_max" in band:
                rng = f"p_event < {band['p_max']:g}"
            else:
                rng = f"p_event >= {band['p_min']:g}"
            lines.append(f"    {band['level']} = {band['label']} ({rng})")
    return "\n".join(lines)
