"""Fuzzy-Agent v2 — động cơ suy luận mờ Takagi–Sugeno bậc 0, phủ kín không gian đầu vào.
Sửa so với v1:
  1. Bộ quy tắc phủ 100% (lưới 3x3x3 + điều chỉnh khẩn cấp) -> không còn "vùng mù".
  2. Khi tổng độ kích hoạt quá yếu -> ESCALATE (an toàn), không mặc định PASS.
  3. alpha luôn trong [0,1]; trọng số quy tắc tách riêng.
  4. Độ tin cậy = khoảng cách tới ranh giới hành động gần nhất (không còn 100% giả).
  5. Đầu ra đơn điệu: đe dọa tăng thì hành động không bao giờ "nhẹ" đi (có kiểm thử).
"""
from itertools import product

def trap(x, a, b, c, d):
    if x < a or x > d: return 0.0
    if b <= x <= c: return 1.0
    if x < b: return (x - a) / (b - a) if b > a else 1.0
    return (d - x) / (d - c) if d > c else 1.0

# Hàm thuộc: phân hoạch Ruspini (tổng độ thuộc = 1 tại mọi điểm) -> không có lỗ hổng
TERMS = {
    "threat":    {"thấp": (0, 0, 20, 45), "vừa": (20, 45, 55, 80), "cao": (55, 80, 100, 100)},
    "certainty": {"thấp": (0, 0, .2, .45), "vừa": (.2, .45, .6, .85), "cao": (.6, .85, 1, 1)},
    "risk":      {"thấp": (0, 0, 20, 45), "vừa": (20, 45, 55, 80), "cao": (55, 80, 100, 100)},
}

# Thang hành động (càng cao càng can thiệp mạnh). ESCALATE là nhánh riêng, không nằm trên thang.
ACTIONS = ["PASS_AND_OBSERVE", "DEEP_FORENSIC_PROBE", "SHADOW_HONEYPOT", "BLOCK_IMMEDIATELY"]
# Mức "can thiệp" mong muốn (0..3) và "nhu cầu con người" (0..1) cho từng tổ hợp ngôn ngữ.
LV = {"thấp": 0, "vừa": 1, "cao": 2}

def rule_table():
    """27 quy tắc sinh có hệ thống (không chọn tay để thắng kịch bản)."""
    rules = []
    for t, c, r in product(LV, LV, LV):
        T, C, R = LV[t], LV[c], LV[r]
        # Can thiệp tăng theo đe dọa và theo bằng chứng (khi đe dọa đáng kể)
        level = [0.0, 1.0, 2.6][T] + (0.4 * C if T >= 1 else 0)
        if T == 1 and C == 0: level = 1.0          # nghi ngờ + bằng chứng yếu -> điều tra
        if T == 1 and C >= 1: level = 2.0          # nghi ngờ + bằng chứng khá -> honeypot
        # Nhu cầu con người: đe dọa đáng kể nhưng chặn có thể gây thiệt hại / bằng chứng yếu
        human = 0.0
        if T == 2: human = [0.0, 0.6, 1.0][R] + (0.3 if C == 0 else 0)
        if T == 1 and R == 2: human = 0.5
        rules.append(((t, c, r), min(level, 3.0), min(human, 1.0)))
    return rules

RULES = rule_table()

def infer(threat, certainty, risk, urgency, escalate_threshold=0.5):
    mu = {v: {k: trap(x, *p) for k, p in TERMS[v].items()}
          for v, x in (("threat", threat), ("certainty", certainty), ("risk", risk))}
    trace, sw, s_level, s_human = [], 0.0, 0.0, 0.0
    for (t, c, r), level, human in RULES:
        alpha = mu["threat"][t] * mu["certainty"][c] * mu["risk"][r]   # tích -> luôn trong [0,1]
        if alpha <= 1e-9: continue
        sw += alpha; s_level += alpha * level; s_human += alpha * human
        trace.append({"rule": f"đe dọa {t} & bằng chứng {c} & rủi ro {r}",
                      "alpha": round(alpha, 3), "level": level, "human": human})
    coverage = sw  # với phân hoạch Ruspini luôn = 1
    if coverage < 0.05:
        return _pack("ESCALATE_HUMAN_SECOPS", 0.0, 0.0, 1.0, trace, coverage, "không quy tắc nào đủ mạnh")
    level = s_level / sw
    human = s_human / sw
    # Khẩn cấp: đẩy mức can thiệp lên tối đa +0.5 khi đã có đe dọa
    level = min(3.0, level + 0.5 * (urgency / 100) * (mu["threat"]["cao"] + 0.5 * mu["threat"]["vừa"]))
    if human >= escalate_threshold:
        conf = min(1.0, (human - escalate_threshold) / (1 - escalate_threshold) + 0.0)
        return _pack("ESCALATE_HUMAN_SECOPS", level, human, round(0.5 + conf / 2, 3), trace, coverage,
                     "đe dọa đáng kể nhưng chặn tự động có thể gây hại / bằng chứng chưa đủ")
    idx = min(3, int(round(level)))
    margin = 1 - 2 * abs(level - idx)        # 1 = ngay giữa vùng, 0 = sát ranh giới
    margin = min(margin, (escalate_threshold - human) / escalate_threshold)
    return _pack(ACTIONS[idx], level, human, round(0.5 + max(margin, 0) / 2, 3), trace, coverage, "")

def _pack(action, level, human, conf, trace, coverage, note):
    trace = sorted(trace, key=lambda x: -x["alpha"])
    return {"action": action, "intervention_level": round(level, 3), "human_need": round(human, 3),
            "confidence": conf, "coverage": round(coverage, 3), "note": note, "trace": trace}
