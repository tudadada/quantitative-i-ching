"""Kiểm thử đơn vị cho validator, router Tầng 1, handoff 2 pha và bảng điều phối liên lĩnh vực.

    python icsp/tests/test_tier1_router.py
"""
import copy
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_6 as E6  # noqa: E402
from icsp.router import RouterConfig, build_handoff, cross_domain_board, route_message  # noqa: E402
from icsp.validator import assert_valid, validate_message, validate_registry  # noqa: E402


def test_registry_and_contract_validation() -> None:
    for name in ("us_macro@3", "skab_pump@3", "usgs_estuary@3", "icu_sepsis@3", "us_macro@2", "skab_pump@2", "usgs_estuary@2", "icu_sepsis@2"):
        reg = E6.load_registry(name)
        assert validate_registry(reg) == []

    # Verify @3 default registries, registry_card, labels, and validator errors contain zero Vietnamese accents
    import re
    vi_re = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.I)
    for name in ("us_macro", "skab_pump", "usgs_estuary", "icu_sepsis"):
        reg = E6.load_registry(name)
        assert reg["registry"].endswith("@3")
        assert not vi_re.search(E6.registry_card(reg)), f"Vietnamese characters found in {name} registry_card"
        vals = {a["id"]: float(a["center"]) for n in reg["nets"] for a in n["axes"]}
        msg = E6.encode(reg, vals, model={"name": "lr", "p_event": 0.1, "calibrated": True})
        assert not vi_re.search(str(msg)), f"Vietnamese characters found in {name} encoded message"

    bad_reg = copy.deepcopy(E6.load_registry("usgs_estuary@3"))
    bad_reg["nets"][0]["axes"][0]["direction"] = "sideways"
    errs_reg = validate_registry(bad_reg)
    assert errs_reg and not vi_re.search(" ".join(errs_reg))

    sk = E6.load_registry("skab_pump@3")
    vals = {a["id"]: 0.1 for n in sk["nets"] for a in n["axes"]}
    msg = E6.encode(sk, vals, model={"name": "lr", "p_event": 0.05, "calibrated": True})
    assert_valid(msg, sk)

    # Tampering threshold without changing version -> caught by reg_hash
    tampered_reg = copy.deepcopy(sk)
    tampered_reg["nets"][0]["axes"][0]["center"] = 3.0
    errs_hash = validate_message(msg, tampered_reg)
    assert any("reg_hash" in e for e in errs_hash)
    assert not vi_re.search(" ".join(errs_hash))

    # Giả mạo state trong body mâu thuẫn với giá trị hiển thị -> validator bắt lỗi
    tampered_msg = copy.deepcopy(msg)
    tampered_msg["nets"][0]["body"]["acc1"][3] = 1
    assert route_message(tampered_msg, sk)["route"] == "REJECT_INVALID"
    print("Kiểm thử validator & hợp đồng reg_hash: ĐẠT")


def test_five_router_paths_and_handoff() -> None:
    sk = E6.load_registry("skab_pump@2")
    cfg = RouterConfig()

    # 1. PASS: tất cả an toàn (|z| = 0.2), không hào động (mu ~ 0.0), calibrated=True, p=0.05
    safe_vals = {a["id"]: 0.2 for n in sk["nets"] for a in n["axes"]}
    m_pass = E6.encode(sk, safe_vals, model={"name": "lr", "p_event": 0.05, "calibrated": True})
    r_pass = route_message(m_pass, sk, cfg)
    assert r_pass["route"] == "PASS" and not r_pass["pull_body"]
    h_pass = build_handoff(m_pass, r_pass)
    assert all("body" not in n for n in h_pass["payload"]["nets"])

    # 2. AUTO_ACTION: nguy hiểm rõ (|z| = 3.5 -> mu ~ 0.99, không hào động), p=0.85, calibrated=True
    bad_vals = {a["id"]: 3.5 for n in sk["nets"] for a in n["axes"]}
    m_auto = E6.encode(sk, bad_vals, model={"name": "lr", "p_event": 0.85, "calibrated": True})
    r_auto = route_message(m_auto, sk, cfg)
    assert r_auto["route"] == "AUTO_ACTION" and r_auto["action_band"] == 2 and not r_auto["pull_body"]

    # 3. ESCALATE_MISSING: chỉ có 2/8 cảm biến đo được (< 0.5)
    sparse_vals = {"acc1": 0.2, "acc2": 0.2}
    m_miss = E6.encode(sk, sparse_vals, model={"name": "lr", "p_event": 0.10, "calibrated": True})
    r_miss = route_message(m_miss, sk, cfg)
    assert r_miss["route"] == "ESCALATE_MISSING" and not r_miss["pull_body"]

    # 4a. LLM_DEEP_INSPECT vì hào động (|z| = 1.95 -> 0.3 < mu < 0.7)
    mov_vals = {**safe_vals, "acc1": 1.95}
    m_mov = E6.encode(sk, mov_vals, model={"name": "lr", "p_event": 0.08, "calibrated": True})
    r_mov = route_message(m_mov, sk, cfg)
    assert r_mov["route"] == "LLM_DEEP_INSPECT" and r_mov["pull_body"]
    assert any(x.startswith("moving_axes") for x in r_mov["reasons"])
    h_mov = build_handoff(m_mov, r_mov)
    assert any("body" in n for n in h_mov["payload"]["nets"])

    # 4b. LLM_DEEP_INSPECT vì mô hình chưa hiệu chỉnh (p_calibrated=False)
    m_uncal = E6.encode(sk, safe_vals, model={"name": "lr", "p_event": 0.05, "calibrated": False})
    r_uncal = route_message(m_uncal, sk, cfg)
    assert r_uncal["route"] == "LLM_DEEP_INSPECT" and "uncalibrated_or_unknown_model" in r_uncal["reasons"]

    # 4c. LLM_DEEP_INSPECT vì sát ngưỡng bảng hành động (0.25 - 0.02 = 0.23)
    m_border = E6.encode(sk, safe_vals, model={"name": "lr", "p_event": 0.23, "calibrated": True})
    r_border = route_message(m_border, sk, cfg)
    assert r_border["route"] == "LLM_DEEP_INSPECT" and "borderline_probability" in r_border["reasons"]

    # 4d. LLM_DEEP_INSPECT vì xung đột: action_band=0 nhưng 6/8 cảm biến vượt ngưỡng
    conf_vals = {a["id"]: (3.5 if i < 6 else 0.1) for i, a in enumerate(a for n in sk["nets"] for a in n["axes"])}
    m_conf = E6.encode(sk, conf_vals, model={"name": "lr", "p_event": 0.08, "calibrated": True})
    r_conf = route_message(m_conf, sk, cfg)
    assert r_conf["route"] == "LLM_DEEP_INSPECT" and "conflict_low_model_high_danger" in r_conf["reasons"]

    # 4e. LLM_DEEP_INSPECT vì chập chờn cao (flips12 >= 4)
    m_flip = E6.encode(
        sk,
        safe_vals,
        model={"name": "lr", "p_event": 0.08, "calibrated": True},
        prev_codes={"mech": ["0000", "1100", "0000", "1100"]},
    )
    r_flip = route_message(m_flip, sk, cfg)
    assert r_flip["route"] == "LLM_DEEP_INSPECT" and any(x.startswith("high_flickering") for x in r_flip["reasons"])
    print("Kiểm thử 5 tuyến Router & Handoff 2 pha: ĐẠT")


def test_cross_domain_board() -> None:
    sk = E6.load_registry("skab_pump@2")
    wt = E6.load_registry("usgs_estuary@2")
    icu = E6.load_registry("icu_sepsis@2")

    m_sk = E6.encode(sk, {a["id"]: 0.2 for n in sk["nets"] for a in n["axes"]}, model={"name": "lr", "p_event": 0.04, "calibrated": True})
    m_wt = E6.encode(wt, {"do": 4.2, "temp": 31.5, "cond": 25000, "ph": 7.9, "turb": 20}, model={"name": "lr", "p_event": 0.88, "calibrated": True})
    m_icu = E6.encode(icu, {"map": 55.0}, model={"name": "lr", "p_event": 0.30, "calibrated": True})

    board = cross_domain_board([
        (m_sk, route_message(m_sk, sk)),
        (m_wt, route_message(m_wt, wt)),
        (m_icu, route_message(m_icu, icu)),
    ])
    # ESCALATE_MISSING (ICU thiếu 17/18) đứng trước AUTO_ACTION (USGS p=0.88) đứng trước PASS (SKAB)
    assert [row["registry"] for row in board] == ["icu_sepsis@2", "usgs_estuary@2", "skab_pump@2"]
    print("Kiểm thử bảng điều phối liên lĩnh vực: ĐẠT")


def main() -> None:
    test_registry_and_contract_validation()
    test_five_router_paths_and_handoff()
    test_cross_domain_board()
    print("TẤT CẢ ĐẠT")


if __name__ == "__main__":
    main()
