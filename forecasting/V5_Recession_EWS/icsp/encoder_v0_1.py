"""ICSP v0.1 — bộ mã hóa tham chiếu (BẢN CŨ, giữ để tái lập H4 v0.1).

    from icsp.encoder import load_registry, encode, render_text
    reg = load_registry("us_macro@1")
    msg = encode(reg, values={...6 biến...}, prev_codes=[...12 mã quẻ trước...], levels={...}, model={...})
    print(render_text(msg, layer="full"))   # hoặc layer="header"
"""

import json
import os
import sys
from typing import Dict, List, Optional
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v3_frozen"))
from core.lexicon import get_lexicon  # noqa: E402  (lexicon V3 nguyên văn: tên 64 quẻ)

VERSION = "0.1"
_LEX = get_lexicon("iching")


def load_registry(name: str) -> dict:
    with open(os.path.join(HERE, "registry", f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def membership(ax: dict, x: float) -> float:
    d = x - ax["center"]
    phi = d / ax["scale_low"] if d < 0 else d / ax["scale_high"]
    mu = 1.0 / (1.0 + np.exp(-np.clip(ax["steepness"] * phi, -30, 30)))
    return float(mu if ax["direction"] == "high" else 1.0 - mu)


def code_of(bits: List[int]) -> str:
    return "".join(str(b) for b in bits)  # hào 1 → hào 6


def hexagram_of(bits: List[int]) -> int:
    return int(sum(b << i for i, b in enumerate(bits)))


def encode(reg: dict, values: Dict[str, float], prev_codes: Optional[List[str]] = None,
           levels: Optional[Dict[str, float]] = None, model: Optional[dict] = None, as_of: str = "T-1") -> dict:
    axes, bits = [], []
    for ax in reg["axes"]:
        v = float(values[ax["id"]])
        mu = membership(ax, v)
        b = int(mu > 0.5)
        bits.append(b)
        axes.append({"hao": ax["hao"], "id": ax["id"], "label": ax["label"], "value": round(v, 2), "unit": ax["unit"],
                     "threshold": ax["center"], "direction": ax["direction"], "mu": round(mu, 2), "state": b})
    code = code_of(bits)
    hx = hexagram_of(bits)
    seq = list(prev_codes or [])[-12:] + [code]
    flips = sum(sum(a != b for a, b in zip(seq[k - 1], seq[k])) for k in range(1, len(seq)))
    header = {"code": code, "hexagram": hx, "name": _LEX.regime_name(hx), "n_danger": int(sum(bits)),
              "danger": [a["hao"] for a in axes if a["state"] == 1],
              "moving": [a["hao"] for a in axes if 0.3 < a["mu"] < 0.7], "flips12": int(flips)}
    msg = {"icsp": VERSION, "registry": reg["registry"], "subject": reg["subject"], "as_of": as_of,
           "header": header, "body": {"axes": axes}}
    if levels:
        msg["body"]["levels"] = {k: round(float(v), 2) for k, v in levels.items()}
    if model:
        msg["model"] = model
    return msg


def render_text(msg: dict, layer: str = "full", reg: Optional[dict] = None) -> str:
    h = msg["header"]
    out = [f"[ICSP {msg['icsp']} · {msg['registry']} · {msg['subject']} · {msg['as_of']}]",
           f"Quẻ {h['hexagram']:02d} ({h['name']}) · mã {h['code']} (hào 1→6) · nguy hiểm {h['n_danger']}/6: "
           f"{h['danger'] or 'không'} · hào động: {h['moving'] or 'không'} · đổi hào 12 kỳ: {h['flips12']}"]
    if "model" in msg:
        out.append(f"Mô hình {msg['model']['name']}: P(sự kiện trong 12 kỳ) = {msg['model']['p_event_12m']*100:.0f}%")
    if layer == "full":
        for a in msg["body"]["axes"]:
            sign = "<" if a["direction"] == "low" else ">"
            out.append(f"  H{a['hao']} {a['label']}: {a['value']:+.2f} {a['unit']} (nguy hiểm khi {sign} {a['threshold']:g}) "
                       f"μ={a['mu']:.2f} → {'⚊ 1' if a['state'] else '⚋ 0'}")
        if "levels" in msg["body"]:
            names = {lv["id"]: f"{lv['label']} ({lv['unit']})" for lv in (reg or {}).get("levels", [])}
            out.append("  Mức gốc: " + "; ".join(f"{names.get(k, k)} = {v:.2f}" for k, v in msg["body"]["levels"].items()))
    return "\n".join(out)
