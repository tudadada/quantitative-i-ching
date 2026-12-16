"""Domain-specific Economic & Financial Lexicon (separate from AIOps/Crypto lexicons)."""

from typing import Dict
from core_bridge import HEX_BITS_STR as _CORE_HEX_BITS, SemanticLexicon, IChingLexicon  # noqa: F401


MACRO_CLUSTER_LABELS: Dict[int, str] = {
    0: "Bình yên đồng bộ (All-Calm)",
    1: "Cảnh báo đơn lẻ — Chứng khoán rung lắc (Equity Stress)",
    2: "Cảnh báo đơn lẻ — Biến động tăng (Volatility Spike)",
    3: "Hoảng loạn sàn chứng khoán cục bộ (Equity + VIX Stress, Tín dụng & Lãi suất còn ổn)",
    4: "Áp lực Lãi suất / Tỷ giá (Rates & USD Stress)",
    8: "Cảnh báo Tín dụng doanh nghiệp (Credit Stress)",
    12: "Căng thẳng hệ thống Lãi suất + Tín dụng (Systemic Rates & Credit)",
    15: "Khủng hoảng toàn diện (Systemic Risk-Off across Equity/VIX/Rates/Credit)",
}


class EconomicLexicon(SemanticLexicon):
    """Plain-language Macro & Market semantic translator for non-specialists."""

    QUAD_LABELS = [
        "Giảm sốc / Cạn thanh khoản (Sharp Contraction)",
        "Ổn định thấp / Hòa dịu (Low-Stress Expansion)",
        "Nóng nhẹ / Áp lực tăng (Elevated / Tightening)",
        "Bùng nổ rủi ro / Sốc tăng (Shock Expansion)",
    ]

    def quad_label(self, state_idx: int) -> str:
        return self.QUAD_LABELS[state_idx]

    def regime_name(self, mask6: int) -> str:
        m = mask6 & 0b111_111
        if m in MACRO_CLUSTER_LABELS:
            return MACRO_CLUSTER_LABELS[m]
        active = []
        cluster_names = ["Chứng khoán", "Biến động", "Lãi suất/USD", "Tín dụng", "Trục 5", "Trục 6"]
        for i in range(6):
            if (m >> i) & 1:
                active.append(cluster_names[i])
        return f"Rủi ro đa cụm ({' + '.join(active)})"

    def regime_symbol(self, mask6: int) -> str:
        return _CORE_HEX_BITS[mask6 & 0b111_111]


def classify_cross_horizon_regime(
    us_risk: float,
    credit_risk: float,
    rates_risk: float,
    leading_risk: float,
    cpi_yoy: float,
    unrate: float,
    post_inversion_watch: bool,
) -> Dict[str, str]:
    """Combine Daily Market Radar + Monthly Leading Macro Engine into 4 actionable verdicts."""
    if leading_risk >= 0.45 and us_risk >= 0.55:
        return {
            "code": "SYSTEMIC_CRISIS_WINDOW",
            "title": "Báo động đỏ kép (Thị trường & Kinh tế thực cùng xấu)",
            "summary": "Cả sàn tài chính lẫn các chỉ báo kinh tế thực đều bật rủi ro cao; nguy cơ suy thoái hoặc gãy xu hướng rõ rệt.",
        }
    if us_risk >= 0.55 and (credit_risk >= 0.55 or rates_risk >= 0.55):
        return {
            "code": "FINANCIAL_CONTAGION",
            "title": "Rủi ro lan truyền sang Tín dụng / Lãi suất",
            "summary": "Áp lực không còn nằm riêng ở cổ phiếu mà đã chạm vào trái phiếu doanh nghiệp hoặc lãi suất — cần phòng thủ cao (giống pha 01/2022 hoặc 03/2020).",
        }
    if us_risk >= 0.55:
        note = "Lạm phát còn cao (>3.5%) và đường cong hậu đảo ngược nên chưa thể chủ quan ở tầm 6–18 tháng." if (cpi_yoy >= 3.5 or post_inversion_watch) else "Kinh tế thực vẫn ổn định."
        return {
            "code": "LOCAL_EQUITY_PANIC",
            "title": "Đèn vàng trên sàn — Kinh tế thực CHƯA suy thoái",
            "summary": f"Cổ phiếu và VIX đang hoảng loạn cục bộ trong khi Tín dụng & Lãi suất vẫn êm. {note}",
        }
    if leading_risk >= 0.45 or (post_inversion_watch and unrate >= 4.4):
        return {
            "code": "MACRO_EARLY_WARNING",
            "title": "Sàn còn êm — Đèn vàng vĩ mô sớm (6–12 tháng)",
            "summary": "Thị trường chứng khoán chưa phản ứng mạnh nhưng nền tảng vĩ mô bắt đầu tích tụ áp lực suy thoái.",
        }
    return {
        "code": "CALM_EXPANSION",
        "title": "Bình ổn / Mở rộng lành mạnh",
        "summary": "Cả thị trường tài chính lẫn kinh tế thực đều nằm trong vùng an toàn.",
    }
