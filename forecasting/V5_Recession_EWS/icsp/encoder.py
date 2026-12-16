"""ICSP v0.2 — bộ mã hóa tham chiếu (tất định).

Sửa so với v0.1 (từ thử nghiệm H4):
  1. Tiêu đề mang danh sách `axes` (id 6 hào theo thứ tự hào 1→6) → chỉ đọc tiêu đề vẫn biết hào nào là biến nào.
  2. `state` là căn cứ chính thức, tính trên giá trị đã khử nhiễu dấu phẩy động (đúng ngưỡng = 0); giá trị hiển thị tự tăng số chữ số thập phân cho tới khi không còn trái với `state`;
     thêm `margin` = khoảng cách có dấu tới ngưỡng (dương = phía nguy hiểm).
  3. Thông điệp không mang nhãn/đơn vị (nằm trong registry) và dùng dạng mảng gọn: axes[id] = [value, margin, mu, state].

    from icsp.encoder import load_registry, encode, render_text
"""

import json
import os
import sys
from typing import Dict, List, Optional
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "v3_frozen"))
from core.lexicon import get_lexicon  # noqa: E402  (lexicon V3 nguyên văn: tên 64 quẻ)

VERSION = "0.2"
_LEX = get_lexicon("iching")


def load_registry(name: str) -> dict:
    with open(os.path.join(HERE, "registry", f"{name}.json"), encoding="utf-8") as f:
        return json.load(f)


def membership(ax: dict, x: float) -> float:
    d = x - ax["center"]
    phi = d / ax["scale_low"] if d < 0 else d / ax["scale_high"]
    mu = 1.0 / (1.0 + np.exp(-np.clip(ax["steepness"] * phi, -30, 30)))
    return float(mu if ax["direction"] == "high" else 1.0 - mu)


def _margin(ax: dict, x: float) -> float:
    return (x - ax["center"]) if ax["direction"] == "high" else (ax["center"] - x)


def consistent_round(ax: dict, x: float, state: int, max_dp: int = 6) -> float:
    """Làm tròn ít chữ số nhất (≥2) sao cho giá trị hiển thị KHÔNG trái với state (sửa lỗi 2)."""
    for dp in range(2, max_dp + 1):
        v = round(x, dp)
        m = _margin(ax, v)
        exact = _margin(ax, x) == 0
        if (state == 1 and m > 0) or (state == 0 and (m < 0 or exact)):
            return v
    return round(x, max_dp)


def encode(reg: dict, values: Dict[str, float], prev_codes: Optional[List[str]] = None,
           levels: Optional[Dict[str, float]] = None, model: Optional[dict] = None, as_of: str = "T-1") -> dict:
    ids, bits, axes = [], [], {}
    for ax in reg["axes"]:
        x = round(float(values[ax["id"]]), 10)  # khử nhiễu dấu phẩy động: 4.0000000000000036 → 4.0
        mu = membership(ax, x)
        b = int(_margin(ax, x) > 0)  # đúng ngưỡng = chưa nguy hiểm (tương đương μ > 0.5)
        v = consistent_round(ax, x, b)
        mg = _margin(ax, v)
        ids.append(ax["id"])
        bits.append(b)
        axes[ax["id"]] = [v, round(mg, 4) if abs(mg) < 0.01 else round(mg, 2), round(mu, 2), b]
    code = "".join(str(b) for b in bits)
    hx = int(sum(b << i for i, b in enumerate(bits)))
    seq = list(prev_codes or [])[-12:] + [code]
    flips = sum(sum(a != c for a, c in zip(seq[k - 1], seq[k])) for k in range(1, len(seq)))
    header = {"code": code, "hexagram": hx, "name": _LEX.regime_name(hx), "axes": ids, "n_danger": int(sum(bits)),
              "danger": [i + 1 for i, b in enumerate(bits) if b], "moving": [i + 1 for i, a in enumerate(ids) if 0.3 < axes[a][2] < 0.7],
              "flips12": int(flips)}
    msg = {"icsp": VERSION, "registry": reg["registry"], "as_of": as_of, "header": header,
           "body": {"fields": ["value", "margin", "mu", "state"], "axes": axes}}
    if levels:
        msg["body"]["levels"] = {k: round(float(v), 2) for k, v in levels.items()}
    if model:
        msg["model"] = model
    return msg


def strip_body(msg: dict) -> dict:
    return {k: v for k, v in msg.items() if k != "body"}


def registry_card(reg: dict) -> str:
    """Bản định nghĩa ngắn gửi kèm một lần (không lặp trong từng thông điệp)."""
    lines = [f"Registry {reg['registry']} — {reg['subject']}:"]
    for a in reg["axes"]:
        sign = "<" if a["direction"] == "low" else ">"
        lines.append(f"  hào {a['hao']} · {a['id']} = {a['label']} ({a['unit']}); state=1 khi giá trị {sign} {a['center']:g}")
    for lv in reg.get("levels", []):
        lines.append(f"  level {lv['id']} = {lv['label']} ({lv['unit']})")
    return "\n".join(lines)


def render_text(msg: dict, reg: dict, layer: str = "full") -> str:
    h = msg["header"]
    out = [f"[ICSP {msg['icsp']} · {msg['registry']} · {msg['as_of']}] Quẻ {h['hexagram']:02d} ({h['name']}) · mã {h['code']} "
           f"(hào 1→6 = {', '.join(h['axes'])}) · state=1 ở hào {h['danger'] or '—'} · hào động {h['moving'] or '—'} · đổi hào 12 kỳ {h['flips12']}"]
    if "model" in msg:
        out.append(f"Mô hình {msg['model']['name']}: P = {msg['model']['p_event_12m']*100:.0f}%")
    if layer == "full" and "body" in msg:
        for a in reg["axes"]:
            v, mg, mu, st = msg["body"]["axes"][a["id"]]
            out.append(f"  {a['id']}: {v:g} (cách ngưỡng {mg:+g}) μ={mu:.2f} state={st}")
        if "levels" in msg["body"]:
            out.append("  levels: " + "; ".join(f"{k}={v:g}" for k, v in msg["body"]["levels"].items()))
    return "\n".join(out)
