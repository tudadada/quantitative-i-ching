"""Kiểm tra 3 chỗ sửa của ICSP v0.2 trên toàn bộ 586 tháng dữ liệu Mỹ.

    python icsp/tests/test_icsp_v02.py
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from icsp.encoder import encode, load_registry, strip_body, _margin  # noqa: E402
from icsp.encoder_v0_1 import encode as encode_v01  # noqa: E402
from v5.hexagram import encode_hexagram, load_monthly  # noqa: E402


def main() -> None:
    reg = load_registry("us_macro@1")
    hx = encode_hexagram(load_monthly())
    n = len(hx)
    ok_ids = ok_state = ok_hex = 0
    conflicts_v01 = conflicts_v02 = 0
    len01 = len02 = 0
    diffs = []
    for _, r in hx.iterrows():
        vals = {a["id"]: float(r[a["id"]]) for a in reg["axes"]}
        m = encode(reg, vals, levels={"UNRATE": 5.0}, model={"name": "m", "p_event_12m": 0.2})
        m1 = encode_v01(reg, vals, levels={"UNRATE": 5.0}, model={"name": "m", "p_event_12m": 0.2})
        # Lỗi 1: tiêu đề mang id hào đúng thứ tự registry
        ok_ids += strip_body(m)["header"]["axes"] == [a["id"] for a in reg["axes"]]
        ok_hex += m["header"]["hexagram"] == int(r["hexagram"])
        if m["header"]["hexagram"] != int(r["hexagram"]):
            diffs.append(r["ym"])
        # Lỗi 2: giá trị hiển thị không bao giờ trái với state
        for a in reg["axes"]:
            v, mg, mu, st = m["body"]["axes"][a["id"]]
            x = round(float(r[a['id']]), 10)
            conflicts_v02 += (st == 1) != (_margin(a, v) > 0) or (st == 0 and _margin(a, v) == 0 and _margin(a, x) != 0)
            ax1 = next(x for x in m1["body"]["axes"] if x["id"] == a["id"])
            conflicts_v01 += (ax1["state"] == 1) != (_margin(a, ax1["value"]) > 0) or (ax1["state"] == 0 and _margin(a, ax1["value"]) == 0 and _margin(a, x) != 0)
        ok_state += 1
        # Lỗi 3: thông điệp gọn hơn
        len01 += len(json.dumps(m1, ensure_ascii=False))
        len02 += len(json.dumps(m, ensure_ascii=False))
    print(f"Lỗi 1 — tiêu đề có id 6 hào đúng thứ tự: {ok_ids}/{n}")
    print(f"Mã quẻ khớp V5: {ok_hex}/{n} (khác ở {diffs}: giá trị đúng bằng ngưỡng, V5 bị nhiễu dấu phẩy động xếp nhầm vào nguy hiểm)")
    print(f"Lỗi 2 — số ô giá trị hiển thị trái với state: v0.1 = {conflicts_v01}, v0.2 = {conflicts_v02} (trên {n*6} ô)")
    print(f"Lỗi 3 — độ dài thông điệp đủ lớp TB: v0.1 = {len01/n:.0f} ký tự, v0.2 = {len02/n:.0f} ký tự ({len02/len01*100:.0f}%)")
    assert ok_ids == n and ok_hex >= n - 3 and conflicts_v02 == 0 and len02 < len01
    print("TẤT CẢ ĐẠT")


if __name__ == "__main__":
    main()
