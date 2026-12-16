"""ICSP v0.4 — thêm HƯỚNG (Tứ Tượng) cho mỗi hào.

Thay đổi so với v0.3:
  - Mỗi hào có hướng dir ∈ {+1, 0, −1}: Δμ trong 6 kỳ > +0.05 → +1 (đang xấu đi, tiến về phía nguy hiểm);
    < −0.05 → −1 (đang tốt lên); còn lại 0 (đứng yên).
  - Pha Tứ Tượng mỗi hào (theo V7): (state, đang lên?) → 0 Thái âm (an toàn, yên/lui), 1 Thiếu dương (an toàn, đang xấu đi),
    2 Thái dương (nguy hiểm, đang xấu thêm hoặc đứng), 3 Thiếu âm (nguy hiểm, đang lui).
  - decision thêm `worsening` (các hào dir = +1) và `improving` (các hào dir = −1); header thêm `phase` (6 chữ số 0–3, hào 1→6);
    body.fields thêm "dir".
"""
from typing import Dict, List, Optional

from icsp import encoder as _v02
from icsp import encoder_v0_3 as _v03

VERSION = "0.4"
load_registry = _v02.load_registry
registry_card = _v02.registry_card
DEAD = 0.05


def direction(ax: dict, x_now: float, x_prev: float) -> int:
    d = _v02.membership(ax, x_now) - _v02.membership(ax, x_prev)
    return 1 if d > DEAD else (-1 if d < -DEAD else 0)


def phase(state: int, dirn: int) -> int:
    if state == 0:
        return 1 if dirn > 0 else 0
    return 3 if dirn < 0 else 2


def encode(reg: dict, values: Dict[str, float], values_6ago: Dict[str, float], prev_codes: Optional[List[str]] = None,
           levels: Optional[Dict[str, float]] = None, model: Optional[dict] = None, as_of: str = "T-1",
           with_label: bool = True) -> dict:
    m = _v03.encode(reg, values, prev_codes=prev_codes, levels=levels, model=model, as_of=as_of, with_label=with_label)
    m["icsp"] = VERSION
    dirs, ph = [], []
    for ax in reg["axes"]:
        dn = direction(ax, float(values[ax["id"]]), float(values_6ago[ax["id"]]))
        st = m["body"]["axes"][ax["id"]][3]
        dirs.append(dn)
        ph.append(phase(st, dn))
        m["body"]["axes"][ax["id"]] = m["body"]["axes"][ax["id"]] + [dn]
    m["body"]["fields"] = ["value", "margin", "mu", "state", "dir"]
    dec = m["decision"]
    dec["worsening"] = [i + 1 for i, d in enumerate(dirs) if d > 0]
    dec["improving"] = [i + 1 for i, d in enumerate(dirs) if d < 0]
    m["header"]["phase"] = "".join(str(p) for p in ph)
    # giữ thứ tự khóa: decision trước
    order = ["icsp", "registry", "as_of", "decision", "header", "body", "label"]
    return {k: m[k] for k in order if k in m}
