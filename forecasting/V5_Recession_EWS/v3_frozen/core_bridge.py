"""Cầu nối cho bản sao nguyên văn của lõi V3 (thay cho economic_radar_v3/core_bridge.py).

Các file trong v3_frozen/ (core/engine_v3.py, core/lexicon.py, core/__init__.py, macro_leading.py)
là BẢN SAO NGUYÊN VĂN từ Fuzzy_IChing_V3_Research — không sửa một dòng. Kiểm tra: xem MD5 trong README_FROZEN.md.
"""
import os, sys
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
from core.engine_v3 import AxisBounds, CouplingMode, FuzzyHypercubeEngine, PolarityMode  # noqa: E402,F401
