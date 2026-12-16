"""Decoupled Semantic Lexicons (Engineering B2B default vs. optional I-Ching ontology)."""

from abc import ABC, abstractmethod

HEX_BITS_STR = ["".join("1" if (m >> i) & 1 else "0" for i in range(6)) for m in range(64)]

TRIGRAM_META = {
    0b111: ("Càn", "☰"),
    0b011: ("Đoài", "☱"),
    0b101: ("Ly", "☲"),
    0b001: ("Chấn", "☳"),
    0b110: ("Tốn", "☴"),
    0b010: ("Khảm", "☵"),
    0b100: ("Cấn", "☶"),
    0b000: ("Khôn", "☷"),
}

HEX_NAME_BY_PAIR = {
    (7, 7): "Thuần Càn", (7, 3): "Thiên Trạch Lý", (7, 5): "Thiên Hỏa Đồng Nhân", (7, 1): "Thiên Lôi Vô Vọng",
    (7, 6): "Thiên Phong Cấu", (7, 2): "Thiên Thủy Tụng", (7, 4): "Thiên Sơn Độn", (7, 0): "Thiên Địa Bĩ",
    (3, 7): "Trạch Thiên Quải", (3, 3): "Thuần Đoài", (3, 5): "Trạch Hỏa Cách", (3, 1): "Trạch Lôi Tùy",
    (3, 6): "Trạch Phong Đại Quá", (3, 2): "Trạch Thủy Khốn", (3, 4): "Trạch Sơn Hàm", (3, 0): "Trạch Địa Tụy",
    (5, 7): "Hỏa Thiên Đại Hữu", (5, 3): "Hỏa Trạch Khuê", (5, 5): "Thuần Ly", (5, 1): "Hỏa Lôi Phệ Hạp",
    (5, 6): "Hỏa Phong Đỉnh", (5, 2): "Hỏa Thủy Vị Tế", (5, 4): "Hỏa Sơn Lữ", (5, 0): "Hỏa Địa Tấn",
    (1, 7): "Lôi Thiên Đại Tráng", (1, 3): "Lôi Trạch Quy Muội", (1, 5): "Lôi Hỏa Phong", (1, 1): "Thuần Chấn",
    (1, 6): "Lôi Phong Hằng", (1, 2): "Lôi Thủy Giải", (1, 4): "Lôi Sơn Tiểu Quá", (1, 0): "Lôi Địa Dự",
    (6, 7): "Phong Thiên Tiểu Súc", (6, 3): "Phong Trạch Trung Phu", (6, 5): "Phong Hỏa Gia Nhân", (6, 1): "Phong Lôi Ích",
    (6, 6): "Thuần Tốn", (6, 2): "Phong Thủy Hoán", (6, 4): "Phong Sơn Tiệm", (6, 0): "Phong Địa Quan",
    (2, 7): "Thủy Thiên Nhu", (2, 3): "Thủy Trạch Tiết", (2, 5): "Thủy Hỏa Ký Tế", (2, 1): "Thủy Lôi Truân",
    (2, 6): "Thủy Phong Tỉnh", (2, 2): "Thuần Khảm", (2, 4): "Thủy Sơn Kiển", (2, 0): "Thủy Địa Tỷ",
    (4, 7): "Sơn Thiên Đại Súc", (4, 3): "Sơn Trạch Tổn", (4, 5): "Sơn Hỏa Bí", (4, 1): "Sơn Lôi Di",
    (4, 6): "Sơn Phong Cổ", (4, 2): "Sơn Thủy Mông", (4, 4): "Thuần Cấn", (4, 0): "Sơn Địa Bác",
    (0, 7): "Địa Thiên Thái", (0, 3): "Địa Trạch Lâm", (0, 5): "Địa Hỏa Minh Di", (0, 1): "Địa Lôi Phục",
    (0, 6): "Địa Phong Thăng", (0, 2): "Địa Thủy Sư", (0, 4): "Địa Sơn Khiêm", (0, 0): "Thuần Khôn",
}


class SemanticLexicon(ABC):
    """Maps mathematical hypercube regimes & quad-phase states to human-readable labels."""

    @abstractmethod
    def quad_label(self, state_idx: int) -> str: ...

    @abstractmethod
    def regime_name(self, mask6: int) -> str: ...

    @abstractmethod
    def regime_symbol(self, mask6: int) -> str: ...


class EngineeringLexicon(SemanticLexicon):
    """Standard SRE / DevOps terminology for B2B AIOps deployment."""

    QUAD_LABELS = [
        "Neg-Active (Drop Spike)",
        "Neg-Static (Low Nominal)",
        "Pos-Static (High Nominal)",
        "Pos-Active (Load Spike)",
    ]

    def quad_label(self, state_idx: int) -> str:
        return self.QUAD_LABELS[state_idx]

    def regime_name(self, mask6: int) -> str:
        m = mask6 & 0b111_111
        if m == 0:
            return "Regime 00 (All-Idle / Low)"
        if m == 63:
            return "Regime 63 (All-Saturated)"
        active = [f"A{i+1}" for i in range(6) if (m >> i) & 1]
        return f"Regime {m:02d} ({'+'.join(active)})"

    def regime_symbol(self, mask6: int) -> str:
        return HEX_BITS_STR[mask6 & 0b111_111]


class IChingLexicon(SemanticLexicon):
    """Optional I-Ching 64-Hexagram & Four-Image semantic ontology."""

    QUAD_LABELS = [
        "Lão Âm (6 - Động ⚏)",
        "Thiếu Âm (8 - Tĩnh ⚋)",
        "Thiếu Dương (7 - Tĩnh ⚊)",
        "Lão Dương (9 - Động ⚌)",
    ]

    def quad_label(self, state_idx: int) -> str:
        return self.QUAD_LABELS[state_idx]

    def regime_name(self, mask6: int) -> str:
        m = mask6 & 0b111_111
        return HEX_NAME_BY_PAIR[((m >> 3) & 0b111, m & 0b111)]

    def regime_symbol(self, mask6: int) -> str:
        m = mask6 & 0b111_111
        up = TRIGRAM_META[(m >> 3) & 0b111][1]
        lo = TRIGRAM_META[m & 0b111][1]
        return f"{up}/{lo}"


def get_lexicon(name: str = "engineering") -> SemanticLexicon:
    if name.lower() in ("iching", "i-ching", "kinh_dich"):
        return IChingLexicon()
    return EngineeringLexicon()
