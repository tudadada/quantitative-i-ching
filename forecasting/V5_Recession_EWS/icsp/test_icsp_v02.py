"""Kiểm định ICSP v0.2: schema, làm tròn nhất quán, header tự mô tả, toàn chuỗi V5 và độ dài thông điệp."""

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from icsp.encoder import (  # noqa: E402
    encode,
    load_registry,
    render_registry,
    render_text,
    smart_round,
    validate_message,
)
from v5.hexagram import encode_hexagram, load_monthly  # noqa: E402


class TestICSPv02(unittest.TestCase):
    def setUp(self) -> None:
        self.reg = load_registry("us_macro@1")
        self.base_vals = {
            "curve_min18": 0.5,
            "fed_tight12": 0.0,
            "cpi_yoy": 2.0,
            "baa_chg6": 0.0,
            "sahm": 0.1,
            "indpro_yoy": 2.5,
        }

    def test_smart_round_boundaries_and_no_negative_zero(self) -> None:
        self.assertEqual(smart_round(0.4999, (0.5,)), 0.4999)
        self.assertEqual(smart_round(0.5001, (0.5,)), 0.5001)
        self.assertEqual(smart_round(-0.001, (0.0,)), -0.001)
        self.assertEqual(smart_round(0.001, (0.0,)), 0.001)
        z = smart_round(-1e-12, ())
        self.assertEqual(z, 0.0)
        self.assertEqual(repr(z), "0.0")  # không phải -0.0

    def test_no_rounding_contradiction_near_thresholds(self) -> None:
        cases = [
            {"sahm": 0.4999, "curve_min18": -0.0004, "indpro_yoy": 0.0004},
            {"sahm": 0.5001, "curve_min18": 0.0004, "indpro_yoy": -0.0004},
            {"sahm": 0.5, "curve_min18": 0.0, "indpro_yoy": 0.0},
            {"cpi_yoy": 3.999, "fed_tight12": 1.501, "baa_chg6": 0.299},
        ]
        for ov in cases:
            vals = {**self.base_vals, **ov}
            msg = encode(self.reg, vals, as_of="T-1")
            validate_message(msg, self.reg)
            txt = render_text(msg, layer="full", reg=self.reg)
            if "sahm" in ov and ov["sahm"] == 0.4999:
                self.assertIn("+0.4999", txt)
                self.assertNotIn("+0.50", txt)

    def test_header_self_describing_and_optional_name(self) -> None:
        msg = encode(self.reg, self.base_vals, prev_codes=["000000"], model={"name": "m", "p_event_12m": 0.1})
        self.assertEqual(msg["icsp"], "0.2")
        self.assertEqual(msg["header"]["axes"], [a["id"] for a in self.reg["axes"]])
        self.assertNotIn("name", msg["header"])
        self.assertNotIn("subject", msg)
        head_only = {k: v for k, v in msg.items() if k != "body"}
        validate_message(head_only, self.reg)
        head_txt = render_text(head_only, layer="header", reg=self.reg)
        for ax in self.reg["axes"]:
            self.assertIn(ax["id"], head_txt)

        msg_named = encode(self.reg, self.base_vals, include_name=True, include_subject=True, compact=False)
        validate_message(msg_named, self.reg)
        self.assertIn("name", msg_named["header"])
        self.assertIn("subject", msg_named)
        self.assertIn("label", msg_named["body"]["axes"][0])

    def test_v01_backward_compat(self) -> None:
        msg_v1 = encode(self.reg, self.base_vals, version="0.1")
        self.assertEqual(msg_v1["icsp"], "0.1")
        self.assertNotIn("axes", msg_v1["header"])
        self.assertIn("label", msg_v1["body"]["axes"][0])
        validate_message(msg_v1, self.reg)

    def test_render_registry(self) -> None:
        reg_txt = render_registry(self.reg)
        for ax in self.reg["axes"]:
            self.assertIn(ax["id"], reg_txt)
        for lv in self.reg["levels"]:
            self.assertIn(lv["id"], reg_txt)

    def test_determinism_and_full_v5_history(self) -> None:
        hx = encode_hexagram(load_monthly()).set_index("ym")
        codes = {ym: "".join(str(int(hx.loc[ym, f"bit{k}"])) for k in range(1, 7)) for ym in hx.index}
        yms = list(hx.index)
        for pos, ym in enumerate(yms):
            prev = [codes[yms[p]] for p in range(max(0, pos - 12), pos)]
            vals = {ax["id"]: float(hx.loc[ym, ax["id"]]) for ax in self.reg["axes"]}
            msg1 = encode(self.reg, vals, prev_codes=prev, as_of=ym)
            msg2 = encode(self.reg, vals, prev_codes=prev, as_of=ym)
            self.assertEqual(json.dumps(msg1, ensure_ascii=False), json.dumps(msg2, ensure_ascii=False))
            validate_message(msg1, self.reg)
            self.assertEqual(msg1["header"]["hexagram"], int(hx.loc[ym, "hexagram"]))
            self.assertEqual(msg1["header"]["flips12"], int(hx.loc[ym, "flips12"]))

    def test_h4_cases_size_shorter_than_plain_json(self) -> None:
        key_path = os.path.join(ROOT, "h3", "cases", "answer_key.json")
        v1_sizes_path = os.path.join(ROOT, "icsp", "h4", "cases", "message_sizes.json")
        with open(key_path, encoding="utf-8") as f:
            key = json.load(f)
        with open(v1_sizes_path, encoding="utf-8") as f:
            v1_sizes = json.load(f)

        hx = encode_hexagram(load_monthly()).set_index("ym")
        codes = {ym: "".join(str(int(hx.loc[ym, f"bit{k}"])) for k in range(1, 7)) for ym in hx.index}
        yms = list(hx.index)
        from h3.h3_build import _raw_monthly

        raw = _raw_monthly()
        raw_idx = {ym: k for k, ym in enumerate(raw["ym"])}

        f2_sizes, h2_sizes = [], []
        for g in key.values():
            ym, prob = g["month"], g["model_prob"]
            pos = yms.index(ym)
            prev = [codes[yms[p]] for p in range(pos - 12, pos)]
            vals = {ax["id"]: float(hx.loc[ym, ax["id"]]) for ax in self.reg["axes"]}
            last = raw.iloc[raw_idx[ym] - 1]
            levels = {
                "UNRATE": last["UNRATE"],
                "FEDFUNDS": last["FEDFUNDS"],
                "T10Y2Y": last["T10Y2Y"],
                "BAA10YM": last["BAA10YM"],
            }
            model = {"name": "yield_curve_logit", "p_event_12m": round(prob, 2)}
            full = encode(self.reg, vals, prev_codes=prev, levels=levels, model=model)
            validate_message(full, self.reg)
            head = {k: v for k, v in full.items() if k != "body"}
            validate_message(head, self.reg)
            f2_sizes.append(len(json.dumps(full, ensure_ascii=False)))
            h2_sizes.append(len(json.dumps(head, ensure_ascii=False)))

        mean_f2 = sum(f2_sizes) / len(f2_sizes)
        mean_h2 = sum(h2_sizes) / len(h2_sizes)
        print(
            f"\n[H4 size benchmark] J={v1_sizes['J']:.1f}, F_v0.1={v1_sizes['F']:.1f}, "
            f"F_v0.2={mean_f2:.1f}, H_v0.1={v1_sizes['H']:.1f}, H_v0.2={mean_h2:.1f}"
        )
        self.assertLess(mean_f2, v1_sizes["J"])
        self.assertLess(mean_f2, v1_sizes["F"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
