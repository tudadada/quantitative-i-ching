"""ICSP v0.5 — bộ mã hóa tham chiếu: nhiều mạng, mỗi mạng k ≤ 6 tầng, quái là đơn vị gốc (xem SPEC_ICSP_v0.5.md)."""
import json
import os
import sys
from typing import Dict, List, Optional

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v3_frozen"))
from core.lexicon import get_lexicon  # noqa: E402

VERSION = "0.5.1"  # 0.5.1: thêm quy tắc giá trị thiếu (missing)
_LEX = get_lexicon("iching")
TRIGRAM_NAMES = ["Khôn", "Chấn", "Khảm", "Đoài", "Cấn", "Ly", "Tốn", "Càn"]  # bit tầng 1 = bit thấp; 0 = ☷ ... 7 = ☰
LABEL_NOTE = "nhãn tham khảo, không dùng để quyết định"


def load_registry(name: str) -> dict:
    with open(os.path.join(HERE, "registry", f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def _x(ax, v):
    return abs(v) if ax["direction"] == "abs" else v


def margin(ax: dict, v: float) -> float:
    x = _x(ax, v)
    return (ax["center"] - x) if ax["direction"] == "low" else (x - ax["center"])


def membership(ax: dict, v: float) -> float:
    m = margin(ax, v)
    if ax["direction"] == "low":  # phía nguy hiểm của 'low' là x < center → dùng scale_low (giống v0.2)
        phi = m / (ax["scale_low"] if m >= 0 else ax["scale_high"])
    else:
        phi = m / (ax["scale_high"] if m >= 0 else ax["scale_low"])
    return float(1.0 / (1.0 + np.exp(-np.clip(ax["steepness"] * phi, -30, 30))))


def consistent_round(ax: dict, v: float, state: int, max_dp: int = 6) -> float:
    exact = margin(ax, v) == 0
    for dp in range(2, max_dp + 1):
        r = round(v, dp)
        m = margin(ax, r)
        if (state == 1 and m > 0) or (state == 0 and (m < 0 or exact)):
            return r
    return round(v, max_dp)


def encode_net(net: dict, values: Dict[str, float], prev_codes: Optional[List[str]] = None) -> dict:
    axes = net["axes"]
    k = len(axes)
    assert 1 <= k <= 6, "mỗi mạng có từ 1 đến 6 tầng"
    bits, body, mus, missing = [], {}, [], []
    for i, ax in enumerate(axes):
        raw = values.get(ax["id"])
        if raw is None or not np.isfinite(float(raw)):
            body[ax["id"]] = [None, None, None, 0]  # thiếu số liệu: state = 0, ghi vào missing
            bits.append(0)
            mus.append(None)
            missing.append(i + 1)
            continue
        v = round(float(raw), 10)
        mg = margin(ax, v)
        st = int(mg > 0)
        mu = membership(ax, v)
        vv = consistent_round(ax, v, st)
        mgv = margin(ax, vv)
        body[ax["id"]] = [vv, round(mgv, 4) if abs(mgv) < 0.01 else round(mgv, 2), round(mu, 2), st]
        bits.append(st)
        mus.append(mu)
    code = "".join(map(str, bits))
    lower = sum(b << i for i, b in enumerate(bits[:3]))
    upper = sum(b << i for i, b in enumerate(bits[3:6]))
    out = {"id": net["id"], "k": k, "code": code, "trigrams": [lower, upper] if k > 3 else [lower]}
    if 3 < k < 6:
        out["upper_bits"] = k - 3
    out["axes"] = [a["id"] for a in axes]
    out["danger"] = [i + 1 for i, b in enumerate(bits) if b]
    out["moving"] = [i + 1 for i, m in enumerate(mus) if m is not None and 0.3 < m < 0.7]
    if missing:
        out["missing"] = missing
    if prev_codes:
        seq = list(prev_codes)[-12:] + [code]
        out["flips12"] = int(sum(sum(a != b for a, b in zip(seq[j - 1], seq[j])) for j in range(1, len(seq))))
    out["body"] = {"fields": ["value", "margin", "mu", "state"], "axes": body}
    return out


def encode(reg: dict, values: Dict[str, float], model: Optional[dict] = None, as_of: str = "T-1",
           prev_codes: Optional[Dict[str, List[str]]] = None, with_label: bool = True) -> dict:
    nets = [encode_net(n, values, (prev_codes or {}).get(n["id"])) for n in reg["nets"]]
    nd = {n["id"]: len(n["danger"]) for n in nets}
    frac = {n["id"]: nd[n["id"]] / n["k"] for n in nets}
    decision = {}
    if model:
        decision["p_event"] = model["p_event"]
        decision["p_source"] = f"model:{model['name']}"
    nmis = sum(len(n.get("missing", [])) for n in nets)
    decision.update({"n_danger": int(sum(nd.values())), "nets_danger": nd, **({"n_missing": nmis} if nmis else {}),
                     "worst_net": max(frac, key=lambda i: (frac[i], nd[i])) if any(nd.values()) else None})
    msg = {"icsp": VERSION, "registry": reg["registry"], "as_of": as_of, "decision": decision, "nets": nets}
    if with_label:
        lab = {}
        for n in nets:
            if n["k"] == 6:
                hx = sum(int(b) << i for i, b in enumerate(n["code"]))
                lab[n["id"]] = {"hexagram": hx, "name": _LEX.regime_name(hx)}
            elif n["k"] == 3:
                lab[n["id"]] = {"trigram": TRIGRAM_NAMES[n["trigrams"][0]]}
        if lab:
            lab["note"] = LABEL_NOTE
            msg["label"] = lab
    return msg


def registry_card(reg: dict) -> str:
    sym = {"high": ">", "low": "<", "abs": "|x| >"}
    lines = [f"Registry {reg['registry']} — {reg['subject']}:"]
    for n in reg["nets"]:
        lines.append(f"  Mạng {n['id']} ({n.get('label', '')}), {len(n['axes'])} tầng, thứ tự = ưu tiên:")
        for i, a in enumerate(n["axes"], 1):
            lines.append(f"    tầng {i} · {a['id']} = {a['label']} ({a['unit']}); state=1 khi {sym[a['direction']]} {a['center']:g}")
    return "\n".join(lines)
