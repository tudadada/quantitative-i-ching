"""ICSP v0.3 — tách LỚP QUYẾT ĐỊNH khỏi LỚP GỌI TÊN.

Thay đổi duy nhất so với v0.2 (encoder.py):
  - Khối `decision` đứng ĐẦU thông điệp: xác suất của mô hình (căn cứ chính thức), số hào nguy hiểm, hào nào, hào động, đổi hào 12 kỳ.
  - Tên quẻ và số quẻ chuyển xuống khối `label` ở CUỐI, ghi rõ "nhãn tham khảo".
  - Tùy chọn with_label=False bỏ hẳn khối label (để kiểm tra riêng tác động của tên quẻ).
Mọi giá trị số giữ nguyên như v0.2.
"""
from typing import Dict, List, Optional

from icsp import encoder as _v02

VERSION = "0.3"
load_registry = _v02.load_registry
registry_card = _v02.registry_card
LABEL_NOTE = "nhãn tham khảo, không dùng để quyết định"


def encode(reg: dict, values: Dict[str, float], prev_codes: Optional[List[str]] = None,
           levels: Optional[Dict[str, float]] = None, model: Optional[dict] = None, as_of: str = "T-1",
           with_label: bool = True) -> dict:
    m = _v02.encode(reg, values, prev_codes=prev_codes, levels=levels, model=model, as_of=as_of)
    h = m["header"]
    decision = {}
    if model:
        decision["p_event_12m"] = model["p_event_12m"]
        decision["p_source"] = f"model:{model['name']}"
    decision.update({"n_danger": h["n_danger"], "danger": h["danger"], "moving": h["moving"], "flips12": h["flips12"]})
    out = {"icsp": VERSION, "registry": m["registry"], "as_of": m["as_of"],
           "decision": decision,
           "header": {"code": h["code"], "axes": h["axes"]},
           "body": m["body"]}
    if with_label:
        out["label"] = {"hexagram": h["hexagram"], "name": h["name"], "note": LABEL_NOTE}
    return out


def strip_body(msg: dict) -> dict:
    return {k: v for k, v in msg.items() if k != "body"}
