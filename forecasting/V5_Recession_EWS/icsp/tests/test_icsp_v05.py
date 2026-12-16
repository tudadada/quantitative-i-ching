"""Kiểm tra ICSP v0.5: tương thích v0.3 trên 586 tháng; quái/ma trận; mạng < 6 tầng; hướng abs.

    python icsp/tests/test_icsp_v05.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_5 as E5  # noqa: E402
from icsp import encoder_v0_3 as E3  # noqa: E402
from v5.hexagram import encode_hexagram, load_monthly  # noqa: E402


def main():
    r1, r2 = E3.load_registry("us_macro@1"), E5.load_registry("us_macro@2")
    hx = encode_hexagram(load_monthly())
    same_code = same_body = same_hex = 0
    for _, r in hx.iterrows():
        vals = {a["id"]: float(r[a["id"]]) for a in r1["axes"]}
        m3 = E3.encode(r1, vals, model={"name": "m", "p_event_12m": 0.2})
        m5 = E5.encode(r2, vals, model={"name": "m", "p_event": 0.2})
        n = m5["nets"][0]
        same_code += n["code"] == m3["header"]["code"]
        same_body += n["body"]["axes"] == m3["body"]["axes"]
        lo, up = n["trigrams"]
        same_hex += (lo + 8 * up) == m3["label"]["hexagram"] == m5["label"]["macro"]["hexagram"]
    N = len(hx)
    print(f"Tương thích v0.3: code {same_code}/{N}, body {same_body}/{N}, quẻ = hạ + 8·thượng {same_hex}/{N}")
    assert same_code == same_body == same_hex == N

    sk = E5.load_registry("skab_pump@1")
    vals = {"acc1": 2.5, "acc2": -0.3, "pressure": -2.4, "flow": 1.0, "current": 0.1, "voltage": 0.2, "temp": 2.0, "thermo": -1.9}
    m = E5.encode(sk, vals, model={"name": "lr", "p_event": 0.7})
    mech, elec = m["nets"]
    assert mech["code"] == "1010" and mech["trigrams"] == [5, 0] and mech["upper_bits"] == 1
    assert elec["code"] == "0000", "đúng ngưỡng |z| = 2.0 là chưa nguy hiểm"
    assert m["decision"]["n_danger"] == 2 and m["decision"]["worst_net"] == "mech"
    assert "label" not in m, "mạng 4 tầng không có tên quẻ"
    assert list(m.keys())[3] == "decision"
    tri = {"registry": "t", "subject": "t", "nets": [{"id": "t", "axes": sk["nets"][0]["axes"][:3]}]}
    mt = E5.encode(tri, vals)
    assert mt["label"]["t"]["trigram"] == E5.TRIGRAM_NAMES[5]
    print(m)
    print("TẤT CẢ ĐẠT")


if __name__ == "__main__":
    main()
