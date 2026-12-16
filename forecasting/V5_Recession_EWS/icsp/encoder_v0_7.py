"""ICSP v0.7 — Hardened & alias-compressed protocol built on top of ICSP v0.6 principles.

Improvements over v0.6 (preserving exact 3-state '0'/'1'/'?' semantics & consistent_round):
  1. Safe alias compression: deterministic net-indexed short axis aliases (e.g. v1..v6, o1..o6, g1..g6)
     bound cryptographically to reg_hash and session_init, eliminating repeated 'axes' arrays
     without re-introducing positional bit-counting errors from v0.1.
  2. RFC 8785 (JCS) canonical digest (`reg_hash` 16-hex wire / 64-hex session handshake) so
     Python/Rust/JS implementations produce identical hashes even across float formatting differences.
  3. Cryptographic authentication & anti-replay: optional `sender`, monotonic `seq`, UTC timestamp `ts`
     + `ttl`, `idem` (idempotency key for AUTO_ACTION), and canonical HMAC-SHA256 `sig`.
"""
import hashlib
import time
from typing import Dict, List, Optional, Tuple

import numpy as np

from .canonical import canonical_json, jcs_sha256, sign_hmac
from .encoder_v0_6 import (
    _LEX,
    LABEL_NOTE,
    TRIGRAM_NAMES,
    _resolve_action_band,
    encode_net,
    load_registry,
)

VERSION = "0.7"
WIRE_HASH_HEX = 16
SESSION_HASH_HEX = 64
DEFAULT_TTL_S = 300
ALIAS_MODES = ("numeric", "mnemonic")

# Curated compact mnemonics (2-4 ASCII chars) avoiding arbitrary number-lookup indirection
MNEMONIC_DEFAULTS: Dict[str, str] = {
    "temp_dev": "tmp",
    "o2sat": "spo2",
    "lactate": "lac",
    "creat": "cr",
    "bili": "bil",
    "wbc_dev": "wbc",
    "glucose": "glu",
    "paco2": "pco2",
    "pressure": "prs",
    "current": "cur",
    "voltage": "vlt",
    "thermo": "thm",
    "curve_min18": "crv",
    "fed_tight12": "fed",
    "cpi_yoy": "cpi",
    "baa_chg6": "baa",
    "indpro_yoy": "ind",
}


def registry_digest(reg: dict, hex_len: int = WIRE_HASH_HEX) -> str:
    """Compute canonical RFC 8785 SHA-256 digest of the domain-contract fields in a registry."""
    payload = {
        "registry": reg["registry"],
        "nets": reg["nets"],
        "actions": reg.get("actions", []),
        "levels": reg.get("levels", []),
    }
    return jcs_sha256(payload, hex_len=hex_len)


def build_aliases(
    reg: dict, mode: str = "numeric"
) -> Tuple[Dict[str, str], Dict[str, str], Dict[str, List[str]]]:
    """Build deterministic reversible alias maps bound to registry net order.

    Modes:
      - 'numeric':  net-indexed codes (e.g. v1..v6, o1..o6, g1..g6) — minimal wire bytes.
      - 'mnemonic': short intuitive IDs (e.g. map, lac, plt, ph) — avoids lookup indirection for edge LLMs.
    """
    if mode not in ALIAS_MODES:
        raise ValueError(f"Unsupported alias mode {mode!r}; expected one of {ALIAS_MODES}")

    axis_to_alias: Dict[str, str] = {}
    alias_to_axis: Dict[str, str] = {}
    net_aliases: Dict[str, List[str]] = {}

    if mode == "mnemonic":
        used = set()
        for net in reg["nets"]:
            alist: List[str] = []
            for ax in net["axes"]:
                aid = str(ax["id"])
                base = ax.get("alias") or MNEMONIC_DEFAULTS.get(aid)
                if not base:
                    clean = "".join(ch for ch in aid.lower() if ch.isalnum())
                    base = clean[:4] if len(clean) > 4 else clean
                al = base
                suffix = 2
                while al in used:
                    al = f"{base[:3]}{suffix}"
                    suffix += 1
                used.add(al)
                axis_to_alias[aid] = al
                alias_to_axis[al] = aid
                alist.append(al)
            net_aliases[net["id"]] = alist
        return axis_to_alias, alias_to_axis, net_aliases

    used_prefixes = set()
    net_prefixes: Dict[str, str] = {}
    fallback_idx = 0
    for net in reg["nets"]:
        nid = str(net["id"]).lower()
        cand = next((ch for ch in nid if ch.isalpha() and ch not in used_prefixes), None)
        if cand is None:
            while True:
                cand = f"n{fallback_idx}"
                fallback_idx += 1
                if cand not in used_prefixes:
                    break
        used_prefixes.add(cand)
        net_prefixes[net["id"]] = cand

    for net in reg["nets"]:
        pref = net_prefixes[net["id"]]
        alist = []
        for idx, ax in enumerate(net["axes"], 1):
            al = f"{pref}{idx}"
            axis_to_alias[ax["id"]] = al
            alias_to_axis[al] = ax["id"]
            alist.append(al)
        net_aliases[net["id"]] = alist
    return axis_to_alias, alias_to_axis, net_aliases


def build_session_init(
    reg: dict,
    sender: str = "agent_a",
    schema_epoch: int = 1,
    ttl_default_s: int = DEFAULT_TTL_S,
    secret_key: Optional[bytes] = None,
    alias_mode: str = "numeric",
    explicit_missing: bool = False,
) -> dict:
    """Create a session handshake packet registering full 256-bit reg_hash and alias dictionary."""
    axis_to_alias, _, net_aliases = build_aliases(reg, mode=alias_mode)
    pkt = {
        "type": "icsp_session_init",
        "icsp": VERSION,
        "sender": sender,
        "registry": reg["registry"],
        "schema_epoch": int(schema_epoch),
        "reg_hash_full": registry_digest(reg, hex_len=SESSION_HASH_HEX),
        "reg_hash": registry_digest(reg, hex_len=WIRE_HASH_HEX),
        "ttl_default_s": int(ttl_default_s),
        "alias_mode": alias_mode,
        "explicit_missing": bool(explicit_missing),
        "net_aliases": net_aliases,
        "axes_map": axis_to_alias,
        "actions": reg.get("actions", []),
    }
    if secret_key is not None:
        pkt["sig"] = sign_hmac(pkt, secret_key)
    return pkt


def _compute_idem_key(sender: str, reg_id: str, seq: int, action_band: Optional[int]) -> str:
    raw = f"{sender}|{reg_id}|{seq}|{action_band}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def encode(
    reg: dict,
    values: Dict[str, Optional[float]],
    model: Optional[dict] = None,
    as_of: str = "T",
    prev_codes: Optional[Dict[str, List[str]]] = None,
    levels: Optional[Dict[str, Optional[float]]] = None,
    with_label: bool = False,
    compact: bool = True,
    sender: Optional[str] = None,
    seq: Optional[int] = None,
    ts: Optional[int] = None,
    ttl_s: Optional[int] = DEFAULT_TTL_S,
    secret_key: Optional[bytes] = None,
    alias_mode: str = "numeric",
    explicit_missing: bool = False,
) -> dict:
    """Encode an ICSP v0.7 message (compact alias-compressed by default).

    Args:
      alias_mode: 'numeric' (v1..o6..g6) or 'mnemonic' (map, lac, plt, ph).
      explicit_missing: when True, include missing axes in 'body' explicitly as null
        so ultra-light edge LLMs never mistake omitted keys for normal ('no').
    """
    raw_nets = [encode_net(n, values, (prev_codes or {}).get(n["id"])) for n in reg["nets"]]
    axis_to_alias, _, _ = build_aliases(reg, mode=alias_mode)

    nd = {n["id"]: len(n.get("danger", [])) for n in raw_nets}
    n_obs_map = {n["id"]: n["k"] - len(n.get("missing", [])) for n in raw_nets}
    n_danger = int(sum(nd.values()))
    n_obs = int(sum(n_obs_map.values()))
    n_missing = int(sum(len(n.get("missing", [])) for n in raw_nets))

    obs_danger_nets = [nid for nid in n_obs_map if n_obs_map[nid] > 0 and nd[nid] > 0]
    worst_net = (
        max(obs_danger_nets, key=lambda nid: (nd[nid] / n_obs_map[nid], nd[nid]))
        if obs_danger_nets
        else None
    )

    decision: dict = {}
    action_band = None
    if model:
        p_event = model.get("p_event", model.get("p_event_12m"))
        if p_event is not None:
            decision["p_event"] = p_event
        if not compact and "name" in model:
            decision["p_source"] = f"model:{model['name']}"
        if "calibrated" in model:
            decision["p_calibrated"] = bool(model["calibrated"])
        if not compact and "base_rate_train" in model:
            decision["base_rate_train"] = model["base_rate_train"]
        action_band = _resolve_action_band(reg, p_event)
        if action_band is not None:
            decision["action_band"] = action_band

    decision["n_danger"] = n_danger
    decision["n_obs"] = n_obs
    if n_missing:
        decision["n_missing"] = n_missing
    decision["nets_danger"] = nd
    if len(reg["nets"]) > 1:
        max_nd = max(nd.values())
        top_nets = [nid for nid, cnt in nd.items() if cnt == max_nd]
        decision["danger_leader"] = top_nets[0] if len(top_nets) == 1 else "tie"
    if n_missing:
        decision["nets_obs"] = n_obs_map
    decision["worst_net"] = worst_net

    nets_out = []
    for n, nr in zip(raw_nets, reg["nets"]):
        raw_body = n.get("body", {})
        if compact:
            # In compact v0.7 mode, axes/danger/missing are deterministically reconstructible
            # from reg_hash + code, and body uses bound short aliases (numeric or mnemonic).
            no = {
                "id": n["id"],
                "code": n["code"],
                "trigrams": n["trigrams"],
            }
            if "moving" in n:
                no["moving"] = n["moving"]
            if "flips12" in n:
                no["flips12"] = n["flips12"]
            if explicit_missing:
                no["body"] = {
                    axis_to_alias[ax["id"]]: raw_body.get(ax["id"], None)
                    for ax in nr["axes"]
                }
            elif raw_body:
                no["body"] = {axis_to_alias[aid]: row for aid, row in raw_body.items()}
            nets_out.append(no)
        else:
            if explicit_missing:
                ncopy = dict(n)
                ncopy["body"] = {ax["id"]: raw_body.get(ax["id"], None) for ax in nr["axes"]}
                nets_out.append(ncopy)
            else:
                nets_out.append(n)

    msg: dict = {
        "icsp": VERSION,
        "registry": reg["registry"],
        "reg_hash": registry_digest(reg),
        "as_of": as_of,
        "decision": decision,
        "nets": nets_out,
    }
    if compact:
        msg["aliased"] = True
        if alias_mode != "numeric":
            msg["alias_mode"] = alias_mode
    if explicit_missing:
        msg["explicit_missing"] = True

    if sender is not None:
        msg["sender"] = sender
    if seq is not None:
        msg["seq"] = int(seq)
        msg["ts"] = int(time.time()) if ts is None else int(ts)
        if ttl_s is not None:
            msg["ttl"] = int(ttl_s)
        msg["idem"] = _compute_idem_key(sender or "agent_a", reg["registry"], int(seq), action_band)
    elif ts is not None:
        msg["ts"] = int(ts)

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
        for n in raw_nets:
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

    if secret_key is not None:
        msg["sig"] = sign_hmac(msg, secret_key)

    return msg


def expand_message(msg: dict, reg: dict) -> dict:
    """Reconstruct full v0.6-equivalent net fields (k, axes, danger, missing, full body keys) from v0.7 compact msg."""
    _, alias_to_axis, _ = build_aliases(reg, mode=msg.get("alias_mode", "numeric"))
    reg_nets = {n["id"]: n for n in reg["nets"]}
    out = dict(msg)
    expanded_nets = []
    for n in msg.get("nets", []):
        nr = reg_nets.get(n["id"])
        if nr is None:
            expanded_nets.append(n)
            continue
        code = n.get("code", "")
        axes = [a["id"] for a in nr["axes"]]
        bits = [None if c == "?" else int(c) for c in code]
        ne = {
            "id": n["id"],
            "k": len(axes),
            "code": code,
            "trigrams": n.get("trigrams"),
            "axes": axes,
        }
        if 3 < len(axes) < 6:
            ne["upper_bits"] = len(axes) - 3
        danger = [i + 1 for i, b in enumerate(bits) if b == 1]
        missing = [i + 1 for i, b in enumerate(bits) if b is None]
        if danger:
            ne["danger"] = danger
        if "moving" in n:
            ne["moving"] = n["moving"]
        if missing:
            ne["missing"] = missing
        if "flips12" in n:
            ne["flips12"] = n["flips12"]
        if "body" in n:
            body_raw = n["body"]
            ne["body"] = {alias_to_axis.get(k, k): v for k, v in body_raw.items()}
        expanded_nets.append(ne)
    out["nets"] = expanded_nets
    return out


def strip_body(msg: dict) -> dict:
    """Return a copy of the message without body payloads."""
    return {
        **{k: v for k, v in msg.items() if k != "nets"},
        "nets": [{k: v for k, v in n.items() if k != "body"} for n in msg["nets"]],
    }


def dumps_wire(msg: dict) -> str:
    """Serialize message cleanly without whitespace for minimal wire payload."""
    return canonical_json(msg)


def registry_card_v07(reg: dict, alias_mode: str = "numeric", explicit_missing: bool = False) -> str:
    """Render compact English specification card including deterministic axis aliases for LLM lookup."""
    sym = {"high": ">", "low": "<", "abs": "|x| >"}
    axis_to_alias, _, _ = build_aliases(reg, mode=alias_mode)
    body_note = (
        "  Body value per axis key: [value, margin, mu, state] when observed, or null when missing at T ('unknown')."
        if explicit_missing
        else "  Body tuple per observed alias: [value, margin, mu, state] (missing axes omitted & marked '?' in code)."
    )
    lines = [
        f"Registry {reg['registry']} (reg_hash={registry_digest(reg)}) — {reg['subject']}:",
        body_note,
    ]
    if len(reg["nets"]) > 1:
        lines.append(
            "  Decision fields: decision.nets_danger gives raw exceeded count per net; "
            "decision.danger_leader gives the raw-count leader net ID or 'tie' on ties; "
            "decision.worst_net ranks by (count / observed_axes) ratio."
        )
    for n in reg["nets"]:
        lines.append(f"  Net {n['id']} ({n.get('label', '')}), {len(n['axes'])} layers:")
        for i, a in enumerate(n["axes"], 1):
            al = axis_to_alias[a["id"]]
            unit_str = f" ({a['unit']})" if a.get("unit") else ""
            if alias_mode == "mnemonic":
                lines.append(f"    {al} = {a['label']}{unit_str}; state=1 if {sym[a['direction']]} {a['center']:g}")
            else:
                lines.append(f"    {al} [layer {i} · {a['id']}] = {a['label']}{unit_str}; state=1 if {sym[a['direction']]} {a['center']:g}")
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
