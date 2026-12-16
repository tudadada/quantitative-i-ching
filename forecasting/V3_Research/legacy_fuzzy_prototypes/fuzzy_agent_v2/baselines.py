"""Đối thủ so sánh. Không dùng bù nhìn: có cả bản IF-ELSE gốc lẫn bản được viết cẩn thận."""
def naive(t, c, r, u):  # y hệt agent cũ của v1
    if t >= 65: return "ESCALATE_HUMAN_SECOPS" if r >= 80 else "BLOCK_IMMEDIATELY"
    if t >= 40: return "DEEP_FORENSIC_PROBE" if c < 0.5 else "SHADOW_HONEYPOT"
    return "PASS_AND_OBSERVE"

def careful(t, c, r, u):  # IF-ELSE do người có kinh nghiệm viết, cùng ý đồ chính sách với v2
    if t >= 65:
        if r >= 50 or c < 0.4: return "ESCALATE_HUMAN_SECOPS"
        return "BLOCK_IMMEDIATELY"
    if t >= 35:
        if r >= 65: return "ESCALATE_HUMAN_SECOPS"
        return "DEEP_FORENSIC_PROBE" if c < 0.4 else "SHADOW_HONEYPOT"
    return "PASS_AND_OBSERVE"
