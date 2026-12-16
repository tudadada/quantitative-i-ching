"""Kiểm tra ICSP v0.6: tương thích ngược v0.5 trên 586 tháng; mã 3 trạng thái ('?'); flips12; n_obs/worst_net; levels; nén H8.

    python icsp/tests/test_icsp_v06.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_5 as E5  # noqa: E402
from icsp import encoder_v0_6 as E6  # noqa: E402
from v5.hexagram import encode_hexagram, load_monthly  # noqa: E402


def test_backward_compat_macro() -> None:
    r2 = E6.load_registry("us_macro@2")
    hx = encode_hexagram(load_monthly())
    same_code = same_body = same_hex = has_levels = 0
    for _, r in hx.iterrows():
        vals = {a["id"]: float(r[a["id"]]) for a in r2["nets"][0]["axes"]}
        lvls = {lv["id"]: float(r[lv["id"]]) for lv in r2["levels"] if lv["id"] in r and r[lv["id"]] == r[lv["id"]]}
        m5 = E5.encode(r2, vals, model={"name": "m", "p_event": 0.2})
        m6 = E6.encode(r2, vals, model={"name": "m", "p_event": 0.2, "calibrated": True}, levels=lvls)
        n5, n6 = m5["nets"][0], m6["nets"][0]
        same_code += n6["code"] == n5["code"]
        same_body += n6["body"] == n5["body"]["axes"]
        same_hex += m6["label"]["macro"]["hexagram"] == m5["label"]["macro"]["hexagram"]
        has_levels += bool(m6.get("levels")) and all(k in m6["levels"] for k in lvls)
    n = len(hx)
    print(f"Tương thích v0.5 (us_macro@2): code {same_code}/{n}, body {same_body}/{n}, quẻ {same_hex}/{n}, levels {has_levels}/{n}")
    assert same_code == same_body == same_hex == has_levels == n


def test_missing_three_state_and_flips() -> None:
    icu = E6.load_registry("icu_sepsis@2")
    # vital: 1 quan sát (map=50 < 65 -> 1), 5 thiếu -> code '1?????' -> frac = 1/1 = 1.0
    # organ: đủ 6 tầng, 2 nguy hiểm (lactate=3.0, creat=1.8) -> frac = 2/6 = 0.333
    # gas: toàn bộ thiếu -> n_obs = 0, bỏ khóa body
    vals = {
        "map": 50.0,
        "lactate": 3.0,
        "creat": 1.8,
        "plt": 220.0,
        "bili": 0.7,
        "wbc_dev": 1.0,
        "glucose": 105.0,
    }
    prev_clean = {
        "vital": ["0?????", "1?????"],  # (0->1) = 1 flip; cur='1?????' -> (1->1)=0 flip => tổng = 1
        "organ": ["000000", "0?0000"],  # t0->t1: tầng 2 (0->?) bỏ qua = 0; t1->cur ('110000'): tầng 1 (0->1)=1, tầng 2 (?->1) bỏ qua => tổng = 1
    }
    msg = E6.encode(
        icu,
        vals,
        model={"name": "logreg_sepsis_cal", "p_event": 0.42, "calibrated": True, "base_rate_train": 0.0223},
        as_of="T",
        prev_codes=prev_clean,
    )
    vital, organ, gas = msg["nets"]
    assert vital["code"] == "1?????"
    assert vital["trigrams"] == [None, None]
    assert vital["missing"] == [2, 3, 4, 5, 6]
    assert list(vital["body"].keys()) == ["map"]
    assert vital["flips12"] == 1

    assert organ["code"] == "110000"
    assert organ["trigrams"] == [3, 0]
    assert organ["flips12"] == 1

    assert gas["code"] == "??????"
    assert "body" not in gas
    assert msg["decision"]["n_danger"] == 3
    assert msg["decision"]["n_obs"] == 7
    assert msg["decision"]["n_missing"] == 11
    assert msg["decision"]["nets_obs"] == {"vital": 1, "organ": 6, "gas": 0}
    assert msg["decision"]["worst_net"] == "vital"  # 1/1 = 1.0 > 2/6 = 0.333
    assert msg["decision"]["action_band"] == 1
    assert msg["decision"]["p_calibrated"] is True
    assert "vital" not in msg.get("label", {}) and msg["label"]["organ"]["hexagram"] == 3
    stripped = E6.strip_body(msg)
    assert all("body" not in n and "axes" in n for n in stripped["nets"])
    print("Kiểm tra '?' / flips12 / worst_net / actions / strip_body: ĐẠT")


def test_h6_h7_h8_real_lengths() -> None:
    default_data = os.path.join(os.path.dirname(ROOT), "fuzzy_hypercube_platform", "benchmarks", "data")
    data_dir = os.environ.get("BENCH_DATA", default_data)
    if not os.path.exists(os.path.join(data_dir, "physionet2019", "icu_cohort_1500.csv")):
        print("Bỏ qua kiểm tra độ dài H8 (không thấy BENCH_DATA cục bộ)")
        return
    os.environ["BENCH_DATA"] = data_dir
    from icsp.h78 import h78_build as B  # noqa: E402

    reg1 = E5.load_registry("icu_sepsis@1")
    reg2 = E6.load_registry("icu_sepsis@2")
    cases, *_ = B.build_sepsis(reg1)
    l5, l6, lj = [], [], []
    for _, vals, p, prev, j_msg, mname, asof in cases:
        m5 = E5.encode(reg1, vals, model={"name": mname, "p_event": round(p, 3)}, as_of=asof, prev_codes=prev)
        m6 = E6.encode(reg2, vals, model={"name": mname, "p_event": round(p, 3), "calibrated": False}, as_of=asof, prev_codes=prev)
        l5.append(len(json.dumps(m5, ensure_ascii=False)))
        l6.append(len(json.dumps(m6, ensure_ascii=False)))
        lj.append(len(json.dumps(j_msg, ensure_ascii=False)))
    avg5, avg6, avgj = sum(l5) / len(l5), sum(l6) / len(l6), sum(lj) / len(lj)
    print(f"Độ dài TB trên 40 ca H8: v0.5 = {avg5:.1f}, v0.6 = {avg6:.1f}, J = {avgj:.1f}")
    assert avg6 < avg5


def main() -> None:
    test_backward_compat_macro()
    test_missing_three_state_and_flips()
    test_h6_h7_h8_real_lengths()
    print("TẤT CẢ ĐẠT")


if __name__ == "__main__":
    main()
